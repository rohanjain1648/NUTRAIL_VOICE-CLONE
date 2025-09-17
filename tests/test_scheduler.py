"""
Unit tests for the reminder scheduling system.
"""

import pytest
from datetime import datetime, timedelta, time as dt_time
from unittest.mock import Mock, patch, MagicMock
import uuid
import time

from voice_reminder_system.core.scheduler import (
    TimeParser,
    ReminderScheduler,
    ReminderExecutor
)
from voice_reminder_system.models.data_models import (
    Reminder,
    ScheduleType,
    ReminderLog,
    ReminderStatus
)


class TestTimeParser:
    """Test cases for TimeParser utility class."""
    
    def test_parse_valid_time_strings(self):
        """Test parsing valid time strings."""
        # Test various valid formats
        test_cases = [
            ("09:30", dt_time(9, 30)),
            ("00:00", dt_time(0, 0)),
            ("23:59", dt_time(23, 59)),
            ("12:00", dt_time(12, 0)),
            ("1:05", dt_time(1, 5))
        ]
        
        for time_str, expected in test_cases:
            result = TimeParser.parse_time_string(time_str)
            assert result == expected, f"Failed for {time_str}"
    
    def test_parse_invalid_time_strings(self):
        """Test parsing invalid time strings."""
        invalid_times = [
            "25:00",  # Invalid hour
            "12:60",  # Invalid minute
            "abc:30",  # Non-numeric
            "12",     # Missing minute
            "12:30:45",  # Too many parts
            "",       # Empty string
            "12:3a"   # Invalid minute format
        ]
        
        for time_str in invalid_times:
            with pytest.raises(ValueError):
                TimeParser.parse_time_string(time_str)
    
    def test_validate_end_date(self):
        """Test end date validation."""
        # Future date should be valid
        future_date = datetime.now() + timedelta(days=1)
        assert TimeParser.validate_end_date(future_date) is True
        
        # Past date should be invalid
        past_date = datetime.now() - timedelta(days=1)
        assert TimeParser.validate_end_date(past_date) is False
        
        # None should be valid (no end date)
        assert TimeParser.validate_end_date(None) is True
    
    def test_validate_interval_days(self):
        """Test interval days validation."""
        # Valid intervals
        assert TimeParser.validate_interval_days(1) is True
        assert TimeParser.validate_interval_days(30) is True
        assert TimeParser.validate_interval_days(365) is True
        assert TimeParser.validate_interval_days(None) is True
        
        # Invalid intervals
        assert TimeParser.validate_interval_days(0) is False
        assert TimeParser.validate_interval_days(-1) is False
        assert TimeParser.validate_interval_days(366) is False
        assert TimeParser.validate_interval_days("30") is False


