"""
Unit tests for audio utility functions.
"""

import os
import tempfile
import shutil
import pytest
import numpy as np
import wave

from voice_reminder_system.audio.utils import (
    get_audio_files,
    create_audio_directory,
    validate_audio_file,
    normalize_audio,
    trim_silence,
    split_audio_by_silence,
    calculate_audio_features
)


class TestAudioUtils:
    """Test cases for audio utility functions."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        
    def teardown_method(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        
    def create_test_wav_file(self, file_path, duration=1.0, sample_rate=22050):
        """Create a test WAV file."""
        t = np.linspace(0, duration, int(sample_rate * duration))
        audio_data = 0.5 * np.sin(2 * np.pi * 440 * t)
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # Convert to int16 for WAV format
        audio_int16 = (audio_data * 32767).astype(np.int16)
        
        with wave.open(file_path, 'wb') as wf:
            wf.setnchannels(1)  # Mono
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(sample_rate)
            wf.writeframes(audio_int16.tobytes())
            
    def test_get_audio_files_recursive(self):
        """Test getting audio files recursively."""
        # Create test structure
        subdir = os.path.join(self.temp_dir, 'subdir')
        os.makedirs(subdir)
        
        # Create audio files
        wav_file = os.path.join(self.temp_dir, 'test.wav')
        mp3_file = os.path.join(subdir, 'test.mp3')
        txt_file = os.path.join(self.temp_dir, 'test.txt')
        
        self.create_test_wav_file(wav_file)
        # Create empty files for other formats
        open(mp3_file, 'w').close()
        open(txt_file, 'w').close()
        
        audio_files = get_audio_files(self.temp_dir, recursive=True)
        
        assert len(audio_files) == 2
        assert wav_file in audio_files
        assert mp3_file in audio_files
        assert txt_file not in audio_files
        
    def test_get_audio_files_non_recursive(self):
        """Test getting audio files non-recursively."""
        # Create test structure
        subdir = os.path.join(self.temp_dir, 'subdir')
        os.makedirs(subdir)
        
        wav_file = os.path.join(self.temp_dir, 'test.wav')
        wav_subdir = os.path.join(subdir, 'test2.wav')
        
        self.create_test_wav_file(wav_file)
        self.create_test_wav_file(wav_subdir)
        
        audio_files = get_audio_files(self.temp_dir, recursive=False)
        
        assert len(audio_files) == 1
        assert wav_file in audio_files
        assert wav_subdir not in audio_files
        
    def test_get_audio_files_nonexistent_directory(self):
        """Test getting audio files from non-existent directory."""
        audio_files = get_audio_files('/nonexistent/path')
        assert audio_files == []
        
    def test_create_audio_directory_basic(self):
        """Test creating basic audio directory structure."""
        audio_dir = create_audio_directory(self.temp_dir)
        
        expected_subdirs = ['samples', 'models', 'generated', 'temp']
        for subdir in expected_subdirs:
            assert os.path.exists(os.path.join(audio_dir, subdir))
            
    def test_create_audio_directory_with_user_id(self):
        """Test creating audio directory with user ID."""
        user_id = 'user123'
        audio_dir = create_audio_directory(self.temp_dir, user_id)
        
        assert 'user123' in audio_dir
        assert os.path.exists(os.path.join(audio_dir, 'samples'))
        
    def test_validate_audio_file_valid(self):
        """Test validating valid audio file."""
        wav_file = os.path.join(self.temp_dir, 'test.wav')
        self.create_test_wav_file(wav_file)
        
        assert validate_audio_file(wav_file) is True
        
    def test_validate_audio_file_invalid_extension(self):
        """Test validating file with invalid extension."""
        txt_file = os.path.join(self.temp_dir, 'test.txt')
        with open(txt_file, 'w') as f:
            f.write('not audio')
            
        assert validate_audio_file(txt_file) is False
        
    def test_validate_audio_file_nonexistent(self):
        """Test validating non-existent file."""
        assert validate_audio_file('/nonexistent/file.wav') is False
        
    def test_validate_audio_file_too_small(self):
        """Test validating file that's too small."""
        small_file = os.path.join(self.temp_dir, 'small.wav')
        with open(small_file, 'w') as f:
            f.write('x')  # Less than 1KB
            
        assert validate_audio_file(small_file) is False
        
    def test_normalize_audio_basic(self):
        """Test basic audio normalization."""
        audio_data = np.array([2.0, -2.0, 1.0, -1.0])
        normalized = normalize_audio(audio_data, target_level=0.5)
        
        assert np.max(np.abs(normalized)) == pytest.approx(0.5)
        
    def test_normalize_audio_already_normalized(self):
        """Test normalizing already normalized audio."""
        audio_data = np.array([0.5, -0.5, 0.25, -0.25])
        normalized = normalize_audio(audio_data, target_level=0.9)
        
        assert np.max(np.abs(normalized)) == pytest.approx(0.9)
        
    def test_normalize_audio_silent(self):
        """Test normalizing silent audio."""
        audio_data = np.zeros(100)
        normalized = normalize_audio(audio_data)
        
        assert np.array_equal(normalized, audio_data)
        
    def test_normalize_audio_empty(self):
        """Test normalizing empty audio."""
        audio_data = np.array([])
        normalized = normalize_audio(audio_data)
        
        assert len(normalized) == 0
        
    def test_trim_silence_basic(self):
        """Test basic silence trimming."""
        # Create audio with silence at start and end
        sample_rate = 22050
        silence_duration = 0.5  # 0.5 seconds
        signal_duration = 1.0   # 1 second
        
        silence_samples = int(silence_duration * sample_rate)
        signal_samples = int(signal_duration * sample_rate)
        
        # Silent start + signal + silent end
        audio_data = np.concatenate([
            np.zeros(silence_samples),  # Silent start
            0.5 * np.sin(2 * np.pi * 440 * np.linspace(0, signal_duration, signal_samples)),  # Signal
            np.zeros(silence_samples)   # Silent end
        ])
        
        trimmed = trim_silence(audio_data, sample_rate, threshold=0.01)
        
        # Should be shorter than original
        assert len(trimmed) < len(audio_data)
        # Should contain the signal portion
        assert len(trimmed) > signal_samples * 0.8  # Allow some margin
        
    def test_trim_silence_all_silent(self):
        """Test trimming all-silent audio."""
        audio_data = np.zeros(22050)  # 1 second of silence
        trimmed = trim_silence(audio_data, 22050)
        
        # Should return original if all silent
        assert len(trimmed) == len(audio_data)
        
    def test_trim_silence_empty(self):
        """Test trimming empty audio."""
        audio_data = np.array([])
        trimmed = trim_silence(audio_data, 22050)
        
        assert len(trimmed) == 0
        
    def test_split_audio_by_silence_basic(self):
        """Test basic audio splitting by silence."""
        sample_rate = 22050
        
        # Create two signals separated by silence
        signal1 = 0.5 * np.sin(2 * np.pi * 440 * np.linspace(0, 1, sample_rate))
        silence = np.zeros(int(0.6 * sample_rate))  # 0.6 seconds silence
        signal2 = 0.5 * np.sin(2 * np.pi * 880 * np.linspace(0, 1, sample_rate))
        
        audio_data = np.concatenate([signal1, silence, signal2])
        
        segments = split_audio_by_silence(
            audio_data, sample_rate, 
            min_silence_duration=0.5, 
            silence_threshold=0.01
        )
        
        assert len(segments) == 2
        assert len(segments[0]) > sample_rate * 0.8  # First signal
        assert len(segments[1]) > sample_rate * 0.8  # Second signal
        
    def test_split_audio_by_silence_no_silence(self):
        """Test splitting audio with no silence."""
        sample_rate = 22050
        audio_data = 0.5 * np.sin(2 * np.pi * 440 * np.linspace(0, 2, 2 * sample_rate))
        
        segments = split_audio_by_silence(audio_data, sample_rate)
        
        assert len(segments) == 1
        assert len(segments[0]) == len(audio_data)
        
    def test_split_audio_by_silence_empty(self):
        """Test splitting empty audio."""
        segments = split_audio_by_silence(np.array([]), 22050)
        assert segments == []
        
    def test_calculate_audio_features_basic(self):
        """Test calculating basic audio features."""
        sample_rate = 22050
        duration = 2.0
        audio_data = 0.5 * np.sin(2 * np.pi * 440 * np.linspace(0, duration, int(sample_rate * duration)))
        
        features = calculate_audio_features(audio_data, sample_rate)
        
        expected_keys = [
            'duration', 'sample_rate', 'channels', 'rms_energy',
            'peak_amplitude', 'zero_crossing_rate', 'spectral_centroid', 'spectral_rolloff'
        ]
        
        for key in expected_keys:
            assert key in features
            
        assert features['duration'] == pytest.approx(duration, rel=0.1)
        assert features['sample_rate'] == sample_rate
        assert features['channels'] == 1
        assert features['rms_energy'] > 0
        assert features['peak_amplitude'] > 0
        
    def test_calculate_audio_features_empty(self):
        """Test calculating features for empty audio."""
        features = calculate_audio_features(np.array([]), 22050)
        assert features == {}
        
    def test_calculate_audio_features_stereo(self):
        """Test calculating features for stereo audio."""
        sample_rate = 22050
        # Create stereo audio (2 channels)
        mono_audio = 0.5 * np.sin(2 * np.pi * 440 * np.linspace(0, 1, sample_rate))
        stereo_audio = np.column_stack([mono_audio, mono_audio])
        
        features = calculate_audio_features(stereo_audio, sample_rate)
        
        assert features['channels'] == 2
        
    def test_calculate_audio_features_silent(self):
        """Test calculating features for silent audio."""
        audio_data = np.zeros(22050)  # 1 second of silence
        
        features = calculate_audio_features(audio_data, 22050)
        
        assert features['rms_energy'] == 0
        assert features['peak_amplitude'] == 0
        assert features['zero_crossing_rate'] == 0