"""
Enhanced reminder scheduling system with APScheduler integration.
Supports flexible scheduling including daily, weekly, monthly, and custom intervals.
"""

import logging
from datetime import datetime, timedelta, time as dt_time
from typing import List, Optional, Dict, Any, Callable
import uuid
import re
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger
from apscheduler.jobstores.memory import MemoryJobStore
from apscheduler.executors.pool import ThreadPoolExecutor
from apscheduler.events import EVENT_JOB_EXECUTED, EVENT_JOB_ERROR, EVENT_JOB_MISSED

from ..models.data_models import Reminder, ScheduleType, ReminderLog, ReminderStatus


logger = logging.getLogger(__name__)


class TimeParser:
    """Utility class for parsing and validating time formats."""
    
    @staticmethod
    def parse_time_string(time_str: str) -> dt_time:
        """
        Parse time string in HH:MM format to time object.
        
        Args:
            time_str: Time string in HH:MM format
            
        Returns:
            time object
            
        Raises:
            ValueError: If time format is invalid
        """
        if not re.match(r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$', time_str):
            raise ValueError(f"Invalid time format: {time_str}. Expected HH:MM format.")
        
        try:
            hour, minute = map(int, time_str.split(':'))
            return dt_time(hour, minute)
        except ValueError as e:
            raise ValueError(f"Invalid time values in {time_str}: {e}")
    
    @staticmethod
    def validate_end_date(end_date: Optional[datetime]) -> bool:
        """
        Validate that end date is in the future.
        
        Args:
            end_date: End date to validate
            
        Returns:
            True if valid or None, False otherwise
        """
        if end_date is None:
            return True
        return end_date > datetime.now()
    
    @staticmethod
    def validate_interval_days(interval_days: Optional[int]) -> bool:
        """
        Validate custom interval days.
        
        Args:
            interval_days: Number of days for custom interval
            
        Returns:
            True if valid, False otherwise
        """
        if interval_days is None:
            return True
        return isinstance(interval_days, int) and 1 <= interval_days <= 365


class ReminderScheduler:
    """
    Enhanced reminder scheduler using APScheduler with support for:
    - Daily, weekly, monthly, and custom interval scheduling
    - Cron-like scheduling capabilities
    - End date management for recurring reminders
    - Job persistence and recovery
    """
    
    def __init__(self, reminder_callback: Optional[Callable] = None):
        """
        Initialize the reminder scheduler.
        
        Args:
            reminder_callback: Function to call when reminder is triggered
        """
        self.reminder_callback = reminder_callback or self._default_reminder_callback
        self._active_reminders: Dict[str, Reminder] = {}
        self._job_to_reminder: Dict[str, str] = {}  # job_id -> reminder_id mapping
        
        # Configure APScheduler
        jobstores = {
            'default': MemoryJobStore()
        }
        executors = {
            'default': ThreadPoolExecutor(20)
        }
        job_defaults = {
            'coalesce': False,
            'max_instances': 3,
            'misfire_grace_time': 30
        }
        
        self.scheduler = BackgroundScheduler(
            jobstores=jobstores,
            executors=executors,
            job_defaults=job_defaults,
            timezone='UTC'
        )
        
        # Add event listeners
        self.scheduler.add_listener(
            self._job_executed_listener,
            EVENT_JOB_EXECUTED | EVENT_JOB_ERROR | EVENT_JOB_MISSED
        )
        
        logger.info("ReminderScheduler initialized")
    
    def start(self) -> None:
        """Start the scheduler."""
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("ReminderScheduler started")
    
    def shutdown(self, wait: bool = True) -> None:
        """
        Shutdown the scheduler.
        
        Args:
            wait: Whether to wait for running jobs to complete
        """
        if self.scheduler.running:
            self.scheduler.shutdown(wait=wait)
            logger.info("ReminderScheduler shutdown")
    
    def schedule_reminder(self, reminder: Reminder) -> str:
        """
        Schedule a reminder based on its schedule type.
        
        Args:
            reminder: Reminder object to schedule
            
        Returns:
            Job ID of the scheduled reminder
            
        Raises:
            ValueError: If reminder configuration is invalid
        """
        if not reminder.active:
            raise ValueError("Cannot schedule inactive reminder")
        
        # Validate reminder configuration
        self._validate_reminder_config(reminder)
        
        # Parse time
        reminder_time = TimeParser.parse_time_string(reminder.time)
        
        # Create trigger based on schedule type
        trigger = self._create_trigger(reminder, reminder_time)
        
        # Generate job ID
        job_id = f"reminder_{reminder.id}_{uuid.uuid4().hex[:8]}"
        
        # Schedule the job
        job = self.scheduler.add_job(
            func=self._execute_reminder,
            trigger=trigger,
            args=[reminder.id],
            id=job_id,
            name=f"Reminder: {reminder.medication_name}",
            replace_existing=True
        )
        
        # Store reminder and mapping
        self._active_reminders[reminder.id] = reminder
        self._job_to_reminder[job_id] = reminder.id
        
        logger.info(f"Scheduled reminder {reminder.id} with job ID {job_id}")
        return job_id
    
    def schedule_recurring_reminder(self, reminder: Reminder, interval: str) -> str:
        """
        Schedule a recurring reminder with specified interval.
        
        Args:
            reminder: Reminder object to schedule
            interval: Interval string (e.g., "daily", "weekly", "monthly", "custom")
            
        Returns:
            Job ID of the scheduled reminder
        """
        # Update reminder schedule type
        reminder.schedule_type = interval
        return self.schedule_reminder(reminder)
    
    def cancel_reminder(self, reminder_id: str) -> bool:
        """
        Cancel a scheduled reminder.
        
        Args:
            reminder_id: ID of the reminder to cancel
            
        Returns:
            True if reminder was cancelled, False if not found
        """
        # Find job ID for this reminder
        job_ids_to_remove = [
            job_id for job_id, rid in self._job_to_reminder.items()
            if rid == reminder_id
        ]
        
        success = False
        for job_id in job_ids_to_remove:
            try:
                self.scheduler.remove_job(job_id)
                del self._job_to_reminder[job_id]
                success = True
                logger.info(f"Cancelled job {job_id} for reminder {reminder_id}")
            except Exception as e:
                logger.error(f"Failed to cancel job {job_id}: {e}")
        
        # Remove from active reminders
        if reminder_id in self._active_reminders:
            del self._active_reminders[reminder_id]
        
        return success
    
    def get_active_reminders(self) -> List[Reminder]:
        """
        Get list of all active reminders.
        
        Returns:
            List of active Reminder objects
        """
        return list(self._active_reminders.values())
    
    def get_scheduled_jobs(self) -> List[Dict[str, Any]]:
        """
        Get information about all scheduled jobs.
        
        Returns:
            List of job information dictionaries
        """
        jobs = []
        for job in self.scheduler.get_jobs():
            reminder_id = self._job_to_reminder.get(job.id)
            jobs.append({
                'job_id': job.id,
                'reminder_id': reminder_id,
                'name': job.name,
                'next_run_time': job.next_run_time,
                'trigger': str(job.trigger)
            })
        return jobs
    
    def trigger_reminder(self, reminder_id: str) -> bool:
        """
        Manually trigger a reminder immediately.
        
        Args:
            reminder_id: ID of the reminder to trigger
            
        Returns:
            True if reminder was triggered, False if not found
        """
        if reminder_id not in self._active_reminders:
            logger.warning(f"Reminder {reminder_id} not found in active reminders")
            return False
        
        try:
            self._execute_reminder(reminder_id)
            logger.info(f"Manually triggered reminder {reminder_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to trigger reminder {reminder_id}: {e}")
            return False
    
    def _validate_reminder_config(self, reminder: Reminder) -> None:
        """
        Validate reminder configuration.
        
        Args:
            reminder: Reminder to validate
            
        Raises:
            ValueError: If configuration is invalid
        """
        # Validate time format
        TimeParser.parse_time_string(reminder.time)
        
        # Validate schedule type
        if reminder.schedule_type not in [e.value for e in ScheduleType]:
            raise ValueError(f"Invalid schedule type: {reminder.schedule_type}")
        
        # Validate custom interval
        if reminder.schedule_type == ScheduleType.CUSTOM.value:
            if not TimeParser.validate_interval_days(reminder.interval_days):
                raise ValueError("Invalid interval_days for custom schedule")
        
        # Validate end date
        if not TimeParser.validate_end_date(reminder.end_date):
            raise ValueError("End date must be in the future")
    
    def _create_trigger(self, reminder: Reminder, reminder_time: dt_time):
        """
        Create appropriate trigger based on reminder schedule type.
        
        Args:
            reminder: Reminder object
            reminder_time: Parsed time object
            
        Returns:
            APScheduler trigger object
        """
        schedule_type = reminder.schedule_type
        
        if schedule_type == ScheduleType.ONCE.value:
            # Schedule for today if time hasn't passed, otherwise tomorrow
            now = datetime.now()
            target_datetime = datetime.combine(now.date(), reminder_time)
            if target_datetime <= now:
                target_datetime += timedelta(days=1)
            
            return DateTrigger(run_date=target_datetime, timezone='UTC')
        
        elif schedule_type == ScheduleType.DAILY.value:
            return CronTrigger(
                hour=reminder_time.hour,
                minute=reminder_time.minute,
                end_date=reminder.end_date,
                timezone='UTC'
            )
        
        elif schedule_type == ScheduleType.WEEKLY.value:
            # Default to current day of week, can be enhanced later
            now = datetime.now()
            return CronTrigger(
                day_of_week=now.weekday(),
                hour=reminder_time.hour,
                minute=reminder_time.minute,
                end_date=reminder.end_date,
                timezone='UTC'
            )
        
        elif schedule_type == ScheduleType.MONTHLY.value:
            # Default to current day of month, can be enhanced later
            now = datetime.now()
            return CronTrigger(
                day=now.day,
                hour=reminder_time.hour,
                minute=reminder_time.minute,
                end_date=reminder.end_date,
                timezone='UTC'
            )
        
        elif schedule_type == ScheduleType.CUSTOM.value:
            if reminder.interval_days is None:
                raise ValueError("interval_days required for custom schedule")
            
            # Use interval trigger for custom intervals
            return IntervalTrigger(
                days=reminder.interval_days,
                start_date=datetime.combine(datetime.now().date(), reminder_time),
                end_date=reminder.end_date,
                timezone='UTC'
            )
        
        else:
            raise ValueError(f"Unsupported schedule type: {schedule_type}")
    
    def _execute_reminder(self, reminder_id: str) -> None:
        """
        Execute a reminder by calling the callback function.
        
        Args:
            reminder_id: ID of the reminder to execute
        """
        if reminder_id not in self._active_reminders:
            logger.error(f"Reminder {reminder_id} not found in active reminders")
            return
        
        reminder = self._active_reminders[reminder_id]
        
        try:
            # Update last triggered time
            reminder.last_triggered = datetime.now()
            
            # Call the reminder callback
            self.reminder_callback(reminder)
            
            logger.info(f"Executed reminder {reminder_id}: {reminder.medication_name}")
            
        except Exception as e:
            logger.error(f"Error executing reminder {reminder_id}: {e}")
            raise
    
    def _job_executed_listener(self, event) -> None:
        """
        Listen for job execution events.
        
        Args:
            event: APScheduler event object
        """
        job_id = event.job_id
        reminder_id = self._job_to_reminder.get(job_id)
        
        if event.exception:
            logger.error(f"Job {job_id} (reminder {reminder_id}) failed: {event.exception}")
        else:
            logger.debug(f"Job {job_id} (reminder {reminder_id}) executed successfully")
    
    def _default_reminder_callback(self, reminder: Reminder) -> None:
        """
        Default callback function for reminders.
        
        Args:
            reminder: Reminder object that was triggered
        """
        logger.info(f"REMINDER: {reminder.medication_name} - {reminder.message}")
        print(f"🔔 REMINDER: Time to take {reminder.medication_name}")
        print(f"   Dosage: {reminder.dosage}")
        print(f"   Instructions: {reminder.special_instructions}")
        print(f"   Language: {reminder.language}")


class ReminderExecutor:
    """
    Handles reminder execution, acknowledgment, and retry logic.
    """
    
    def __init__(self, scheduler: ReminderScheduler):
        """
        Initialize the reminder executor.
        
        Args:
            scheduler: ReminderScheduler instance
        """
        self.scheduler = scheduler
        self._pending_acknowledgments: Dict[str, datetime] = {}
        self._retry_counts: Dict[str, int] = {}
        
        logger.info("ReminderExecutor initialized")
    
    def execute_reminder(self, reminder: Reminder) -> ReminderLog:
        """
        Execute a reminder and handle acknowledgment logic.
        
        Args:
            reminder: Reminder to execute
            
        Returns:
            ReminderLog object with execution details
        """
        log_id = f"log_{reminder.id}_{uuid.uuid4().hex[:8]}"
        
        # Create initial log entry
        reminder_log = ReminderLog(
            id=log_id,
            reminder_id=reminder.id,
            triggered_at=datetime.now(),
            status=ReminderStatus.DELIVERED.value,
            retry_count=self._retry_counts.get(reminder.id, 0)
        )
        
        try:
            # Execute the reminder (play audio, show notification, etc.)
            self._deliver_reminder(reminder)
            
            # Track pending acknowledgment if required
            if reminder.acknowledgment_required:
                self._pending_acknowledgments[reminder.id] = datetime.now()
            else:
                reminder_log.status = ReminderStatus.ACKNOWLEDGED.value
                reminder_log.acknowledged_at = datetime.now()
            
            logger.info(f"Executed reminder {reminder.id}")
            
        except Exception as e:
            reminder_log.status = ReminderStatus.FAILED.value
            logger.error(f"Failed to execute reminder {reminder.id}: {e}")
            raise
        
        return reminder_log
    
    def acknowledge_reminder(self, reminder_id: str) -> bool:
        """
        Acknowledge a reminder.
        
        Args:
            reminder_id: ID of the reminder to acknowledge
            
        Returns:
            True if acknowledgment was successful, False otherwise
        """
        if reminder_id in self._pending_acknowledgments:
            del self._pending_acknowledgments[reminder_id]
            # Reset retry count
            if reminder_id in self._retry_counts:
                del self._retry_counts[reminder_id]
            
            logger.info(f"Acknowledged reminder {reminder_id}")
            return True
        
        logger.warning(f"No pending acknowledgment for reminder {reminder_id}")
        return False
    
    def check_missed_reminders(self, timeout_minutes: int = 5) -> List[str]:
        """
        Check for reminders that haven't been acknowledged within timeout.
        
        Args:
            timeout_minutes: Minutes to wait before considering reminder missed
            
        Returns:
            List of reminder IDs that are considered missed
        """
        missed_reminders = []
        current_time = datetime.now()
        timeout_delta = timedelta(minutes=timeout_minutes)
        
        for reminder_id, triggered_time in list(self._pending_acknowledgments.items()):
            if current_time - triggered_time > timeout_delta:
                missed_reminders.append(reminder_id)
                # Move to retry logic
                self._handle_missed_reminder(reminder_id)
        
        return missed_reminders
    
    def _deliver_reminder(self, reminder: Reminder) -> None:
        """
        Deliver the reminder (placeholder for actual implementation).
        
        Args:
            reminder: Reminder to deliver
        """
        # This would integrate with the TTS engine and audio playback
        # For now, just log the reminder
        logger.info(f"Delivering reminder: {reminder.medication_name}")
        print(f"🔔 {reminder.message}")
    
    def _handle_missed_reminder(self, reminder_id: str) -> None:
        """
        Handle a missed reminder by implementing retry logic.
        
        Args:
            reminder_id: ID of the missed reminder
        """
        # Remove from pending acknowledgments
        if reminder_id in self._pending_acknowledgments:
            del self._pending_acknowledgments[reminder_id]
        
        # Increment retry count
        current_retries = self._retry_counts.get(reminder_id, 0)
        self._retry_counts[reminder_id] = current_retries + 1
        
        # Get the reminder to check retry limit
        active_reminders = {r.id: r for r in self.scheduler.get_active_reminders()}
        if reminder_id in active_reminders:
            reminder = active_reminders[reminder_id]
            
            if current_retries < reminder.retry_attempts:
                # Schedule retry
                logger.info(f"Scheduling retry {current_retries + 1} for reminder {reminder_id}")
                # This would trigger the escalation system
            else:
                logger.warning(f"Reminder {reminder_id} exceeded retry limit, triggering escalation")
                # This would trigger emergency notifications