class TestReminderScheduler:
    """Test cases for ReminderScheduler class."""
    
    @pytest.fixture
    def mock_callback(self):
        """Create a mock callback function."""
        return Mock()
    
    @pytest.fixture
    def scheduler(self, mock_callback):
        """Create a ReminderScheduler instance for testing."""
        scheduler = ReminderScheduler(reminder_callback=mock_callback)
        scheduler.start()
        yield scheduler
        scheduler.shutdown()
    
    @pytest.fixture
    def sample_reminder(self):
        """Create a sample reminder for testing."""
        return Reminder(
            id="test_reminder_001",
            time="09:30",
            message="Take your morning medication",
            language="en",
            medication_name="Blood Pressure Tablet",
            dosage="1 tablet",
            special_instructions="Take with food",
            schedule_type=ScheduleType.DAILY.value,
            emergency_contacts=["+1234567890"]
        )
    
    def test_scheduler_initialization(self, mock_callback):
        """Test scheduler initialization."""
        scheduler = ReminderScheduler(reminder_callback=mock_callback)
        
        assert scheduler.reminder_callback == mock_callback
        assert scheduler._active_reminders == {}
        assert scheduler._job_to_reminder == {}
        assert scheduler.scheduler is not None
        
        scheduler.shutdown()
    
    def test_start_and_shutdown(self, mock_callback):
        """Test scheduler start and shutdown."""
        scheduler = ReminderScheduler(reminder_callback=mock_callback)
        
        # Test start
        scheduler.start()
        assert scheduler.scheduler.running is True
        
        # Test shutdown
        scheduler.shutdown()
        assert scheduler.scheduler.running is False
    
    def test_schedule_daily_reminder(self, scheduler, sample_reminder):
        """Test scheduling a daily reminder."""
        job_id = scheduler.schedule_reminder(sample_reminder)
        
        assert job_id is not None
        assert sample_reminder.id in scheduler._active_reminders
        assert job_id in scheduler._job_to_reminder
        assert scheduler._job_to_reminder[job_id] == sample_reminder.id
        
        # Check that job was added to APScheduler
        jobs = scheduler.scheduler.get_jobs()
        assert len(jobs) == 1
        assert jobs[0].id == job_id
    
    def test_schedule_weekly_reminder(self, scheduler, sample_reminder):
        """Test scheduling a weekly reminder."""
        sample_reminder.schedule_type = ScheduleType.WEEKLY.value
        
        job_id = scheduler.schedule_reminder(sample_reminder)
        
        assert job_id is not None
        assert sample_reminder.id in scheduler._active_reminders
        
        # Verify trigger type
        jobs = scheduler.scheduler.get_jobs()
        assert len(jobs) == 1
        # CronTrigger should be used for weekly reminders
        assert "CronTrigger" in str(type(jobs[0].trigger))
    
    def test_schedule_monthly_reminder(self, scheduler, sample_reminder):
        """Test scheduling a monthly reminder."""
        sample_reminder.schedule_type = ScheduleType.MONTHLY.value
        
        job_id = scheduler.schedule_reminder(sample_reminder)
        
        assert job_id is not None
        assert sample_reminder.id in scheduler._active_reminders
    
    def test_schedule_custom_interval_reminder(self, scheduler, sample_reminder):
        """Test scheduling a custom interval reminder."""
        sample_reminder.schedule_type = ScheduleType.CUSTOM.value
        sample_reminder.interval_days = 3
        
        job_id = scheduler.schedule_reminder(sample_reminder)
        
        assert job_id is not None
        assert sample_reminder.id in scheduler._active_reminders
        
        # Verify trigger type
        jobs = scheduler.scheduler.get_jobs()
        assert len(jobs) == 1
        # IntervalTrigger should be used for custom intervals
        assert "IntervalTrigger" in str(type(jobs[0].trigger))
    
    def test_schedule_once_reminder(self, scheduler, sample_reminder):
        """Test scheduling a one-time reminder."""
        sample_reminder.schedule_type = ScheduleType.ONCE.value
        
        job_id = scheduler.schedule_reminder(sample_reminder)
        
        assert job_id is not None
        assert sample_reminder.id in scheduler._active_reminders
        
        # Verify trigger type
        jobs = scheduler.scheduler.get_jobs()
        assert len(jobs) == 1
        # DateTrigger should be used for one-time reminders
        assert "DateTrigger" in str(type(jobs[0].trigger))
    
    def test_schedule_reminder_with_end_date(self, scheduler, sample_reminder):
        """Test scheduling a reminder with end date."""
        sample_reminder.end_date = datetime.now() + timedelta(days=30)
        
        job_id = scheduler.schedule_reminder(sample_reminder)
        
        assert job_id is not None
        assert sample_reminder.id in scheduler._active_reminders
    
    def test_schedule_inactive_reminder_fails(self, scheduler, sample_reminder):
        """Test that scheduling inactive reminder fails."""
        sample_reminder.active = False
        
        with pytest.raises(ValueError, match="Cannot schedule inactive reminder"):
            scheduler.schedule_reminder(sample_reminder)
    
    def test_schedule_invalid_time_fails(self, scheduler, sample_reminder):
        """Test that scheduling reminder with invalid time fails."""
        sample_reminder.time = "25:00"  # Invalid time
        
        with pytest.raises(ValueError):
            scheduler.schedule_reminder(sample_reminder)
    
    def test_schedule_custom_without_interval_fails(self, scheduler, sample_reminder):
        """Test that custom schedule without interval_days fails."""
        sample_reminder.schedule_type = ScheduleType.CUSTOM.value
        sample_reminder.interval_days = None
        
        with pytest.raises(ValueError):
            scheduler.schedule_reminder(sample_reminder)
    
    def test_schedule_with_past_end_date_fails(self, scheduler, sample_reminder):
        """Test that scheduling with past end date fails."""
        sample_reminder.end_date = datetime.now() - timedelta(days=1)
        
        with pytest.raises(ValueError, match="End date must be in the future"):
            scheduler.schedule_reminder(sample_reminder)
    
    def test_cancel_reminder(self, scheduler, sample_reminder):
        """Test cancelling a scheduled reminder."""
        job_id = scheduler.schedule_reminder(sample_reminder)
        
        # Verify reminder is scheduled
        assert sample_reminder.id in scheduler._active_reminders
        assert job_id in scheduler._job_to_reminder
        
        # Cancel the reminder
        success = scheduler.cancel_reminder(sample_reminder.id)
        
        assert success is True
        assert sample_reminder.id not in scheduler._active_reminders
        assert job_id not in scheduler._job_to_reminder
        
        # Verify job was removed from APScheduler
        jobs = scheduler.scheduler.get_jobs()
        assert len(jobs) == 0
    
    def test_cancel_nonexistent_reminder(self, scheduler):
        """Test cancelling a non-existent reminder."""
        success = scheduler.cancel_reminder("nonexistent_id")
        assert success is False
    
    def test_get_active_reminders(self, scheduler, sample_reminder):
        """Test getting active reminders."""
        # Initially no reminders
        active = scheduler.get_active_reminders()
        assert len(active) == 0
        
        # Schedule a reminder
        scheduler.schedule_reminder(sample_reminder)
        
        # Should have one active reminder
        active = scheduler.get_active_reminders()
        assert len(active) == 1
        assert active[0].id == sample_reminder.id
    
    def test_get_scheduled_jobs(self, scheduler, sample_reminder):
        """Test getting scheduled job information."""
        # Initially no jobs
        jobs = scheduler.get_scheduled_jobs()
        assert len(jobs) == 0
        
        # Schedule a reminder
        job_id = scheduler.schedule_reminder(sample_reminder)
        
        # Should have one job
        jobs = scheduler.get_scheduled_jobs()
        assert len(jobs) == 1
        assert jobs[0]['job_id'] == job_id
        assert jobs[0]['reminder_id'] == sample_reminder.id
        assert 'next_run_time' in jobs[0]
        assert 'trigger' in jobs[0]
    
    def test_trigger_reminder_manually(self, scheduler, sample_reminder, mock_callback):
        """Test manually triggering a reminder."""
        scheduler.schedule_reminder(sample_reminder)
        
        success = scheduler.trigger_reminder(sample_reminder.id)
        
        assert success is True
        mock_callback.assert_called_once_with(sample_reminder)
    
    def test_trigger_nonexistent_reminder(self, scheduler, mock_callback):
        """Test manually triggering a non-existent reminder."""
        success = scheduler.trigger_reminder("nonexistent_id")
        
        assert success is False
        mock_callback.assert_not_called()
    
    def test_schedule_recurring_reminder(self, scheduler, sample_reminder):
        """Test scheduling recurring reminder with interval."""
        job_id = scheduler.schedule_recurring_reminder(sample_reminder, "weekly")
        
        assert job_id is not None
        assert sample_reminder.schedule_type == "weekly"
        assert sample_reminder.id in scheduler._active_reminders
    
    def test_multiple_reminders(self, scheduler):
        """Test scheduling multiple reminders."""
        reminders = []
        for i in range(3):
            reminder = Reminder(
                id=f"test_reminder_{i:03d}",
                time=f"{9+i}:30",
                message=f"Take medication {i+1}",
                language="en",
                medication_name=f"Medicine {i+1}",
                dosage="1 tablet",
                schedule_type=ScheduleType.DAILY.value,
                emergency_contacts=["+1234567890"]
            )
            reminders.append(reminder)
            scheduler.schedule_reminder(reminder)
        
        # Check all reminders are active
        active = scheduler.get_active_reminders()
        assert len(active) == 3
        
        # Check all jobs are scheduled
        jobs = scheduler.get_scheduled_jobs()
        assert len(jobs) == 3
    
    @patch('voice_reminder_system.core.scheduler.datetime')
    def test_reminder_execution_updates_last_triggered(self, mock_datetime, scheduler, sample_reminder, mock_callback):
        """Test that reminder execution updates last_triggered time."""
        fixed_time = datetime(2023, 1, 1, 12, 0, 0)
        mock_datetime.now.return_value = fixed_time
        
        scheduler.schedule_reminder(sample_reminder)
        scheduler.trigger_reminder(sample_reminder.id)
        
        # Check that last_triggered was updated
        active_reminders = scheduler.get_active_reminders()
        updated_reminder = active_reminders[0]
        assert updated_reminder.last_triggered == fixed_time


