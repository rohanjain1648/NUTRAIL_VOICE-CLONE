"""
Configuration management for the Voice Reminder System.
"""

import os
import yaml
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
from dotenv import load_dotenv
from ..models.data_models import Reminder, Contact


class ConfigManager:
    """Manages configuration loading and validation."""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration manager.
        
        Args:
            config_path: Optional path to configuration file
        """
        self.logger = logging.getLogger(__name__)
        self.config_path = config_path or self._find_config_file()
        self.config = {}
        
        # Load environment variables
        load_dotenv()
    
    def _find_config_file(self) -> str:
        """Find configuration file in standard locations."""
        possible_paths = [
            "config.yaml",
            "config.yml", 
            "config.json",
            "voice_reminder_system/config.yaml",
            os.path.expanduser("~/.voice_reminder_config.yaml")
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        # Return default path if none found
        return "config.yaml"
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default."""
        if os.path.exists(self.config_path):
            self.config = self._load_from_file()
        else:
            self.config = self._create_default_config()
            self._save_config()
        
        # Override with environment variables
        self._apply_env_overrides()
        
        return self.config
    
    def _load_from_file(self) -> Dict[str, Any]:
        """Load configuration from YAML or JSON file."""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                if self.config_path.endswith('.json'):
                    return json.load(f)
                else:
                    return yaml.safe_load(f) or {}
        except Exception as e:
            self.logger.error(f"Error loading config from {self.config_path}: {e}")
            return self._create_default_config()
    
    def _create_default_config(self) -> Dict[str, Any]:
        """Create default configuration."""
        return {
            "voice_settings": {
                "model_path": "models/user_voice.pth",
                "quality_threshold": 0.8,
                "supported_languages": ["en", "hi", "mwr"]
            },
            "system": {
                "audio_output_device": "default",
                "log_level": "INFO",
                "retry_attempts": 3,
                "retry_interval": 300
            },
            "twilio_settings": {
                "account_sid": "",
                "auth_token": "",
                "phone_number": ""
            },
            "reminders": [],
            "emergency_contacts": []
        }
    
    def _apply_env_overrides(self):
        """Apply environment variable overrides."""
        # Twilio settings from environment
        if os.getenv('TWILIO_ACCOUNT_SID'):
            self.config.setdefault('twilio_settings', {})['account_sid'] = os.getenv('TWILIO_ACCOUNT_SID')
        
        if os.getenv('TWILIO_AUTH_TOKEN'):
            self.config.setdefault('twilio_settings', {})['auth_token'] = os.getenv('TWILIO_AUTH_TOKEN')
        
        if os.getenv('TWILIO_PHONE_NUMBER'):
            self.config.setdefault('twilio_settings', {})['phone_number'] = os.getenv('TWILIO_PHONE_NUMBER')
        
        # Log level from environment
        if os.getenv('LOG_LEVEL'):
            self.config.setdefault('system', {})['log_level'] = os.getenv('LOG_LEVEL')
    
    def _save_config(self):
        """Save current configuration to file."""
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(self.config_path) or '.', exist_ok=True)
            
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, indent=2)
            
            self.logger.info(f"Configuration saved to {self.config_path}")
        except Exception as e:
            self.logger.error(f"Error saving config to {self.config_path}: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key."""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """Set configuration value by key."""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save(self):
        """Save current configuration."""
        self._save_config()
    
    def validate_config(self) -> List[str]:
        """Validate configuration and return list of errors."""
        errors = []
        
        # Validate Twilio settings if provided
        twilio_settings = self.get('twilio_settings', {})
        if twilio_settings:
            if not twilio_settings.get('account_sid'):
                errors.append("Twilio account_sid is required")
            if not twilio_settings.get('auth_token'):
                errors.append("Twilio auth_token is required")
            if not twilio_settings.get('phone_number'):
                errors.append("Twilio phone_number is required")
        
        # Validate voice settings
        voice_settings = self.get('voice_settings', {})
        if voice_settings:
            quality_threshold = voice_settings.get('quality_threshold', 0.8)
            if not 0.0 <= quality_threshold <= 1.0:
                errors.append("Voice quality_threshold must be between 0.0 and 1.0")
            
            supported_languages = voice_settings.get('supported_languages', [])
            valid_languages = ["en", "hi", "mwr"]
            for lang in supported_languages:
                if lang not in valid_languages:
                    errors.append(f"Invalid language '{lang}' in supported_languages")
        
        # Validate system settings
        system_settings = self.get('system', {})
        if system_settings:
            retry_attempts = system_settings.get('retry_attempts', 3)
            if not isinstance(retry_attempts, int) or retry_attempts < 0 or retry_attempts > 10:
                errors.append("System retry_attempts must be an integer between 0 and 10")
            
            retry_interval = system_settings.get('retry_interval', 300)
            if not isinstance(retry_interval, int) or retry_interval < 0:
                errors.append("System retry_interval must be a positive integer")
        
        return errors
    
    def add_reminder(self, reminder: Reminder) -> bool:
        """Add a reminder to configuration."""
        try:
            reminders = self.get('reminders', [])
            reminders.append(reminder.to_dict())
            self.set('reminders', reminders)
            return True
        except Exception as e:
            self.logger.error(f"Error adding reminder: {e}")
            return False
    
    def remove_reminder(self, reminder_id: str) -> bool:
        """Remove a reminder from configuration."""
        try:
            reminders = self.get('reminders', [])
            reminders = [r for r in reminders if r.get('id') != reminder_id]
            self.set('reminders', reminders)
            return True
        except Exception as e:
            self.logger.error(f"Error removing reminder: {e}")
            return False
    
    def get_reminders(self) -> List[Reminder]:
        """Get all reminders as Reminder objects."""
        try:
            reminders_data = self.get('reminders', [])
            return [Reminder.from_dict(data) for data in reminders_data]
        except Exception as e:
            self.logger.error(f"Error loading reminders: {e}")
            return []
    
    def add_contact(self, contact: Contact) -> bool:
        """Add an emergency contact to configuration."""
        try:
            contacts = self.get('emergency_contacts', [])
            contacts.append(contact.to_dict())
            self.set('emergency_contacts', contacts)
            return True
        except Exception as e:
            self.logger.error(f"Error adding contact: {e}")
            return False
    
    def remove_contact(self, contact_id: str) -> bool:
        """Remove an emergency contact from configuration."""
        try:
            contacts = self.get('emergency_contacts', [])
            contacts = [c for c in contacts if c.get('id') != contact_id]
            self.set('emergency_contacts', contacts)
            return True
        except Exception as e:
            self.logger.error(f"Error removing contact: {e}")
            return False
    
    def get_contacts(self) -> List[Contact]:
        """Get all emergency contacts as Contact objects."""
        try:
            contacts_data = self.get('emergency_contacts', [])
            return [Contact.from_dict(data) for data in contacts_data]
        except Exception as e:
            self.logger.error(f"Error loading contacts: {e}")
            return []
    
    def update_twilio_settings(self, account_sid: str, auth_token: str, phone_number: str) -> bool:
        """Update Twilio configuration settings."""
        try:
            twilio_settings = {
                'account_sid': account_sid,
                'auth_token': auth_token,
                'phone_number': phone_number
            }
            self.set('twilio_settings', twilio_settings)
            return True
        except Exception as e:
            self.logger.error(f"Error updating Twilio settings: {e}")
            return False
    
    def is_twilio_configured(self) -> bool:
        """Check if Twilio is properly configured."""
        twilio_settings = self.get('twilio_settings', {})
        return bool(
            twilio_settings.get('account_sid') and
            twilio_settings.get('auth_token') and
            twilio_settings.get('phone_number')
        )