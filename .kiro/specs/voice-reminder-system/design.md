# Design Document

## Overview

The Voice Reminder System is a Python-based application that combines voice cloning technology with scheduled reminder functionality. The system uses modern TTS (Text-to-Speech) libraries for voice synthesis, supports multiple languages, and provides a simple web interface for configuration and testing. The architecture prioritizes simplicity, reliability, and ease of deployment while maintaining high-quality voice output.

## Architecture

The system follows a modular architecture with clear separation of concerns:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Interface │    │  Voice Engine   │    │  Scheduler      │
│   (Flask/HTML)  │◄──►│  (TTS/Cloning)  │◄──►│  (APScheduler)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Configuration  │    │  Audio Storage  │    │  Reminder Logs  │
│   (JSON/YAML)   │    │   (WAV files)   │    │   (SQLite)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                                              │
         ▼                                              ▼
┌─────────────────┐                            ┌─────────────────┐
│ Notification    │                            │ Emergency       │
│ Engine (Twilio) │◄───────────────────────────│ Contact System  │
└─────────────────┘                            └─────────────────┘
```

### Core Components

1. **Voice Engine**: Handles voice cloning and speech synthesis
2. **Scheduler**: Manages time-based reminder triggers with flexible intervals
3. **Notification Engine**: Handles SMS and phone call alerts via Twilio API
4. **Web Interface**: Provides user interaction and testing capabilities
5. **Configuration Manager**: Handles settings and reminder definitions
6. **Audio Manager**: Processes voice samples and manages audio output
7. **Language Manager**: Handles multilingual text processing and pronunciation

## Components and Interfaces

### Voice Engine Component

**Purpose**: Core voice cloning and speech synthesis functionality

**Key Classes**:
- `VoiceCloner`: Processes voice samples and creates voice models
- `SpeechSynthesizer`: Generates speech from text using cloned voice
- `LanguageProcessor`: Handles text processing for different languages

**Interfaces**:
```python
class VoiceEngine:
    def clone_voice(self, audio_samples: List[str]) -> VoiceModel
    def synthesize_speech(self, text: str, language: str, voice_model: VoiceModel) -> AudioFile
    def test_voice_quality(self, voice_model: VoiceModel, test_phrase: str) -> QualityScore
```

**Technology Stack**:
- **Primary**: Coqui TTS (open-source, supports voice cloning)
- **Alternative**: pyttsx3 with voice modification for simpler implementation
- **Audio Processing**: librosa, soundfile for audio manipulation
- **Language Support**: Custom pronunciation dictionaries for Hindi/Marwadi

### Scheduler Component

**Purpose**: Time-based reminder management and execution with flexible scheduling

**Key Classes**:
- `ReminderScheduler`: Manages scheduled tasks with daily/weekly/custom intervals
- `ReminderExecutor`: Handles reminder delivery and retry logic
- `NotificationManager`: Manages alerts and acknowledgments

**Interfaces**:
```python
class ReminderScheduler:
    def schedule_reminder(self, reminder: Reminder) -> str
    def schedule_recurring_reminder(self, reminder: Reminder, interval: str) -> str
    def cancel_reminder(self, reminder_id: str) -> bool
    def get_active_reminders(self) -> List[Reminder]
    def trigger_reminder(self, reminder_id: str) -> bool
```

**Technology Stack**:
- **APScheduler**: For robust job scheduling with cron-like intervals
- **SQLite**: For reminder persistence
- **Threading**: For non-blocking reminder execution

### Notification Engine Component

**Purpose**: SMS and phone call notifications for missed reminders

**Key Classes**:
- `TwilioNotifier`: Handles SMS and voice call integration
- `EmergencyContactManager`: Manages contact lists and escalation
- `NotificationLogger`: Tracks all notification attempts

**Interfaces**:
```python
class NotificationEngine:
    def send_sms(self, phone_number: str, message: str, language: str) -> bool
    def make_voice_call(self, phone_number: str, audio_file: str) -> bool
    def escalate_notification(self, reminder_id: str, contacts: List[Contact]) -> bool
    def log_notification(self, notification: NotificationLog) -> None
```

**Technology Stack**:
- **Twilio API**: For SMS and voice call functionality
- **Alternative APIs**: Exotel, Vonage for regional support
- **Audio Processing**: Convert cloned voice to phone-compatible formats

### Web Interface Component

**Purpose**: User interaction, configuration, and testing interface

**Key Features**:
- Voice sample recording and upload
- Reminder configuration forms
- Real-time testing interface
- Reminder history and logs
- Language selection and preview

**Technology Stack**:
- **Flask**: Lightweight web framework
- **HTML5**: For audio recording capabilities
- **JavaScript**: For interactive features
- **Bootstrap**: For responsive UI design

### Configuration Manager

**Purpose**: Centralized configuration and settings management

**Configuration Structure**:
```yaml
voice_settings:
  model_path: "models/user_voice.pth"
  quality_threshold: 0.8
  supported_languages: ["en", "hi", "mwr"]

reminders:
  - id: "med_001"
    time: "09:00"
    message: "Time to take your morning medicine"
    language: "hi"
    medication: "Blood pressure tablet"
    dosage: "1 tablet"
    schedule_type: "daily"
    retry_attempts: 3
    emergency_contacts: ["+91XXXXXXXXXX", "+91YYYYYYYYYY"]

twilio_settings:
  account_sid: "your_twilio_account_sid"
  auth_token: "your_twilio_auth_token"
  phone_number: "+1234567890"  # Twilio phone number
  