class TestReminderExecutor:
    """Test cases for ReminderExecutor class."""
    
    @pytest.fixture
    def mock_scheduler(self):
        """Create a mock scheduler."""
        return Mock(spec=ReminderScheduler)
    
    @pytest.fixture
    def executor(self, mock_scheduler):
        """Create a ReminderExecutor instance for testing."""
        return ReminderExecutor(mock_scheduler)
    
    @pytest.fixture
    def sample_reminder(self):
        """Create a sample reminder for testing."""
        return Reminder(
            id="test_reminder_001",
            time="09:30",
            message="Take your morning medication",
            language="en",
            medication_name="Blood Pressure Tablet",
            dosage="1 tablet",
            special_instructions="Take with food",
            schedule_type=ScheduleType.DAILY.value,
            acknowledgment_required=True,
            retry_attempts=3,
            emergency_contacts=["+1234567890"]
        )
    
    def test_executor_initialization(self, mock_scheduler):
        """Test executor initialization."""
        executor = ReminderExecutor(mock_scheduler)
        
        assert executor.scheduler == mock_scheduler
        assert executor._pending_acknowledgments == {}
        assert executor._retry_counts == {}
    
    def test_execute_reminder_with_acknowledgment(self, executor, sample_reminder):
        """Test executing a reminder that requires acknowledgment."""
        with patch.object(executor, '_deliver_reminder') as mock_deliver:
            reminder_log = executor.execute_reminder(sample_reminder)
            
            assert reminder_log.reminder_id == sample_reminder.id
            assert reminder_log.status == ReminderStatus.DELIVERED.value
            assert reminder_log.retry_count == 0
            assert reminder_log.acknowledged_at is None
            
            # Should be in pending acknowledgments
            assert sample_reminder.id in executor._pending_acknowledgments
            
            mock_deliver.assert_called_once_with(sample_reminder)
    
    def test_execute_reminder_without_acknowledgment(self, executor, sample_reminder):
        """Test executing a reminder that doesn't require acknowledgment."""
        sample_reminder.acknowledgment_required = False
        
        with patch.object(executor, '_deliver_reminder') as mock_deliver:
            reminder_log = executor.execute_reminder(sample_reminder)
            
            assert reminder_log.status == ReminderStatus.ACKNOWLEDGED.value
            assert reminder_log.acknowledged_at is not None
            
            # Should not be in pending acknowledgments
            assert sample_reminder.id not in executor._pending_acknowledgments
            
            mock_deliver.assert_called_once_with(sample_reminder)
    
    def test_execute_reminder_failure(self, executor, sample_reminder):
        """Test executing a reminder that fails."""
        with patch.object(executor, '_deliver_reminder', side_effect=Exception("Delivery failed")):
            with pytest.raises(Exception, match="Delivery failed"):
                reminder_log = executor.execute_reminder(sample_reminder)
    
    def test_acknowledge_reminder(self, executor, sample_reminder):
        """Test acknowledging a reminder."""
        # First execute the reminder
        with patch.object(executor, '_deliver_reminder'):
            executor.execute_reminder(sample_reminder)
        
        # Should be in pending acknowledgments
        assert sample_reminder.id in executor._pending_acknowledgments
        
        # Acknowledge the reminder
        success = executor.acknowledge_reminder(sample_reminder.id)
        
        assert success is True
        assert sample_reminder.id not in executor._pending_acknowledgments
        assert sample_reminder.id not in executor._retry_counts
    
    def test_acknowledge_nonexistent_reminder(self, executor):
        """Test acknowledging a non-existent reminder."""
        success = executor.acknowledge_reminder("nonexistent_id")
        assert success is False
    
    def test_check_missed_reminders(self, executor, sample_reminder):
        """Test checking for missed reminders."""
        # Execute a reminder
        with patch.object(executor, '_deliver_reminder'):
            executor.execute_reminder(sample_reminder)
        
        # Simulate time passing
        past_time = datetime.now() - timedelta(minutes=10)
        executor._pending_acknowledgments[sample_reminder.id] = past_time
        
        with patch.object(executor, '_handle_missed_reminder') as mock_handle:
            missed = executor.check_missed_reminders(timeout_minutes=5)
            
            assert sample_reminder.id in missed
            mock_handle.assert_called_once_with(sample_reminder.id)
    
    def test_check_missed_reminders_within_timeout(self, executor, sample_reminder):
        """Test checking for reminders within timeout period."""
        # Execute a reminder
        with patch.object(executor, '_deliver_reminder'):
            executor.execute_reminder(sample_reminder)
        
        # Recent time (within timeout)
        recent_time = datetime.now() - timedelta(minutes=2)
        executor._pending_acknowledgments[sample_reminder.id] = recent_time
        
        missed = executor.check_missed_reminders(timeout_minutes=5)
        
        assert len(missed) == 0
        assert sample_reminder.id in executor._pending_acknowledgments
    
    def test_handle_missed_reminder_with_retries(self, executor, sample_reminder):
        """Test handling missed reminder with retries available."""
        # Set up pending acknowledgment
        executor._pending_acknowledgments[sample_reminder.id] = datetime.now()
        executor._retry_counts[sample_reminder.id] = 1
        
        # Mock scheduler to return the reminder
        executor.scheduler.get_active_reminders.return_value = [sample_reminder]
        
        executor._handle_missed_reminder(sample_reminder.id)
        
        # Should increment retry count
        assert executor._retry_counts[sample_reminder.id] == 2
        # Should remove from pending acknowledgments
        assert sample_reminder.id not in executor._pending_acknowledgments
    
    def test_handle_missed_reminder_exceeded_retries(self, executor, sample_reminder):
        """Test handling missed reminder that exceeded retry limit."""
        # Set up pending acknowledgment with max retries
        executor._pending_acknowledgments[sample_reminder.id] = datetime.now()
        executor._retry_counts[sample_reminder.id] = sample_reminder.retry_attempts
        
        # Mock scheduler to return the reminder
        executor.scheduler.get_active_reminders.return_value = [sample_reminder]
        
        executor._handle_missed_reminder(sample_reminder.id)
        
        # Should increment retry count beyond limit
        assert executor._retry_counts[sample_reminder.id] == sample_reminder.retry_attempts + 1
        # Should remove from pending acknowledgments
        assert sample_reminder.id not in executor._pending_acknowledgments


