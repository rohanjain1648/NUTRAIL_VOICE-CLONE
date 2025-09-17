"""
Unit tests for data models.
"""

import pytest
from datetime import datetime, timedelta
from voice_reminder_system.models.data_models import (
    Reminder, Contact, NotificationLog, VoiceModel, ReminderLog,
    ScheduleType, NotificationStatus, ReminderStatus, NotificationType
)


class TestReminder:
    """Test cases for Reminder model."""
    
    def test_valid_reminder_creation(self):
        """Test creating a valid reminder."""
        reminder = Reminder(
            id="test_001",
            time="09:00",
            message="Take your morning medicine",
            language="en",
            medication_name="Blood pressure tablet",
            dosage="1 tablet",
            special_instructions="Take with food"
        )
        
        assert reminder.id == "test_001"
        assert reminder.time == "09:00"
        assert reminder.language == "en"
        assert reminder.active is True
        assert reminder.acknowledgment_required is True
        assert reminder.schedule_type == ScheduleType.DAILY.value
        assert reminder.retry_attempts == 3
    
    def test_invalid_time_format(self):
        """Test reminder creation with invalid time format."""
        with pytest.raises(ValueError, match="Invalid time format"):
            Reminder(
                id="test_002",
                time="25:00",  # Invalid hour
                message="Test message",
                language="en",
                medication_name="Test med",
                dosage="1 tablet"
            )
    
    def test_invalid_language(self):
        """Test reminder creation with invalid language."""
        with pytest.raises(ValueError, match="Invalid language"):
            Reminder(
                id="test_003",
                time="09:00",
                message="Test message",
                language="fr",  # Invalid language
                medication_name="Test med",
                dosage="1 tablet"
            )
    
    def test_invalid_schedule_type(self):
        """Test reminder creation with invalid schedule type."""
        with pytest.raises(ValueError, match="Invalid schedule type"):
            Reminder(
                id="test_004",
                time="09:00",
                message="Test message",
                language="en",
                medication_name="Test med",
                dosage="1 tablet",
                schedule_type="invalid_type"
            )
    
    def test_custom_schedule_without_interval(self):
        """Test custom schedule type without interval_days."""
        with pytest.raises(ValueError, match="interval_days must be provided"):
            Reminder(
                id="test_005",
                time="09:00",
                message="Test message",
                language="en",
                medication_name="Test med",
                dosage="1 tablet",
                schedule_type=ScheduleType.CUSTOM.value
            )
    
    def test_invalid_phone_number(self):
        """Test reminder with invalid emergency contact phone number."""
        with pytest.raises(ValueError, match="Invalid phone number format"):
            Reminder(
                id="test_006",
                time="09:00",
                message="Test message",
                language="en",
                medication_name="Test med",
                dosage="1 tablet",
                emergency_contacts=["invalid_phone"]
            )
    
    def test_invalid_retry_attempts(self):
        """Test reminder with invalid retry attempts."""
        with pytest.raises(ValueError, match="retry_attempts must be between 0 and 10"):
            Reminder(
                id="test_007",
                time="09:00",
                message="Test message",
                language="en",
                medication_name="Test med",
                dosage="1 tablet",
                retry_attempts=15
            )
    
    def test_reminder_to_dict(self):
        """Test converting reminder to dictionary."""
        reminder = Reminder(
            id="test_008",
            time="14:30",
            message="Afternoon medicine",
            language="hi",
            medication_name="Diabetes tablet",
            dosage="2 tablets"
        )
        
        data = reminder.to_dict()
        assert data['id'] == "test_008"
        assert data['time'] == "14:30"
        assert data['language'] == "hi"
        assert isinstance(data['created_at'], str)
    
    def test_reminder_from_dict(self):
        """Test creating reminder from dictionary."""
        data = {
            'id': "test_009",
            'time': "20:00",
            'message': "Evening medicine",
            'language': "mwr",
            'medication_name': "Heart tablet",
            'dosage': "1 tablet",
            'special_instructions': "",
            'active': True,
            'created_at': datetime.now().isoformat(),
            'acknowledgment_required': True,
            'schedule_type': ScheduleType.DAILY.value,
            'retry_attempts': 3,
            'emergency_contacts': ["+919876543210"]
        }
        
        reminder = Reminder.from_dict(data)
        assert reminder.id == "test_009"
        assert reminder.language == "mwr"
        assert isinstance(reminder.created_at, datetime)


