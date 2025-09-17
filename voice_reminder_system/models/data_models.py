"""
Data models for the Voice Reminder System.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any
import re
from enum import Enum


class ScheduleType(Enum):
    """Enumeration for reminder schedule types."""
    ONCE = "once"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    CUSTOM = "custom"


class NotificationStatus(Enum):
    """Enumeration for notification status."""
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    ANSWERED = "answered"
    NO_ANSWER = "no_answer"


class ReminderStatus(Enum):
    """Enumeration for reminder status."""
    DELIVERED = "delivered"
    ACKNOWLEDGED = "acknowledged"
    MISSED = "missed"
    FAILED = "failed"


class NotificationType(Enum):
    """Enumeration for notification types."""
    SMS = "sms"
    CALL = "call"


@dataclass
class Reminder:
    """Data model for medication reminders."""
    id: str
    time: str  # HH:MM format
    message: str
    language: str  # "en", "hi", "mwr"
    medication_name: str
    dosage: str
    special_instructions: str = ""
    active: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    last_triggered: Optional[datetime] = None
    acknowledgment_required: bool = True
    schedule_type: str = ScheduleType.DAILY.value
    interval_days: Optional[int] = None  # For custom intervals
    end_date: Optional[datetime] = None  # When to stop recurring reminders
    retry_attempts: int = 3  # Number of retries before escalation
    emergency_contacts: List[str] = field(default_factory=list)  # Phone numbers for escalation

    def __post_init__(self):
        """Validate reminder data after initialization."""
        self._validate_time()
        self._validate_language()
        self._validate_schedule_type()
        self._validate_phone_numbers()
        self._validate_retry_attempts()

    def _validate_time(self):
        """Validate time format (HH:MM)."""
        if not re.match(r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$', self.time):
            raise ValueError(f"Invalid time format: {self.time}. Expected HH:MM format.")

    def _validate_language(self):
        """Validate language code."""
        valid_languages = ["en", "hi", "mwr"]
        if self.language not in valid_languages:
            raise ValueError(f"Invalid language: {self.language}. Must be one of {valid_languages}")

    def _validate_schedule_type(self):
        """Validate schedule type."""
        valid_types = [e.value for e in ScheduleType]
        if self.schedule_type not in valid_types:
            raise ValueError(f"Invalid schedule type: {self.schedule_type}. Must be one of {valid_types}")
        
        # If custom schedule, interval_days must be provided
        if self.schedule_type == ScheduleType.CUSTOM.value and self.interval_days is None:
            raise ValueError("interval_days must be provided for custom schedule type")

    def _validate_phone_numbers(self):
        """Validate emergency contact phone numbers."""
        phone_pattern = r'^\+?[1-9]\d{1,14}$'  # Basic international phone number format
        for phone in self.emergency_contacts:
            if not re.match(phone_pattern, phone):
                raise ValueError(f"Invalid phone number format: {phone}")

    def _validate_retry_attempts(self):
        """Validate retry attempts."""
        if self.retry_attempts < 0 or self.retry_attempts > 10:
            raise ValueError("retry_attempts must be between 0 and 10")

    def to_dict(self) -> Dict[str, Any]:
        """Convert reminder to dictionary."""
        return {
            'id': self.id,
            'time': self.time,
            'message': self.message,
            'language': self.language,
            'medication_name': self.medication_name,
            'dosage': self.dosage,
            'special_instructions': self.special_instructions,
            'active': self.active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_triggered': self.last_triggered.isoformat() if self.last_triggered else None,
            'acknowledgment_required': self.acknowledgment_required,
            'schedule_type': self.schedule_type,
            'interval_days': self.interval_days,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'retry_attempts': self.retry_attempts,
            'emergency_contacts': self.emergency_contacts
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Reminder':
        """Create reminder from dictionary."""
        # Convert datetime strings back to datetime objects
        if data.get('created_at'):
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if data.get('last_triggered'):
            data['last_triggered'] = datetime.fromisoformat(data['last_triggered'])
        if data.get('end_date'):
            data['end_date'] = datetime.fromisoformat(data['end_date'])
        
        return cls(**data)


@dataclass
class Contact:
    """Data model for emergency contacts."""
    id: str
    name: str
    phone_number: str
    relationship: str  # "son", "daughter", "caregiver", etc.
    priority: int = 1  # 1 = highest priority
    preferred_language: str = "en"
    sms_enabled: bool = True
    call_enabled: bool = True

    def __post_init__(self):
        """Validate contact data after initialization."""
        self._validate_phone_number()
        self._validate_priority()
        self._validate_language()

    def _validate_phone_number(self):
        """Validate phone number format."""
        phone_pattern = r'^\+?[1-9]\d{1,14}$'  # Basic international phone number format
        if not re.match(phone_pattern, self.phone_number):
            raise ValueError(f"Invalid phone number format: {self.phone_number}")

    def _validate_priority(self):
        """Validate priority level."""
        if self.priority < 1 or self.priority > 10:
            raise ValueError("Priority must be between 1 and 10")

    def _validate_language(self):
        """Validate language code."""
        valid_languages = ["en", "hi", "mwr"]
        if self.preferred_language not in valid_languages:
            raise ValueError(f"Invalid language: {self.preferred_language}. Must be one of {valid_languages}")

    def to_dict(self) -> Dict[str, Any]:
        """Convert contact to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'phone_number': self.phone_number,
            'relationship': self.relationship,
            'priority': self.priority,
            'preferred_language': self.preferred_language,
            'sms_enabled': self.sms_enabled,
            'call_enabled': self.call_enabled
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Contact':
        """Create contact from dictionary."""
        return cls(**data)


