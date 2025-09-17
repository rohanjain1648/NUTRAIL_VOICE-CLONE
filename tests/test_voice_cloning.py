"""
Unit tests for voice cloning functionality.
"""

import pytest
import tempfile
import os
import json
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
from datetime import datetime

from voice_reminder_system.audio.voice_cloning import (
    VoiceCloner,
    VoiceCloneManager,
    VoiceCloneConfig,
    VoiceSample
)
from voice_reminder_system.models.data_models import VoiceModel
from voice_reminder_system.audio.processor import AudioQualityMetrics


class TestVoiceCloneConfig:
    """Test VoiceCloneConfig dataclass."""
    
    def test_default_config(self):
        """Test default configuration."""
        config = VoiceCloneConfig()
        assert config.model_name == "tts_models/multilingual/multi-dataset/xtts_v2"
        assert config.language == "en"
        assert config.min_samples == 3
        assert config.max_samples == 20
        assert config.sample_duration_min == 3.0
        assert config.sample_duration_max == 15.0
        assert config.quality_threshold == 0.6
    
    def test_custom_config(self):
        """Test custom configuration."""
        config = VoiceCloneConfig(
            model_name="custom_model",
            language="hi",
            min_samples=5,
            max_samples=15,
            sample_duration_min=2.0,
            sample_duration_max=10.0,
            quality_threshold=0.8
        )
        assert config.model_name == "custom_model"
        assert config.language == "hi"
        assert config.min_samples == 5
        assert config.max_samples == 15
        assert config.sample_duration_min == 2.0
        assert config.sample_duration_max == 10.0
        assert config.quality_threshold == 0.8
    
    def test_validation_errors(self):
        """Test configuration validation."""
        # Invalid min_samples
        with pytest.raises(ValueError, match="min_samples must be at least 1"):
            VoiceCloneConfig(min_samples=0)
        
        # Invalid max_samples
        with pytest.raises(ValueError, match="max_samples must be >= min_samples"):
            VoiceCloneConfig(min_samples=10, max_samples=5)
        
        # Invalid duration
        with pytest.raises(ValueError, match="sample_duration_min must be positive"):
            VoiceCloneConfig(sample_duration_min=0)
        
        with pytest.raises(ValueError, match="sample_duration_max must be > sample_duration_min"):
            VoiceCloneConfig(sample_duration_min=10, sample_duration_max=5)
        
        # Invalid quality threshold
        with pytest.raises(ValueError, match="quality_threshold must be between 0.0 and 1.0"):
            VoiceCloneConfig(quality_threshold=1.5)


class TestVoiceSample:
    """Test VoiceSample dataclass."""
    
    @pytest.fixture
    def sample_quality_metrics(self):
        """Create sample quality metrics."""
        return AudioQualityMetrics(
            duration=5.0,
            sample_rate=22050,
            channels=1,
            rms_energy=0.1,
            snr_estimate=20.0,
            silence_ratio=0.1,
            quality_score=0.8,
            is_acceptable=True
        )
    
    def test_voice_sample_creation(self, sample_quality_metrics):
        """Test voice sample creation."""
        sample = VoiceSample(
            file_path="/path/to/sample.wav",
            text="Hello world",
            language="en",
            duration=5.0,
            quality_metrics=sample_quality_metrics
        )
        
        assert sample.file_path == "/path/to/sample.wav"
        assert sample.text == "Hello world"
        assert sample.language == "en"
        assert sample.duration == 5.0
        assert sample.quality_metrics == sample_quality_metrics
        assert isinstance(sample.created_at, datetime)
    
    def test_to_dict(self, sample_quality_metrics):
        """Test converting sample to dictionary."""
        sample = VoiceSample(
            file_path="/path/to/sample.wav",
            text="Hello world",
            language="en",
            duration=5.0,
            quality_metrics=sample_quality_metrics
        )
        
        data = sample.to_dict()
        
        assert data['file_path'] == "/path/to/sample.wav"
        assert data['text'] == "Hello world"
        assert data['language'] == "en"
        assert data['duration'] == 5.0
        assert data['quality_score'] == 0.8
        assert data['is_acceptable'] is True
        assert 'created_at' in data
    
    def test_from_dict(self):
        """Test creating sample from dictionary."""
        data = {
            'file_path': "/path/to/sample.wav",
            'text': "Hello world",
            'language': "en",
            'duration': 5.0,
            'quality_score': 0.8,
            'is_acceptable': True,
            'created_at': datetime.now().isoformat()
        }
        
        sample = VoiceSample.from_dict(data)
        
        assert sample.file_path == "/path/to/sample.wav"
        assert sample.text == "Hello world"
        assert sample.language == "en"
        assert sample.duration == 5.0
        assert sample.quality_metrics.quality_score == 0.8
        assert sample.quality_metrics.is_acceptable is True