class TestContact:
    """Test cases for Contact model."""
    
    def test_valid_contact_creation(self):
        """Test creating a valid contact."""
        contact = Contact(
            id="contact_001",
            name="John Doe",
            phone_number="+919876543210",
            relationship="son"
        )
        
        assert contact.id == "contact_001"
        assert contact.name == "John Doe"
        assert contact.priority == 1
        assert contact.preferred_language == "en"
        assert contact.sms_enabled is True
        assert contact.call_enabled is True
    
    def test_invalid_phone_number(self):
        """Test contact creation with invalid phone number."""
        with pytest.raises(ValueError, match="Invalid phone number format"):
            Contact(
                id="contact_002",
                name="Jane Doe",
                phone_number="invalid_phone",
                relationship="daughter"
            )
    
    def test_invalid_priority(self):
        """Test contact creation with invalid priority."""
        with pytest.raises(ValueError, match="Priority must be between 1 and 10"):
            Contact(
                id="contact_003",
                name="Bob Smith",
                phone_number="+919876543210",
                relationship="caregiver",
                priority=15
            )
    
    def test_invalid_language(self):
        """Test contact creation with invalid language."""
        with pytest.raises(ValueError, match="Invalid language"):
            Contact(
                id="contact_004",
                name="Alice Johnson",
                phone_number="+919876543210",
                relationship="nurse",
                preferred_language="fr"
            )
    
    def test_contact_to_dict(self):
        """Test converting contact to dictionary."""
        contact = Contact(
            id="contact_005",
            name="Mike Wilson",
            phone_number="+919876543210",
            relationship="friend",
            priority=2,
            preferred_language="hi"
        )
        
        data = contact.to_dict()
        assert data['id'] == "contact_005"
        assert data['name'] == "Mike Wilson"
        assert data['priority'] == 2
        assert data['preferred_language'] == "hi"
    
    def test_contact_from_dict(self):
        """Test creating contact from dictionary."""
        data = {
            'id': "contact_006",
            'name': "Sarah Davis",
            'phone_number': "+919876543210",
            'relationship': "daughter",
            'priority': 1,
            'preferred_language': "mwr",
            'sms_enabled': True,
            'call_enabled': False
        }
        
        contact = Contact.from_dict(data)
        assert contact.id == "contact_006"
        assert contact.call_enabled is False
        assert contact.preferred_language == "mwr"


class TestNotificationLog:
    """Test cases for NotificationLog model."""
    
    def test_valid_notification_log_creation(self):
        """Test creating a valid notification log."""
        log = NotificationLog(
            id="log_001",
            reminder_id="reminder_001",
            contact_id="contact_001",
            notification_type=NotificationType.SMS.value,
            message_content="Missed medication reminder"
        )
        
        assert log.id == "log_001"
        assert log.notification_type == NotificationType.SMS.value
        assert log.status == NotificationStatus.SENT.value
        assert isinstance(log.sent_at, datetime)
    
    def test_invalid_notification_type(self):
        """Test notification log with invalid type."""
        with pytest.raises(ValueError, match="Invalid notification type"):
            NotificationLog(
                id="log_002",
                reminder_id="reminder_001",
                contact_id="contact_001",
                notification_type="invalid_type"
            )
    
    def test_invalid_status(self):
        """Test notification log with invalid status."""
        with pytest.raises(ValueError, match="Invalid status"):
            NotificationLog(
                id="log_003",
                reminder_id="reminder_001",
                contact_id="contact_001",
                notification_type=NotificationType.CALL.value,
                status="invalid_status"
            )
    
    def test_notification_log_to_dict(self):
        """Test converting notification log to dictionary."""
        log = NotificationLog(
            id="log_004",
            reminder_id="reminder_002",
            contact_id="contact_002",
            notification_type=NotificationType.CALL.value,
            status=NotificationStatus.DELIVERED.value,
            cost=0.05
        )
        
        data = log.to_dict()
        assert data['id'] == "log_004"
        assert data['notification_type'] == NotificationType.CALL.value
        assert data['cost'] == 0.05
        assert isinstance(data['sent_at'], str)


