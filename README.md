# Voice Reminder System

A voice cloning AI system that provides personalized medication and health reminders for elderly users. The system clones the user's voice to deliver reminders in a familiar, comforting tone and supports multiple languages including Hindi, Marwadi, and English.

## Project Structure

```
voice_reminder_system/
├── main.py                     # Main application entry point
├── requirements.txt            # Python dependencies
├── config.yaml                 # Configuration file (auto-generated)
├── README.md                   # This file
├── logs/                       # Application logs
└── voice_reminder_system/      # Main package
    ├── __init__.py
    ├── models/                 # Data models
    │   └── __init__.py
    ├── audio/                  # Audio processing and voice cloning
    │   └── __init__.py
    ├── web/                    # Web interface
    │   └── __init__.py
    └── core/                   # Core modules
        ├── __init__.py
        ├── config.py           # Configuration management
        └── logger.py           # Logging setup
```

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py
```

## Configuration

The system uses a YAML configuration file (`config.yaml`) that is automatically created with default settings on first run. You can also use environment variables for sensitive settings like Twilio credentials:

- `TWILIO_ACCOUNT_SID`
- `TWILIO_AUTH_TOKEN` 
- `TWILIO_PHONE_NUMBER`
- `LOG_LEVEL`

## Features

- Voice cloning for personalized reminders
- Multi-language support (English, Hindi, Marwadi)
- Flexible scheduling (daily, weekly, monthly, custom intervals)
- SMS and voice call notifications for missed reminders
- Web interface for configuration and testing
- Comprehensive logging and monitoring

## Requirements

This system addresses the following key requirements:
- Voice cloning with quality validation (Req 1.1-1.3)
- Multi-language reminder support (Req 2.1-2.4)
- Flexible scheduling system (Req 3.1-3.6)
- Emergency notification system (Req 11.1-11.6)
- Lightweight and easy setup (Req 9.1, 9.3)

## Development Status

This is the initial project structure. Additional functionality will be implemented in subsequent development phases.