emergency_contacts:
  - name: "Son"
    phone: "+91XXXXXXXXXX"
    priority: 1
    language: "en"

system:
  audio_output_device: "default"
  log_level: "INFO"
  retry_attempts: 3
  retry_interval: 300  # 5 minutes
```

## Data Models

### Reminder Model
```python
@dataclass
class Reminder:
    id: str
    time: str  # HH:MM format
    message: str
    language: str  # "en", "hi", "mwr"
    medication_name: str
    dosage: str
    special_instructions: str
    active: bool
    created_at: datetime
    last_triggered: Optional[datetime]
    acknowledgment_required: bool
    schedule_type: str  # "once", "daily", "weekly", "monthly", "custom"
    interval_days: Optional[int]  # For custom intervals
    end_date: Optional[datetime]  # When to stop recurring reminders
    retry_attempts: int  # Number of retries before escalation
    emergency_contacts: List[str]  # Phone numbers for escalation
```

### Contact Model
```python
@dataclass
class Contact:
    id: str
    name: str
    phone_number: str
    relationship: str  # "son", "daughter", "caregiver", etc.
    priority: int  # 1 = highest priority
    preferred_language: str
    sms_enabled: bool
    call_enabled: bool
```

### NotificationLog Model
```python
@dataclass
class NotificationLog:
    id: str
    reminder_id: str
    contact_id: str
    notification_type: str  # "sms", "call"
    sent_at: datetime
    status: str  # "sent", "delivered", "failed", "answered", "no_answer"
    message_content: str
    cost: Optional[float]  # API usage cost tracking
```

### VoiceModel
```python
@dataclass
class VoiceModel:
    model_path: str
    language_support: List[str]
    quality_score: float
    created_at: datetime
    sample_count: int
    model_size_mb: float
```

### ReminderLog
```python
@dataclass
class ReminderLog:
    id: str
    reminder_id: str
    triggered_at: datetime
    acknowledged_at: Optional[datetime]
    status: str  # "delivered", "acknowledged", "missed", "failed"
    retry_count: int
    audio_duration: float
```

## Error Handling

### Voice Processing Errors
- **Insufficient Audio Quality**: Request additional voice samples with guidance
- **Model Generation Failure**: Fallback to basic TTS with voice modification
- **Language Processing Errors**: Graceful degradation to English with notification

### Scheduling Errors
- **System Time Issues**: Log errors and attempt retry with time validation
- **Audio Device Unavailable**: Queue reminders and retry with different output device
- **Concurrent Reminder Conflicts**: Implement queuing system with priority handling

### Audio Playback Errors
- **Device Not Found**: Attempt alternative audio devices with user notification
- **Audio Format Issues**: Convert audio format automatically
- **Volume/Accessibility**: Provide visual backup notifications

### Recovery Strategies
```python
class ErrorHandler:
    def handle_voice_error(self, error: VoiceError) -> RecoveryAction
    def handle_scheduling_error(self, error: SchedulingError) -> RecoveryAction
    def handle_audio_error(self, error: AudioError) -> RecoveryAction
    def log_error(self, error: Exception, context: Dict) -> None
```

## Testing Strategy

### Unit Testing
- **Voice Engine**: Test voice cloning with sample audio files
- **Scheduler**: Test reminder scheduling and triggering logic
- **Language Processing**: Test text processing for all supported languages
- **Configuration**: Test configuration loading and validation

### Integration Testing
- **End-to-End Reminder Flow**: Test complete reminder creation to delivery
- **Multi-language Voice Generation**: Test voice synthesis across languages
- **Scheduler Integration**: Test scheduled reminders with actual time triggers
- **Web Interface Integration**: Test UI interactions with backend services

### Manual Testing Scenarios
1. **Voice Quality Assessment**: Record voice samples and evaluate output quality
2. **Language Accuracy**: Test pronunciation and clarity in Hindi, Marwadi, English
3. **Timing Accuracy**: Verify reminders trigger at exact scheduled times
4. **User Experience**: Test complete workflow from setup to reminder delivery
5. **Error Recovery**: Test system behavior under various failure conditions

### Performance Testing
- **Voice Generation Speed**: Ensure speech synthesis completes within 2-3 seconds
- **Memory Usage**: Monitor memory consumption during voice model loading
- **Concurrent Reminders**: Test system behavior with multiple simultaneous reminders
- **Long-term Stability**: Test system reliability over extended periods

### Test Data Requirements
- **Voice Samples**: Minimum 10 sentences in each supported language
- **Test Phrases**: Standardized phrases for quality assessment
- **Medication Names**: Common medication names in all languages
- **Time Scenarios**: Various time formats and edge cases (midnight, noon, etc.)

## Implementation Phases

### Phase 1: Core Voice Engine
- Basic TTS integration with Coqui TTS
- Simple voice cloning with quality validation
- English language support only
- Command-line testing interface

### Phase 2: Scheduling System
- APScheduler integration
- Basic reminder creation and triggering
- SQLite database for persistence
- Simple audio playback

### Phase 3: Multilingual Support
- Hindi and Marwadi language processing
- Language-specific pronunciation handling
- Multi-language voice model training
- Language selection interface

### Phase 4: Web Interface
- Flask web application
- Voice recording and upload functionality
- Reminder management interface
- Real-time testing capabilities

### Phase 5: Production Features
- Error handling and recovery
- Logging and monitoring
- Configuration management
- Deployment packaging