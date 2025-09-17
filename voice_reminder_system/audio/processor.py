"""
Audio processing utilities for the voice reminder system.

This module provides functionality for:
- Loading and saving audio files in various formats
- Audio format conversion
- Audio recording for voice sample collection
- Audio quality validation
"""

import os
import logging
from typing import Optional, Tuple, List, Dict, Any
from pathlib import Path
import numpy as np
import librosa
import soundfile as sf
try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False
    pyaudio = None
import wave
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class AudioQualityMetrics:
    """Metrics for evaluating audio quality."""
    duration: float
    sample_rate: int
    channels: int
    rms_energy: float
    snr_estimate: float
    silence_ratio: float
    quality_score: float
    is_acceptable: bool


class AudioProcessor:
    """Handles audio file operations and processing."""
    
    SUPPORTED_FORMATS = ['.wav', '.mp3', '.flac', '.ogg', '.m4a']
    DEFAULT_SAMPLE_RATE = 22050
    DEFAULT_CHANNELS = 1
    
    def __init__(self, sample_rate: int = DEFAULT_SAMPLE_RATE):
        """
        Initialize AudioProcessor.
        
        Args:
            sample_rate: Target sample rate for audio processing
        """
        self.sample_rate = sample_rate
        
    def load_audio(self, file_path: str, target_sr: Optional[int] = None) -> Tuple[np.ndarray, int]:
        """
        Load audio file and return audio data and sample rate.
        
        Args:
            file_path: Path to audio file
            target_sr: Target sample rate (uses instance default if None)
            
        Returns:
            Tuple of (audio_data, sample_rate)
            
        Raises:
            FileNotFoundError: If audio file doesn't exist
            ValueError: If audio format is not supported
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Audio file not found: {file_path}")
            
        file_ext = Path(file_path).suffix.lower()
        if file_ext not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported audio format: {file_ext}")
            
        try:
            target_sr = target_sr or self.sample_rate
            audio_data, sr = librosa.load(file_path, sr=target_sr, mono=True)
            logger.info(f"Loaded audio: {file_path} (duration: {len(audio_data)/sr:.2f}s)")
            return audio_data, sr
        except Exception as e:
            logger.error(f"Failed to load audio file {file_path}: {e}")
            raise
            
    def save_audio(self, audio_data: np.ndarray, file_path: str, 
                   sample_rate: int, format: str = 'wav') -> bool:
        """
        Save audio data to file.
        
        Args:
            audio_data: Audio data as numpy array
            file_path: Output file path
            sample_rate: Sample rate of audio data
            format: Output format ('wav', 'flac', 'ogg')
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Ensure output directory exists
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Normalize audio data to prevent clipping
            if np.max(np.abs(audio_data)) > 1.0:
                audio_data = audio_data / np.max(np.abs(audio_data)) * 0.95
                
            sf.write(file_path, audio_data, sample_rate, format=format.upper())
            logger.info(f"Saved audio: {file_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to save audio file {file_path}: {e}")
            return False
            
    def convert_format(self, input_path: str, output_path: str, 
                      target_format: str = 'wav', target_sr: Optional[int] = None) -> bool:
        """
        Convert audio file to different format.
        
        Args:
            input_path: Input audio file path
            output_path: Output audio file path
            target_format: Target format ('wav', 'flac', 'ogg')
            target_sr: Target sample rate (keeps original if None)
            
        Returns:
            True if conversion successful, False otherwise
        """
        try:
            audio_data, sr = self.load_audio(input_path, target_sr)
            return self.save_audio(audio_data, output_path, sr, target_format)
        except Exception as e:
            logger.error(f"Failed to convert {input_path} to {output_path}: {e}")
            return False