@dataclass
class NotificationLog:
    """Data model for notification logs."""
    id: str
    reminder_id: str
    contact_id: str
    notification_type: str  # "sms", "call"
    sent_at: datetime = field(default_factory=datetime.now)
    status: str = NotificationStatus.SENT.value  # "sent", "delivered", "failed", "answered", "no_answer"
    message_content: str = ""
    cost: Optional[float] = None  # API usage cost tracking

    def __post_init__(self):
        """Validate notification log data after initialization."""
        self._validate_notification_type()
        self._validate_status()

    def _validate_notification_type(self):
        """Validate notification type."""
        valid_types = [e.value for e in NotificationType]
        if self.notification_type not in valid_types:
            raise ValueError(f"Invalid notification type: {self.notification_type}. Must be one of {valid_types}")

    def _validate_status(self):
        """Validate notification status."""
        valid_statuses = [e.value for e in NotificationStatus]
        if self.status not in valid_statuses:
            raise ValueError(f"Invalid status: {self.status}. Must be one of {valid_statuses}")

    def to_dict(self) -> Dict[str, Any]:
        """Convert notification log to dictionary."""
        return {
            'id': self.id,
            'reminder_id': self.reminder_id,
            'contact_id': self.contact_id,
            'notification_type': self.notification_type,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'status': self.status,
            'message_content': self.message_content,
            'cost': self.cost
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'NotificationLog':
        """Create notification log from dictionary."""
        if data.get('sent_at'):
            data['sent_at'] = datetime.fromisoformat(data['sent_at'])
        
        return cls(**data)


@dataclass
class VoiceModel:
    """Data model for voice models."""
    model_path: str
    language_support: List[str] = field(default_factory=lambda: ["en"])
    quality_score: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)
    sample_count: int = 0
    model_size_mb: float = 0.0

    def __post_init__(self):
        """Validate voice model data after initialization."""
        self._validate_quality_score()
        self._validate_sample_count()
        self._validate_model_size()
        self._validate_languages()

    def _validate_quality_score(self):
        """Validate quality score range."""
        if not 0.0 <= self.quality_score <= 1.0:
            raise ValueError("Quality score must be between 0.0 and 1.0")

    def _validate_sample_count(self):
        """Validate sample count."""
        if self.sample_count < 0:
            raise ValueError("Sample count cannot be negative")

    def _validate_model_size(self):
        """Validate model size."""
        if self.model_size_mb < 0:
            raise ValueError("Model size cannot be negative")

    def _validate_languages(self):
        """Validate supported languages."""
        valid_languages = ["en", "hi", "mwr"]
        for lang in self.language_support:
            if lang not in valid_languages:
                raise ValueError(f"Invalid language: {lang}. Must be one of {valid_languages}")

    def to_dict(self) -> Dict[str, Any]:
        """Convert voice model to dictionary."""
        return {
            'model_path': self.model_path,
            'language_support': self.language_support,
            'quality_score': self.quality_score,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'sample_count': self.sample_count,
            'model_size_mb': self.model_size_mb
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VoiceModel':
        """Create voice model from dictionary."""
        if data.get('created_at'):
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        
        return cls(**data)


@dataclass
class ReminderLog:
    """Data model for reminder execution logs."""
    id: str
    reminder_id: str
    triggered_at: datetime = field(default_factory=datetime.now)
    acknowledged_at: Optional[datetime] = None
    status: str = ReminderStatus.DELIVERED.value  # "delivered", "acknowledged", "missed", "failed"
    retry_count: int = 0
    audio_duration: float = 0.0

    def __post_init__(self):
        """Validate reminder log data after initialization."""
        self._validate_status()
        self._validate_retry_count()
        self._validate_audio_duration()

    def _validate_status(self):
        """Validate reminder status."""
        valid_statuses = [e.value for e in ReminderStatus]
        if self.status not in valid_statuses:
            raise ValueError(f"Invalid status: {self.status}. Must be one of {valid_statuses}")

    def _validate_retry_count(self):
        """Validate retry count."""
        if self.retry_count < 0:
            raise ValueError("Retry count cannot be negative")

    def _validate_audio_duration(self):
        """Validate audio duration."""
        if self.audio_duration < 0:
            raise ValueError("Audio duration cannot be negative")

    def to_dict(self) -> Dict[str, Any]:
        """Convert reminder log to dictionary."""
        return {
            'id': self.id,
            'reminder_id': self.reminder_id,
            'triggered_at': self.triggered_at.isoformat() if self.triggered_at else None,
            'acknowledged_at': self.acknowledged_at.isoformat() if self.acknowledged_at else None,
            'status': self.status,
            'retry_count': self.retry_count,
            'audio_duration': self.audio_duration
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ReminderLog':
        """Create reminder log from dictionary."""
        if data.get('triggered_at'):
            data['triggered_at'] = datetime.fromisoformat(data['triggered_at'])
        if data.get('acknowledged_at'):
            data['acknowledged_at'] = datetime.fromisoformat(data['acknowledged_at'])
        
        return cls(**data)