class TestVoiceCloner:
    """Test VoiceCloner class."""
    
    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory for testing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir
    
    @pytest.fixture
    def mock_config(self, temp_dir):
        """Create mock configuration."""
        return VoiceCloneConfig(
            output_path=temp_dir,
            min_samples=2,
            max_samples=5
        )
    
    @pytest.fixture
    def mock_audio_processor(self):
        """Mock audio processor."""
        processor = Mock()
        processor.load_audio.return_value = ([0.1, 0.2, 0.3], 22050)
        processor.save_audio.return_value = True
        return processor
    
    @pytest.fixture
    def mock_quality_validator(self):
        """Mock quality validator."""
        validator = Mock()
        validator.validate_audio.return_value = AudioQualityMetrics(
            duration=5.0,
            sample_rate=22050,
            channels=1,
            rms_energy=0.1,
            snr_estimate=20.0,
            silence_ratio=0.1,
            quality_score=0.8,
            is_acceptable=True
        )
        return validator
    
    @pytest.fixture
    def voice_cloner(self, mock_config, mock_audio_processor, mock_quality_validator):
        """Create voice cloner with mocked dependencies."""
        with patch('voice_reminder_system.audio.voice_cloning.COQUI_TTS_AVAILABLE', True), \
             patch('voice_reminder_system.audio.voice_cloning.TTS') as mock_tts:
            
            cloner = VoiceCloner.__new__(VoiceCloner)
            cloner.logger = Mock()
            cloner.config = mock_config
            cloner.audio_processor = mock_audio_processor
            cloner.quality_validator = mock_quality_validator
            cloner.tts_model = mock_tts.return_value
            cloner.model_manager = Mock()
            cloner.voice_samples = []
            cloner.samples_file = Path(mock_config.output_path) / "voice_samples.json"
            
            return cloner
    
    def test_initialization_without_coqui(self, mock_config):
        """Test initialization when Coqui TTS is not available."""
        with patch('voice_reminder_system.audio.voice_cloning.COQUI_TTS_AVAILABLE', False):
            cloner = VoiceCloner(mock_config)
            assert not cloner.is_available()
            assert cloner.tts_model is None
    
    def test_initialization_with_coqui(self, mock_config):
        """Test initialization when Coqui TTS is available."""
        with patch('voice_reminder_system.audio.voice_cloning.COQUI_TTS_AVAILABLE', True), \
             patch('voice_reminder_system.audio.voice_cloning.TTS') as mock_tts, \
             patch('voice_reminder_system.audio.voice_cloning.ModelManager'):
            
            cloner = VoiceCloner(mock_config)
            assert cloner.is_available()
            assert cloner.tts_model is not None
            mock_tts.assert_called_once()
    
    def test_add_voice_sample_success(self, voice_cloner, temp_dir):
        """Test successful voice sample addition."""
        # Create a dummy audio file
        audio_file = os.path.join(temp_dir, "test.wav")
        Path(audio_file).touch()
        
        with patch('os.path.exists', return_value=True):
            result = voice_cloner.add_voice_sample(audio_file, "Hello world", "en")
        
        assert result is True
        assert len(voice_cloner.voice_samples) == 1
        assert voice_cloner.voice_samples[0].text == "Hello world"
        assert voice_cloner.voice_samples[0].language == "en"
    
    def test_add_voice_sample_file_not_found(self, voice_cloner):
        """Test adding voice sample with non-existent file."""
        result = voice_cloner.add_voice_sample("/nonexistent/file.wav", "Hello", "en")
        assert result is False
        assert len(voice_cloner.voice_samples) == 0
    
    def test_add_voice_sample_poor_quality(self, voice_cloner, temp_dir):
        """Test adding voice sample with poor quality."""
        audio_file = os.path.join(temp_dir, "test.wav")
        Path(audio_file).touch()
        
        # Mock poor quality
        poor_quality = AudioQualityMetrics(
            duration=5.0, sample_rate=22050, channels=1,
            rms_energy=0.01, snr_estimate=5.0, silence_ratio=0.8,
            quality_score=0.3, is_acceptable=False
        )
        voice_cloner.quality_validator.validate_audio.return_value = poor_quality
        
        with patch('os.path.exists', return_value=True):
            result = voice_cloner.add_voice_sample(audio_file, "Hello", "en")
        
        assert result is False
        assert len(voice_cloner.voice_samples) == 0
    
    def test_add_voice_sample_max_samples_reached(self, voice_cloner, temp_dir):
        """Test adding voice sample when max samples reached."""
        # Fill up to max samples
        for i in range(voice_cloner.config.max_samples):
            sample = VoiceSample(
                file_path=f"/path/sample_{i}.wav",
                text=f"Sample {i}",
                language="en",
                duration=5.0,
                quality_metrics=AudioQualityMetrics(
                    duration=5.0, sample_rate=22050, channels=1,
                    rms_energy=0.1, snr_estimate=20.0, silence_ratio=0.1,
                    quality_score=0.8, is_acceptable=True
                )
            )
            voice_cloner.voice_samples.append(sample)
        
        audio_file = os.path.join(temp_dir, "test.wav")
        Path(audio_file).touch()
        
        with patch('os.path.exists', return_value=True):
            result = voice_cloner.add_voice_sample(audio_file, "Hello", "en")
        
        assert result is False
        assert len(voice_cloner.voice_samples) == voice_cloner.config.max_samples
    
    def test_remove_voice_sample(self, voice_cloner):
        """Test removing voice sample."""
        # Add a sample
        sample = VoiceSample(
            file_path="/path/sample.wav",
            text="Sample",
            language="en",
            duration=5.0,
            quality_metrics=AudioQualityMetrics(
                duration=5.0, sample_rate=22050, channels=1,
                rms_energy=0.1, snr_estimate=20.0, silence_ratio=0.1,
                quality_score=0.8, is_acceptable=True
            )
        )
        voice_cloner.voice_samples.append(sample)
        
        with patch('os.path.exists', return_value=True), \
             patch('os.remove') as mock_remove, \
             patch.object(voice_cloner, '_save_voice_samples'):
            
            result = voice_cloner.remove_voice_sample(0)
        
        assert result is True
        assert len(voice_cloner.voice_samples) == 0
        mock_remove.assert_called_once_with("/path/sample.wav")
    
    def test_remove_voice_sample_invalid_index(self, voice_cloner):
        """Test removing voice sample with invalid index."""
        result = voice_cloner.remove_voice_sample(0)
        assert result is False
        
        result = voice_cloner.remove_voice_sample(-1)
        assert result is False
    
    def test_get_sample_statistics_empty(self, voice_cloner):
        """Test getting statistics with no samples."""
        stats = voice_cloner.get_sample_statistics()
        
        assert stats['total_samples'] == 0
        assert stats['languages'] == []
        assert stats['total_duration'] == 0.0
        assert stats['average_quality'] == 0.0
        assert stats['ready_for_training'] is False
    
    def test_get_sample_statistics_with_samples(self, voice_cloner):
        """Test getting statistics with samples."""
        # Add samples
        for i in range(3):
            sample = VoiceSample(
                file_path=f"/path/sample_{i}.wav",
                text=f"Sample {i}",
                language="en" if i < 2 else "hi",
                duration=5.0,
                quality_metrics=AudioQualityMetrics(
                    duration=5.0, sample_rate=22050, channels=1,
                    rms_energy=0.1, snr_estimate=20.0, silence_ratio=0.1,
                    quality_score=0.8, is_acceptable=True
                )
            )
            voice_cloner.voice_samples.append(sample)
        
        stats = voice_cloner.get_sample_statistics()
        
        assert stats['total_samples'] == 3
        assert set(stats['languages']) == {'en', 'hi'}
        assert stats['total_duration'] == 15.0
        assert stats['average_quality'] == 0.8
        assert stats['ready_for_training'] is True
    
    def test_create_voice_model_insufficient_samples(self, voice_cloner):
        """Test creating voice model with insufficient samples."""
        result = voice_cloner.create_voice_model("test_model", "en")
        assert result is None
    
    def test_create_voice_model_success(self, voice_cloner, temp_dir):
        """Test successful voice model creation."""
        # Add sufficient samples
        for i in range(voice_cloner.config.min_samples):
            sample = VoiceSample(
                file_path=os.path.join(temp_dir, f"sample_{i}.wav"),
                text=f"Sample {i}",
                language="en",
                duration=5.0,
                quality_metrics=AudioQualityMetrics(
                    duration=5.0, sample_rate=22050, channels=1,
                    rms_energy=0.1, snr_estimate=20.0, silence_ratio=0.1,
                    quality_score=0.8, is_acceptable=True
                )
            )
            voice_cloner.voice_samples.append(sample)
            # Create actual file
            Path(sample.file_path).touch()
        
        with patch('shutil.copy2'), \
             patch.object(voice_cloner, '_calculate_model_size', return_value=10.0):
            
            result = voice_cloner.create_voice_model("test_model", "en")
        
        assert result is not None
        assert isinstance(result, VoiceModel)
        assert result.language_support == ["en"]
        assert result.quality_score == 0.8
        assert result.sample_count == voice_cloner.config.min_samples
    
    def test_synthesize_with_voice_model_not_available(self, voice_cloner):
        """Test synthesis when voice cloning not available."""
        voice_cloner.tts_model = None
        
        voice_model = VoiceModel(model_path="/path", language_support=["en"])
        result = voice_cloner.synthesize_with_voice_model("Hello", voice_model)
        
        assert result is None
    
    def test_synthesize_with_voice_model_success(self, voice_cloner, temp_dir):
        """Test voice model synthesis with proper metadata."""
        # Ensure TTS model is available for this test
        if not voice_cloner.tts_model:
            voice_cloner.tts_model = Mock()
        
        # Create model directory and metadata
        model_dir = Path(temp_dir) / "test_model"
        model_dir.mkdir()
        
        metadata = {
            'model_name': 'test_model',
            'model_type': 'coqui_xtts',
            'speaker_wav_path': str(model_dir / 'speaker_reference.wav'),
            'language_support': ['en'],
            'tts_model_name': 'xtts_v2'
        }
        
        # Write actual metadata file
        with open(model_dir / 'model_metadata.json', 'w') as f:
            json.dump(metadata, f)
        
        # Create speaker reference file
        speaker_ref = model_dir / 'speaker_reference.wav'
        speaker_ref.touch()
        
        voice_model = VoiceModel(model_path=str(model_dir), language_support=["en"])
        
        # Mock TTS synthesis to create output file
        output_file = str(model_dir / 'output.wav')
        
        def mock_tts_to_file(*args, **kwargs):
            # Create the output file when TTS is called
            Path(kwargs['file_path']).touch()
        
        voice_cloner.tts_model.tts_to_file = Mock(side_effect=mock_tts_to_file)
        
        result = voice_cloner.synthesize_with_voice_model(
            "Hello world", voice_model, "en", output_file
        )
        
        # Should succeed and return the output file path
        assert result == output_file
        voice_cloner.tts_model.tts_to_file.assert_called_once()