class TestIntegration:
    """Integration tests for scheduler and executor working together."""
    
    @pytest.fixture
    def integrated_system(self):
        """Create an integrated scheduler and executor system."""
        callback = Mock()
        scheduler = ReminderScheduler(reminder_callback=callback)
        executor = ReminderExecutor(scheduler)
        scheduler.start()
        
        yield scheduler, executor, callback
        
        scheduler.shutdown()
    
    def test_end_to_end_reminder_flow(self, integrated_system):
        """Test complete reminder flow from scheduling to execution."""
        scheduler, executor, callback = integrated_system
        
        # Create and schedule a reminder
        reminder = Reminder(
            id="integration_test_001",
            time="09:30",
            message="Take your morning medication",
            language="en",
            medication_name="Blood Pressure Tablet",
            dosage="1 tablet",
            schedule_type=ScheduleType.DAILY.value,
            acknowledgment_required=True,
            emergency_contacts=["+1234567890"]
        )
        
        job_id = scheduler.schedule_reminder(reminder)
        assert job_id is not None
        
        # Manually trigger the reminder
        success = scheduler.trigger_reminder(reminder.id)
        assert success is True
        
        # Verify callback was called
        callback.assert_called_once_with(reminder)
        
        # Verify reminder was updated
        active_reminders = scheduler.get_active_reminders()
        assert len(active_reminders) == 1
        assert active_reminders[0].last_triggered is not None


if __name__ == "__main__":
    pytest.main([__file__])