class TestVoiceModel:
    """Test cases for VoiceModel model."""
    
    def test_valid_voice_model_creation(self):
        """Test creating a valid voice model."""
        model = VoiceModel(
            model_path="/path/to/model.pth",
            language_support=["en", "hi"],
            quality_score=0.85,
            sample_count=50,
            model_size_mb=25.5
        )
        
        assert model.model_path == "/path/to/model.pth"
        assert model.quality_score == 0.85
        assert len(model.language_support) == 2
        assert isinstance(model.created_at, datetime)
    
    def test_invalid_quality_score(self):
        """Test voice model with invalid quality score."""
        with pytest.raises(ValueError, match="Quality score must be between 0.0 and 1.0"):
            VoiceModel(
                model_path="/path/to/model.pth",
                quality_score=1.5
            )
    
    def test_invalid_sample_count(self):
        """Test voice model with invalid sample count."""
        with pytest.raises(ValueError, match="Sample count cannot be negative"):
            VoiceModel(
                model_path="/path/to/model.pth",
                sample_count=-5
            )
    
    def test_invalid_model_size(self):
        """Test voice model with invalid model size."""
        with pytest.raises(ValueError, match="Model size cannot be negative"):
            VoiceModel(
                model_path="/path/to/model.pth",
                model_size_mb=-10.0
            )
    
    def test_invalid_language_support(self):
        """Test voice model with invalid language support."""
        with pytest.raises(ValueError, match="Invalid language"):
            VoiceModel(
                model_path="/path/to/model.pth",
                language_support=["en", "fr"]  # fr is not supported
            )


class TestReminderLog:
    """Test cases for ReminderLog model."""
    
    def test_valid_reminder_log_creation(self):
        """Test creating a valid reminder log."""
        log = ReminderLog(
            id="rlog_001",
            reminder_id="reminder_001",
            status=ReminderStatus.ACKNOWLEDGED.value,
            retry_count=1,
            audio_duration=15.5
        )
        
        assert log.id == "rlog_001"
        assert log.status == ReminderStatus.ACKNOWLEDGED.value
        assert log.retry_count == 1
        assert log.audio_duration == 15.5
        assert isinstance(log.triggered_at, datetime)
    
    def test_invalid_status(self):
        """Test reminder log with invalid status."""
        with pytest.raises(ValueError, match="Invalid status"):
            ReminderLog(
                id="rlog_002",
                reminder_id="reminder_001",
                status="invalid_status"
            )
    
    def test_invalid_retry_count(self):
        """Test reminder log with invalid retry count."""
        with pytest.raises(ValueError, match="Retry count cannot be negative"):
            ReminderLog(
                id="rlog_003",
                reminder_id="reminder_001",
                retry_count=-1
            )
    
    def test_invalid_audio_duration(self):
        """Test reminder log with invalid audio duration."""
        with pytest.raises(ValueError, match="Audio duration cannot be negative"):
            ReminderLog(
                id="rlog_004",
                reminder_id="reminder_001",
                audio_duration=-5.0
            )
    
    def test_reminder_log_to_dict(self):
        """Test converting reminder log to dictionary."""
        log = ReminderLog(
            id="rlog_005",
            reminder_id="reminder_002",
            acknowledged_at=datetime.now(),
            status=ReminderStatus.ACKNOWLEDGED.value,
            retry_count=0,
            audio_duration=12.3
        )
        
        data = log.to_dict()
        assert data['id'] == "rlog_005"
        assert data['status'] == ReminderStatus.ACKNOWLEDGED.value
        assert isinstance(data['triggered_at'], str)
        assert isinstance(data['acknowledged_at'], str)
    
    def test_reminder_log_from_dict(self):
        """Test creating reminder log from dictionary."""
        now = datetime.now()
        data = {
            'id': "rlog_006",
            'reminder_id': "reminder_003",
            'triggered_at': now.isoformat(),
            'acknowledged_at': (now + timedelta(minutes=1)).isoformat(),
            'status': ReminderStatus.ACKNOWLEDGED.value,
            'retry_count': 0,
            'audio_duration': 8.7
        }
        
        log = ReminderLog.from_dict(data)
        assert log.id == "rlog_006"
        assert isinstance(log.triggered_at, datetime)
        assert isinstance(log.acknowledged_at, datetime)
        assert log.audio_duration == 8.7