class TestVoiceCloneManager:
    """Test VoiceCloneManager class."""
    
    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory for testing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir
    
    @pytest.fixture
    def mock_voice_cloner(self):
        """Mock voice cloner."""
        cloner = Mock()
        cloner.is_available.return_value = True
        cloner.get_sample_statistics.return_value = {
            'total_samples': 3,
            'ready_for_training': True,
            'min_samples_required': 2,
            'max_samples_allowed': 10
        }
        return cloner
    
    def test_initialization(self, temp_dir):
        """Test manager initialization."""
        with patch('voice_reminder_system.audio.voice_cloning.VoiceCloner') as mock_cloner_class:
            mock_cloner = Mock()
            mock_cloner.is_available.return_value = True
            mock_cloner_class.return_value = mock_cloner
            
            manager = VoiceCloneManager(temp_dir)
            
            assert manager.output_dir == Path(temp_dir)
            assert manager.voice_cloner == mock_cloner
            mock_cloner_class.assert_called_once()
    
    def test_get_status(self, temp_dir, mock_voice_cloner):
        """Test getting system status."""
        with patch('voice_reminder_system.audio.voice_cloning.VoiceCloner', return_value=mock_voice_cloner):
            manager = VoiceCloneManager(temp_dir)
            manager.voice_models = {'model1': Mock(), 'model2': Mock()}
            
            status = manager.get_status()
            
            assert status['available'] is True
            assert status['voice_models'] == 2
            assert status['voice_samples'] == 3
            assert status['ready_for_training'] is True
            assert status['supported_languages'] == ['en', 'hi', 'mwr']
            assert 'sample_requirements' in status
    
    def test_add_voice_sample(self, temp_dir, mock_voice_cloner):
        """Test adding voice sample through manager."""
        mock_voice_cloner.add_voice_sample.return_value = True
        
        with patch('voice_reminder_system.audio.voice_cloning.VoiceCloner', return_value=mock_voice_cloner):
            manager = VoiceCloneManager(temp_dir)
            
            result = manager.add_voice_sample("/path/audio.wav", "Hello", "en")
            
            assert result is True
            mock_voice_cloner.add_voice_sample.assert_called_once_with("/path/audio.wav", "Hello", "en")
    
    def test_create_voice_model(self, temp_dir, mock_voice_cloner):
        """Test creating voice model through manager."""
        mock_model = VoiceModel(model_path="/path", language_support=["en"])
        mock_voice_cloner.create_voice_model.return_value = mock_model
        
        with patch('voice_reminder_system.audio.voice_cloning.VoiceCloner', return_value=mock_voice_cloner):
            manager = VoiceCloneManager(temp_dir)
            
            result = manager.create_voice_model("test_model", "en")
            
            assert result == mock_model
            assert "test_model" in manager.voice_models
            mock_voice_cloner.create_voice_model.assert_called_once_with("test_model", "en")
    
    def test_synthesize_speech_model_not_found(self, temp_dir, mock_voice_cloner):
        """Test synthesis with non-existent model."""
        with patch('voice_reminder_system.audio.voice_cloning.VoiceCloner', return_value=mock_voice_cloner):
            manager = VoiceCloneManager(temp_dir)
            
            result = manager.synthesize_speech("Hello", "nonexistent_model")
            
            assert result is None
    
    def test_synthesize_speech_success(self, temp_dir, mock_voice_cloner):
        """Test successful speech synthesis."""
        mock_model = VoiceModel(model_path="/path", language_support=["en"])
        mock_voice_cloner.synthesize_with_voice_model.return_value = "/output/audio.wav"
        
        with patch('voice_reminder_system.audio.voice_cloning.VoiceCloner', return_value=mock_voice_cloner):
            manager = VoiceCloneManager(temp_dir)
            manager.voice_models["test_model"] = mock_model
            
            result = manager.synthesize_speech("Hello world", "test_model", "en")
            
            assert result == "/output/audio.wav"
            mock_voice_cloner.synthesize_with_voice_model.assert_called_once_with(
                "Hello world", mock_model, "en", None
            )