class AudioRecorder:
    """Handles audio recording functionality."""
    
    def __init__(self, sample_rate: int = 22050, channels: int = 1, 
                 chunk_size: int = 1024, format: int = None):
        """
        Initialize AudioRecorder.
        
        Args:
            sample_rate: Recording sample rate
            channels: Number of audio channels
            chunk_size: Audio buffer chunk size
            format: PyAudio format
        """
        if not PYAUDIO_AVAILABLE:
            raise ImportError("PyAudio is required for audio recording functionality")
            
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = chunk_size
        self.format = format or pyaudio.paInt16
        self.audio = pyaudio.PyAudio()
        
    def __del__(self):
        """Cleanup PyAudio instance."""
        if hasattr(self, 'audio'):
            self.audio.terminate()
            
    def get_input_devices(self) -> List[Dict[str, Any]]:
        """
        Get list of available audio input devices.
        
        Returns:
            List of device information dictionaries
        """
        devices = []
        for i in range(self.audio.get_device_count()):
            device_info = self.audio.get_device_info_by_index(i)
            if device_info['maxInputChannels'] > 0:
                devices.append({
                    'index': i,
                    'name': device_info['name'],
                    'channels': device_info['maxInputChannels'],
                    'sample_rate': device_info['defaultSampleRate']
                })
        return devices
        
    def record_audio(self, duration: float, device_index: Optional[int] = None) -> np.ndarray:
        """
        Record audio for specified duration.
        
        Args:
            duration: Recording duration in seconds
            device_index: Input device index (uses default if None)
            
        Returns:
            Recorded audio data as numpy array
            
        Raises:
            RuntimeError: If recording fails
        """
        try:
            stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self.chunk_size
            )
            
            logger.info(f"Recording audio for {duration} seconds...")
            frames = []
            
            for _ in range(int(self.sample_rate / self.chunk_size * duration)):
                data = stream.read(self.chunk_size)
                frames.append(data)
                
            stream.stop_stream()
            stream.close()
            
            # Convert to numpy array
            audio_data = np.frombuffer(b''.join(frames), dtype=np.int16)
            audio_data = audio_data.astype(np.float32) / 32768.0  # Normalize to [-1, 1]
            
            logger.info("Recording completed successfully")
            return audio_data
            
        except Exception as e:
            logger.error(f"Recording failed: {e}")
            raise RuntimeError(f"Failed to record audio: {e}")
            
    def record_to_file(self, file_path: str, duration: float, 
                      device_index: Optional[int] = None) -> bool:
        """
        Record audio directly to file.
        
        Args:
            file_path: Output file path
            duration: Recording duration in seconds
            device_index: Input device index (uses default if None)
            
        Returns:
            True if recording successful, False otherwise
        """
        try:
            audio_data = self.record_audio(duration, device_index)
            
            # Ensure output directory exists
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Save as WAV file
            with wave.open(file_path, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.audio.get_sample_size(self.format))
                wf.setframerate(self.sample_rate)
                
                # Convert back to int16 for WAV
                audio_int16 = (audio_data * 32767).astype(np.int16)
                wf.writeframes(audio_int16.tobytes())
                
            logger.info(f"Audio recorded and saved to: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to record to file {file_path}: {e}")
            return False


