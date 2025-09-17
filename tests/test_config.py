"""
Unit tests for configuration management.
"""

import pytest
import tempfile
import os
import yaml
import json
from datetime import datetime
from voice_reminder_system.core.config import ConfigManager
from voice_reminder_system.models.data_models import Reminder, Contact


class TestConfigManager:
    """Test cases for ConfigManager."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        self.temp_dir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.temp_dir, "test_config.yaml")
    
    def teardown_method(self):
        """Clean up after each test."""
        if os.path.exists(self.config_path):
            os.remove(self.config_path)
        os.rmdir(self.temp_dir)
    
    def test_create_default_config(self):
        """Test creating default configuration."""
        config_manager = ConfigManager(self.config_path)
        config = config_manager.load_config()
        
        assert 'voice_settings' in config
        assert 'system' in config
        assert 'twilio_settings' in config
        assert 'reminders' in config
        assert 'emergency_contacts' in config
        
        # Check default values
        assert config['voice_settings']['quality_threshold'] == 0.8
        assert config['system']['retry_attempts'] == 3
        assert config['system']['retry_interval'] == 300
    
    def test_load_existing_yaml_config(self):
        """Test loading existing YAML configuration."""
        test_config = {
            'voice_settings': {
                'model_path': 'custom/path/model.pth',
                'quality_threshold': 0.9
            },
            'system': {
                'log_level': 'DEBUG',
                'retry_attempts': 5
            }
        }
        
        with open(self.config_path, 'w') as f:
            yaml.dump(test_config, f)
        
        config_manager = ConfigManager(self.config_path)
        config = config_manager.load_config()
        
        assert config['voice_settings']['model_path'] == 'custom/path/model.pth'
        assert config['voice_settings']['quality_threshold'] == 0.9
        assert config['system']['log_level'] == 'DEBUG'
        assert config['system']['retry_attempts'] == 5
    
    def test_load_existing_json_config(self):
        """Test loading existing JSON configuration."""
        json_path = os.path.join(self.temp_dir, "test_config.json")
        test_config = {
            'voice_settings': {
                'supported_languages': ['en', 'hi']
            },
            'twilio_settings': {
                'account_sid': 'test_sid',
                'auth_token': 'test_token'
            }
        }
        
        with open(json_path, 'w') as f:
            json.dump(test_config, f)
        
        config_manager = ConfigManager(json_path)
        config = config_manager.load_config()
        
        assert config['voice_settings']['supported_languages'] == ['en', 'hi']
        assert config['twilio_settings']['account_sid'] == 'test_sid'
    
    def test_get_config_value(self):
        """Test getting configuration values."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        # Test nested key access
        quality_threshold = config_manager.get('voice_settings.quality_threshold')
        assert quality_threshold == 0.8
        
        # Test default value
        missing_value = config_manager.get('missing.key', 'default')
        assert missing_value == 'default'
    
    def test_set_config_value(self):
        """Test setting configuration values."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        # Set nested value
        config_manager.set('voice_settings.quality_threshold', 0.95)
        assert config_manager.get('voice_settings.quality_threshold') == 0.95
        
        # Set new nested structure
        config_manager.set('new_section.new_key', 'new_value')
        assert config_manager.get('new_section.new_key') == 'new_value'
    
    def test_validate_config_valid(self):
        """Test configuration validation with valid config."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        # Set valid Twilio settings
        config_manager.set('twilio_settings.account_sid', 'valid_sid')
        config_manager.set('twilio_settings.auth_token', 'valid_token')
        config_manager.set('twilio_settings.phone_number', '+1234567890')
        
        errors = config_manager.validate_config()
        assert len(errors) == 0
    
    def test_validate_config_invalid_twilio(self):
        """Test configuration validation with invalid Twilio settings."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        # Set incomplete Twilio settings
        config_manager.set('twilio_settings.account_sid', 'valid_sid')
        # Missing auth_token and phone_number
        
        errors = config_manager.validate_config()
        assert len(errors) >= 2
        assert any('auth_token' in error for error in errors)
        assert any('phone_number' in error for error in errors)
    
    def test_validate_config_invalid_voice_settings(self):
        """Test configuration validation with invalid voice settings."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        # Set invalid quality threshold
        config_manager.set('voice_settings.quality_threshold', 1.5)
        
        # Set invalid language
        config_manager.set('voice_settings.supported_languages', ['en', 'invalid_lang'])
        
        errors = config_manager.validate_config()
        assert len(errors) >= 2
        assert any('quality_threshold' in error for error in errors)
        assert any('invalid_lang' in error for error in errors)
    
    def test_validate_config_invalid_system_settings(self):
        """Test configuration validation with invalid system settings."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        # Set invalid retry attempts
        config_manager.set('system.retry_attempts', 15)
        
        # Set invalid retry interval
        config_manager.set('system.retry_interval', -100)
        
        errors = config_manager.validate_config()
        assert len(errors) >= 2
        assert any('retry_attempts' in error for error in errors)
        assert any('retry_interval' in error for error in errors)
    
    def test_add_reminder(self):
        """Test adding a reminder to configuration."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        reminder = Reminder(
            id="test_reminder",
            time="09:00",
            message="Test reminder",
            language="en",
            medication_name="Test med",
            dosage="1 tablet"
        )
        
        success = config_manager.add_reminder(reminder)
        assert success is True
        
        reminders = config_manager.get_reminders()
        assert len(reminders) == 1
        assert reminders[0].id == "test_reminder"
    
    def test_remove_reminder(self):
        """Test removing a reminder from configuration."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        # Add a reminder first
        reminder = Reminder(
            id="test_reminder",
            time="09:00",
            message="Test reminder",
            language="en",
            medication_name="Test med",
            dosage="1 tablet"
        )
        config_manager.add_reminder(reminder)
        
        # Remove the reminder
        success = config_manager.remove_reminder("test_reminder")
        assert success is True
        
        reminders = config_manager.get_reminders()
        assert len(reminders) == 0
    
    def test_get_reminders_empty(self):
        """Test getting reminders when none exist."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        reminders = config_manager.get_reminders()
        assert len(reminders) == 0
    
    def test_add_contact(self):
        """Test adding an emergency contact to configuration."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        contact = Contact(
            id="test_contact",
            name="John Doe",
            phone_number="+919876543210",
            relationship="son"
        )
        
        success = config_manager.add_contact(contact)
        assert success is True
        
        contacts = config_manager.get_contacts()
        assert len(contacts) == 1
        assert contacts[0].id == "test_contact"
        assert contacts[0].name == "John Doe"
    
    def test_remove_contact(self):
        """Test removing an emergency contact from configuration."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        # Add a contact first
        contact = Contact(
            id="test_contact",
            name="Jane Doe",
            phone_number="+919876543210",
            relationship="daughter"
        )
        config_manager.add_contact(contact)
        
        # Remove the contact
        success = config_manager.remove_contact("test_contact")
        assert success is True
        
        contacts = config_manager.get_contacts()
        assert len(contacts) == 0
    
    def test_get_contacts_empty(self):
        """Test getting contacts when none exist."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        contacts = config_manager.get_contacts()
        assert len(contacts) == 0
    
    def test_update_twilio_settings(self):
        """Test updating Twilio configuration settings."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        success = config_manager.update_twilio_settings(
            account_sid="new_sid",
            auth_token="new_token",
            phone_number="+1987654321"
        )
        assert success is True
        
        assert config_manager.get('twilio_settings.account_sid') == "new_sid"
        assert config_manager.get('twilio_settings.auth_token') == "new_token"
        assert config_manager.get('twilio_settings.phone_number') == "+1987654321"
    
    def test_is_twilio_configured_true(self):
        """Test checking if Twilio is configured when it is."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        config_manager.update_twilio_settings(
            account_sid="test_sid",
            auth_token="test_token",
            phone_number="+1234567890"
        )
        
        assert config_manager.is_twilio_configured() is True
    
    def test_is_twilio_configured_false(self):
        """Test checking if Twilio is configured when it's not."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        # Default config has empty Twilio settings
        assert config_manager.is_twilio_configured() is False
    
    def test_save_and_reload_config(self):
        """Test saving configuration and reloading it."""
        config_manager = ConfigManager(self.config_path)
        config_manager.load_config()
        
        # Modify configuration
        config_manager.set('voice_settings.quality_threshold', 0.95)
        config_manager.save()
        
        # Create new config manager and load
        new_config_manager = ConfigManager(self.config_path)
        new_config = new_config_manager.load_config()
        
        assert new_config['voice_settings']['quality_threshold'] == 0.95
    
    def test_env_variable_override(self):
        """Test environment variable overrides."""
        # Set environment variables
        os.environ['TWILIO_ACCOUNT_SID'] = 'env_sid'
        os.environ['TWILIO_AUTH_TOKEN'] = 'env_token'
        os.environ['LOG_LEVEL'] = 'DEBUG'
        
        try:
            config_manager = ConfigManager(self.config_path)
            config = config_manager.load_config()
            
            assert config['twilio_settings']['account_sid'] == 'env_sid'
            assert config['twilio_settings']['auth_token'] == 'env_token'
            assert config['system']['log_level'] == 'DEBUG'
        finally:
            # Clean up environment variables
            del os.environ['TWILIO_ACCOUNT_SID']
            del os.environ['TWILIO_AUTH_TOKEN']
            del os.environ['LOG_LEVEL']