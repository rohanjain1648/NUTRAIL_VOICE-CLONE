#!/usr/bin/env python3
"""
Main entry point for the Voice Reminder System.
"""

import os
import sys
import logging
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from voice_reminder_system.core.config import ConfigManager
from voice_reminder_system.core.logger import setup_logging


def main():
    """Main application entry point."""
    try:
        # Setup logging
        setup_logging()
        logger = logging.getLogger(__name__)
        
        logger.info("Starting Voice Reminder System...")
        
        # Load configuration
        config_manager = ConfigManager()
        config = config_manager.load_config()
        
        logger.info(f"Configuration loaded successfully")
        logger.info(f"Supported languages: {config.get('voice_settings', {}).get('supported_languages', [])}")
        
        # TODO: Initialize other components in subsequent tasks
        # - Voice Engine
        # - Scheduler
        # - Web Interface
        
        logger.info("Voice Reminder System initialized successfully")
        
    except Exception as e:
        print(f"Error starting Voice Reminder System: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()