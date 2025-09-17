"""
Unit tests for audio processing functionality.
"""

import os
import tempfile
import shutil
import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
import wave

from voice_reminder_system.audio import (
    AudioProcessor,
    AudioRecorder,
    AudioQualityValidator,
    AudioQualityMetrics
)


class TestAudioProcessor:
    """Test cases for AudioProcessor class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.processor = AudioProcessor()
        self.temp_dir = tempfile.mkdtemp()
        
    def teardown_method(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        
    def create_test_audio(self, duration=1.0, sample_rate=22050, frequency=440):
        """Create test audio data."""
        t = np.linspace(0, duration, int(sample_rate * duration))
        audio_data = 0.5 * np.sin(2 * np.pi * frequency * t)
        return audio_data.astype(np.float32)
        
    def create_test_wav_file(self, file_path, duration=1.0, sample_rate=22050):
        """Create a test WAV file."""
        audio_data = self.create_test_audio(duration, sample_rate)
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # Convert to int16 for WAV format
        audio_int16 = (audio_data * 32767).astype(np.int16)
        
        with wave.open(file_path, 'wb') as wf:
            wf.setnchannels(1)  # Mono
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(sample_rate)
            wf.writeframes(audio_int16.tobytes())
            
    def test_load_audio_success(self):
        """Test successful audio loading."""
        test_file = os.path.join(self.temp_dir, 'test.wav')
        self.create_test_wav_file(test_file, duration=2.0)
        
        audio_data, sr = self.processor.load_audio(test_file)
        
        assert isinstance(audio_data, np.ndarray)
        assert sr == self.processor.sample_rate
        assert len(audio_data) > 0
        
    def test_load_audio_file_not_found(self):
        """Test loading non-existent file."""
        with pytest.raises(FileNotFoundError):
            self.processor.load_audio('nonexistent.wav')
            
    def test_load_audio_unsupported_format(self):
        """Test loading unsupported format."""
        test_file = os.path.join(self.temp_dir, 'test.txt')
        with open(test_file, 'w') as f:
            f.write('not audio')
            
        with pytest.raises(ValueError):
            self.processor.load_audio(test_file)
            
    def test_save_audio_success(self):
        """Test successful audio saving."""
        audio_data = self.create_test_audio(duration=1.0)
        output_file = os.path.join(self.temp_dir, 'output.wav')
        
        result = self.processor.save_audio(audio_data, output_file, 22050)
        
        assert result is True
        assert os.path.exists(output_file)
        
        # Verify saved audio can be loaded back
        loaded_audio, sr = self.processor.load_audio(output_file)
        assert len(loaded_audio) > 0
        assert sr == 22050
        
    def test_save_audio_with_clipping_prevention(self):
        """Test audio saving with clipping prevention."""
        # Create audio data that would clip
        audio_data = np.array([2.0, -2.0, 1.5, -1.5])  # Values > 1.0
        output_file = os.path.join(self.temp_dir, 'clipped.wav')
        
        result = self.processor.save_audio(audio_data, output_file, 22050)
        
        assert result is True
        loaded_audio, _ = self.processor.load_audio(output_file)
        assert np.max(np.abs(loaded_audio)) <= 1.0
        
    def test_convert_format_success(self):
        """Test successful format conversion."""
        input_file = os.path.join(self.temp_dir, 'input.wav')
        output_file = os.path.join(self.temp_dir, 'output.flac')
        
        self.create_test_wav_file(input_file)
        
        result = self.processor.convert_format(input_file, output_file, 'flac')
        
        assert result is True
        assert os.path.exists(output_file)
        
    def test_convert_format_with_resampling(self):
        """Test format conversion with resampling."""
        input_file = os.path.join(self.temp_dir, 'input.wav')
        output_file = os.path.join(self.temp_dir, 'output.wav')
        
        self.create_test_wav_file(input_file, sample_rate=44100)
        
        result = self.processor.convert_format(
            input_file, output_file, 'wav', target_sr=16000
        )
        
        assert result is True
        loaded_audio, sr = self.processor.load_audio(output_file)
        assert sr == 16000


class TestAudioRecorder:
    """Test cases for AudioRecorder class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        
    def teardown_method(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        
    @patch('voice_reminder_system.audio.processor.pyaudio.PyAudio')
    def test_get_input_devices(self, mock_pyaudio):
        """Test getting input devices."""
        mock_audio = Mock()
        mock_pyaudio.return_value = mock_audio
        mock_audio.get_device_count.return_value = 2
        mock_audio.get_device_info_by_index.side_effect = [
            {'name': 'Device 1', 'maxInputChannels': 2, 'defaultSampleRate': 44100},
            {'name': 'Device 2', 'maxInputChannels': 0, 'defaultSampleRate': 44100}  # No input
        ]
        
        recorder = AudioRecorder()
        devices = recorder.get_input_devices()
        
        assert len(devices) == 1  # Only one device has input channels
        assert devices[0]['name'] == 'Device 1'
        assert devices[0]['channels'] == 2
        
    @patch('voice_reminder_system.audio.processor.pyaudio.PyAudio')
    def test_record_audio_success(self, mock_pyaudio):
        """Test successful audio recording."""
        mock_audio = Mock()
        mock_pyaudio.return_value = mock_audio
        
        mock_stream = Mock()
        mock_audio.open.return_value = mock_stream
        
        # Mock audio data (simulate 1 second of audio)
        chunk_size = 1024
        sample_rate = 22050
        duration = 1.0
        num_chunks = int(sample_rate / chunk_size * duration)
        
        # Create mock audio data
        mock_chunk = np.random.randint(-32768, 32767, chunk_size, dtype=np.int16).tobytes()
        mock_stream.read.return_value = mock_chunk
        
        recorder = AudioRecorder(sample_rate=sample_rate, chunk_size=chunk_size)
        audio_data = recorder.record_audio(duration)
        
        assert isinstance(audio_data, np.ndarray)
        assert len(audio_data) > 0
        assert np.max(np.abs(audio_data)) <= 1.0  # Normalized
        
        mock_stream.stop_stream.assert_called_once()
        mock_stream.close.assert_called_once()
        
    @patch('voice_reminder_system.audio.processor.pyaudio.PyAudio')
    def test_record_to_file_success(self, mock_pyaudio):
        """Test recording directly to file."""
        mock_audio = Mock()
        mock_pyaudio.return_value = mock_audio
        
        mock_stream = Mock()
        mock_audio.open.return_value = mock_stream
        mock_audio.get_sample_size.return_value = 2  # 16-bit
        
        # Mock audio data
        chunk_size = 1024
        mock_chunk = np.random.randint(-32768, 32767, chunk_size, dtype=np.int16).tobytes()
        mock_stream.read.return_value = mock_chunk
        
        recorder = AudioRecorder(chunk_size=chunk_size)
        output_file = os.path.join(self.temp_dir, 'recorded.wav')
        
        result = recorder.record_to_file(output_file, duration=0.1)  # Short duration
        
        assert result is True
        assert os.path.exists(output_file)


class TestAudioQualityValidator:
    """Test cases for AudioQualityValidator class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = AudioQualityValidator()
        
    def create_test_audio(self, duration=5.0, sample_rate=22050, noise_level=0.0):
        """Create test audio with optional noise."""
        t = np.linspace(0, duration, int(sample_rate * duration))
        # Create a more complex signal (multiple frequencies)
        signal = (0.5 * np.sin(2 * np.pi * 440 * t) +  # A4 note
                 0.3 * np.sin(2 * np.pi * 880 * t) +   # A5 note
                 0.2 * np.sin(2 * np.pi * 220 * t))    # A3 note
        
        if noise_level > 0:
            noise = np.random.normal(0, noise_level, len(signal))
            signal += noise
            
        return signal.astype(np.float32)
        
    def test_validate_good_quality_audio(self):
        """Test validation of good quality audio."""
        audio_data = self.create_test_audio(duration=5.0, sample_rate=22050)
        
        metrics = self.validator.validate_audio(audio_data, 22050)
        
        assert isinstance(metrics, AudioQualityMetrics)
        assert metrics.duration == pytest.approx(5.0, rel=0.1)
        assert metrics.sample_rate == 22050
        assert metrics.channels == 1
        assert metrics.rms_energy > 0
        assert metrics.quality_score > 0.5
        assert metrics.is_acceptable is True
        
    def test_validate_short_audio(self):
        """Test validation of too short audio."""
        audio_data = self.create_test_audio(duration=0.5, sample_rate=22050)  # Too short
        
        metrics = self.validator.validate_audio(audio_data, 22050)
        
        assert metrics.duration < self.validator.min_duration
        assert metrics.is_acceptable is False
        
    def test_validate_long_audio(self):
        """Test validation of too long audio."""
        audio_data = self.create_test_audio(duration=35.0, sample_rate=22050)  # Too long
        
        metrics = self.validator.validate_audio(audio_data, 22050)
        
        assert metrics.duration > self.validator.max_duration
        assert metrics.is_acceptable is False
        
    def test_validate_low_sample_rate(self):
        """Test validation of low sample rate audio."""
        audio_data = self.create_test_audio(duration=5.0, sample_rate=8000)  # Too low
        
        metrics = self.validator.validate_audio(audio_data, 8000)
        
        assert metrics.sample_rate < self.validator.min_sample_rate
        assert metrics.is_acceptable is False
        
    def test_validate_noisy_audio(self):
        """Test validation of noisy audio."""
        audio_data = self.create_test_audio(duration=5.0, noise_level=0.5)  # High noise
        
        metrics = self.validator.validate_audio(audio_data, 22050)
        
        assert metrics.snr_estimate < self.validator.min_snr
        assert metrics.is_acceptable is False
        
    def test_validate_silent_audio(self):
        """Test validation of mostly silent audio."""
        # Create mostly silent audio
        audio_data = np.zeros(22050 * 5)  # 5 seconds of silence
        audio_data[1000:2000] = 0.1 * np.sin(2 * np.pi * 440 * np.linspace(0, 1, 1000))
        
        metrics = self.validator.validate_audio(audio_data, 22050)
        
        assert metrics.silence_ratio > 0.5
        assert metrics.rms_energy < 0.01
        assert metrics.is_acceptable is False
        
    def test_validate_empty_audio(self):
        """Test validation of empty audio."""
        audio_data = np.array([])
        
        metrics = self.validator.validate_audio(audio_data, 22050)
        
        assert metrics.duration == 0
        assert metrics.is_acceptable is False
        
    def test_quality_score_calculation(self):
        """Test quality score calculation components."""
        # Test with ideal parameters
        audio_data = self.create_test_audio(duration=5.0, sample_rate=22050)
        
        metrics = self.validator.validate_audio(audio_data, 22050)
        
        # Quality score should be high for good audio
        assert 0.0 <= metrics.quality_score <= 1.0
        assert metrics.quality_score > 0.7  # Should be high quality
        
    def test_snr_estimation(self):
        """Test SNR estimation functionality."""
        # Create clean audio
        clean_audio = self.create_test_audio(duration=3.0, noise_level=0.0)
        clean_metrics = self.validator.validate_audio(clean_audio, 22050)
        
        # Create noisy audio
        noisy_audio = self.create_test_audio(duration=3.0, noise_level=0.3)
        noisy_metrics = self.validator.validate_audio(noisy_audio, 22050)
        
        # Clean audio should have higher SNR
        assert clean_metrics.snr_estimate > noisy_metrics.snr_estimate