class AudioQualityValidator:
    """Validates audio quality for voice cloning purposes."""
    
    def __init__(self, min_duration: float = 1.0, max_duration: float = 30.0,
                 min_sample_rate: int = 16000, min_snr: float = 10.0):
        """
        Initialize AudioQualityValidator.
        
        Args:
            min_duration: Minimum acceptable duration in seconds
            max_duration: Maximum acceptable duration in seconds
            min_sample_rate: Minimum acceptable sample rate
            min_snr: Minimum acceptable signal-to-noise ratio in dB
        """
        self.min_duration = min_duration
        self.max_duration = max_duration
        self.min_sample_rate = min_sample_rate
        self.min_snr = min_snr
        
    def validate_audio(self, audio_data: np.ndarray, sample_rate: int) -> AudioQualityMetrics:
        """
        Validate audio quality and return metrics.
        
        Args:
            audio_data: Audio data as numpy array
            sample_rate: Sample rate of audio data
            
        Returns:
            AudioQualityMetrics object with validation results
        """
        duration = len(audio_data) / sample_rate
        channels = 1 if audio_data.ndim == 1 else audio_data.shape[1]
        
        # Calculate RMS energy
        rms_energy = np.sqrt(np.mean(audio_data ** 2))
        
        # Estimate SNR (simple approach using energy in different frequency bands)
        snr_estimate = self._estimate_snr(audio_data, sample_rate)
        
        # Calculate silence ratio
        silence_ratio = self._calculate_silence_ratio(audio_data)
        
        # Calculate overall quality score (0-1)
        quality_score = self._calculate_quality_score(
            duration, sample_rate, rms_energy, snr_estimate, silence_ratio
        )
        
        # Determine if audio is acceptable
        is_acceptable = (
            self.min_duration <= duration <= self.max_duration and
            sample_rate >= self.min_sample_rate and
            snr_estimate >= self.min_snr and
            rms_energy > 0.01 and  # Not too quiet
            silence_ratio < 0.5    # Not too much silence
        )
        
        return AudioQualityMetrics(
            duration=duration,
            sample_rate=sample_rate,
            channels=channels,
            rms_energy=rms_energy,
            snr_estimate=snr_estimate,
            silence_ratio=silence_ratio,
            quality_score=quality_score,
            is_acceptable=is_acceptable
        )
        
    def _estimate_snr(self, audio_data: np.ndarray, sample_rate: int) -> float:
        """
        Estimate signal-to-noise ratio using spectral analysis.
        
        Args:
            audio_data: Audio data
            sample_rate: Sample rate
            
        Returns:
            Estimated SNR in dB
        """
        try:
            # Compute power spectral density
            freqs, psd = librosa.core.spectrum._spectrogram(
                y=audio_data, n_fft=2048, hop_length=512
            )
            
            # Estimate signal power (mid frequencies) vs noise power (high frequencies)
            mid_freq_power = np.mean(psd[len(psd)//4:len(psd)//2])
            high_freq_power = np.mean(psd[3*len(psd)//4:])
            
            if high_freq_power > 0:
                snr_db = 10 * np.log10(mid_freq_power / high_freq_power)
                return max(0, min(snr_db, 50))  # Clamp between 0-50 dB
            else:
                return 50.0  # Very high SNR if no high-frequency noise
                
        except Exception:
            # Fallback: simple energy-based estimate
            signal_power = np.mean(audio_data ** 2)
            noise_estimate = np.mean(np.abs(np.diff(audio_data))) ** 2
            if noise_estimate > 0:
                return 10 * np.log10(signal_power / noise_estimate)
            return 30.0  # Default reasonable value
            
    def _calculate_silence_ratio(self, audio_data: np.ndarray, 
                               threshold: float = 0.01) -> float:
        """
        Calculate ratio of silent samples in audio.
        
        Args:
            audio_data: Audio data
            threshold: Silence threshold
            
        Returns:
            Ratio of silent samples (0-1)
        """
        silent_samples = np.sum(np.abs(audio_data) < threshold)
        return silent_samples / len(audio_data)
        
    def _calculate_quality_score(self, duration: float, sample_rate: int,
                               rms_energy: float, snr: float, 
                               silence_ratio: float) -> float:
        """
        Calculate overall quality score (0-1).
        
        Args:
            duration: Audio duration
            sample_rate: Sample rate
            rms_energy: RMS energy
            snr: Signal-to-noise ratio
            silence_ratio: Silence ratio
            
        Returns:
            Quality score between 0 and 1
        """
        # Duration score (prefer 3-10 seconds)
        if 3 <= duration <= 10:
            duration_score = 1.0
        elif 1 <= duration < 3 or 10 < duration <= 20:
            duration_score = 0.7
        else:
            duration_score = 0.3
            
        # Sample rate score
        sr_score = min(1.0, sample_rate / 22050)
        
        # Energy score (prefer moderate energy levels)
        energy_score = min(1.0, rms_energy / 0.1) if rms_energy < 0.1 else 1.0
        
        # SNR score
        snr_score = min(1.0, max(0.0, (snr - 5) / 20))  # 5-25 dB range
        
        # Silence score (prefer less silence)
        silence_score = max(0.0, 1.0 - silence_ratio * 2)
        
        # Weighted average
        weights = [0.2, 0.15, 0.25, 0.25, 0.15]
        scores = [duration_score, sr_score, energy_score, snr_score, silence_score]
        
        return sum(w * s for w, s in zip(weights, scores))