class TestIntegration:
    """Integration tests for voice cloning."""
    
    @pytest.mark.integration
    def test_voice_cloning_workflow_without_coqui(self):
        """Test voice cloning workflow when Coqui TTS is not available."""
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch('voice_reminder_system.audio.voice_cloning.COQUI_TTS_AVAILABLE', False):
                manager = VoiceCloneManager(temp_dir)
                
                # Should not be available
                assert not manager.is_available()
                
                status = manager.get_status()
                assert status['available'] is False
    
    def test_voice_sample_persistence(self):
        """Test voice sample saving and loading."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config = VoiceCloneConfig(output_path=temp_dir, min_samples=1)
            
            with patch('voice_reminder_system.audio.voice_cloning.COQUI_TTS_AVAILABLE', True), \
                 patch('voice_reminder_system.audio.voice_cloning.TTS'), \
                 patch('voice_reminder_system.audio.voice_cloning.ModelManager'):
                
                # Create cloner and add sample
                cloner1 = VoiceCloner(config)
                
                # Mock adding a sample
                sample = VoiceSample(
                    file_path="/path/sample.wav",
                    text="Hello",
                    language="en",
                    duration=5.0,
                    quality_metrics=AudioQualityMetrics(
                        duration=5.0, sample_rate=22050, channels=1,
                        rms_energy=0.1, snr_estimate=20.0, silence_ratio=0.1,
                        quality_score=0.8, is_acceptable=True
                    )
                )
                cloner1.voice_samples.append(sample)
                cloner1._save_voice_samples()
                
                # Create new cloner and verify sample is loaded
                cloner2 = VoiceCloner(config)
                
                # Should load the sample (though file won't exist in test)
                # The sample will be filtered out due to missing file
                assert len(cloner2.voice_samples) == 0  # File doesn't exist


if __name__ == "__main__":
    pytest.main([__file__])