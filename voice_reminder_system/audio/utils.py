"""
Audio utility functions for the voice reminder system.
"""

import os
import logging
from typing import List, Optional, Tuple
from pathlib import Path
import numpy as np

logger = logging.getLogger(__name__)


def get_audio_files(directory: str, recursive: bool = True) -> List[str]:
    """
    Get list of audio files in directory.
    
    Args:
        directory: Directory to search
        recursive: Whether to search subdirectories
        
    Returns:
        List of audio file paths
    """
    audio_extensions = {'.wav', '.mp3', '.flac', '.ogg', '.m4a'}
    audio_files = []
    
    if not os.path.exists(directory):
        logger.warning(f"Directory does not exist: {directory}")
        return audio_files
        
    if recursive:
        for root, _, files in os.walk(directory):
            for file in files:
                if Path(file).suffix.lower() in audio_extensions:
                    audio_files.append(os.path.join(root, file))
    else:
        for file in os.listdir(directory):
            file_path = os.path.join(directory, file)
            if os.path.isfile(file_path) and Path(file).suffix.lower() in audio_extensions:
                audio_files.append(file_path)
                
    return sorted(audio_files)


def create_audio_directory(base_path: str, user_id: Optional[str] = None) -> str:
    """
    Create directory structure for audio files.
    
    Args:
        base_path: Base directory path
        user_id: Optional user identifier for subdirectory
        
    Returns:
        Created directory path
    """
    if user_id:
        audio_dir = os.path.join(base_path, 'audio', 'users', user_id)
    else:
        audio_dir = os.path.join(base_path, 'audio')
        
    # Create subdirectories
    subdirs = ['samples', 'models', 'generated', 'temp']
    for subdir in subdirs:
        os.makedirs(os.path.join(audio_dir, subdir), exist_ok=True)
        
    logger.info(f"Created audio directory structure: {audio_dir}")
    return audio_dir


def validate_audio_file(file_path: str) -> bool:
    """
    Basic validation of audio file.
    
    Args:
        file_path: Path to audio file
        
    Returns:
        True if file appears to be valid audio file
    """
    if not os.path.exists(file_path):
        return False
        
    # Check file extension
    audio_extensions = {'.wav', '.mp3', '.flac', '.ogg', '.m4a'}
    if Path(file_path).suffix.lower() not in audio_extensions:
        return False
        
    # Check file size (should be > 1KB for meaningful audio)
    if os.path.getsize(file_path) < 1024:
        return False
        
    return True


def normalize_audio(audio_data: np.ndarray, target_level: float = 0.9) -> np.ndarray:
    """
    Normalize audio to target level.
    
    Args:
        audio_data: Audio data as numpy array
        target_level: Target peak level (0-1)
        
    Returns:
        Normalized audio data
    """
    if len(audio_data) == 0:
        return audio_data
        
    max_val = np.max(np.abs(audio_data))
    if max_val > 0:
        return audio_data * (target_level / max_val)
    return audio_data


def trim_silence(audio_data: np.ndarray, sample_rate: int, 
                threshold: float = 0.01, frame_length: int = 2048) -> np.ndarray:
    """
    Trim silence from beginning and end of audio.
    
    Args:
        audio_data: Audio data as numpy array
        sample_rate: Sample rate
        threshold: Silence threshold
        frame_length: Frame length for analysis
        
    Returns:
        Trimmed audio data
    """
    if len(audio_data) == 0:
        return audio_data
        
    # Find non-silent regions
    energy = np.array([
        np.sqrt(np.mean(audio_data[i:i+frame_length]**2))
        for i in range(0, len(audio_data) - frame_length, frame_length//2)
    ])
    
    non_silent = energy > threshold
    if not np.any(non_silent):
        return audio_data  # All silent, return as-is
        
    # Find start and end of non-silent region
    start_frame = np.argmax(non_silent)
    end_frame = len(non_silent) - np.argmax(non_silent[::-1]) - 1
    
    start_sample = start_frame * frame_length // 2
    end_sample = min(len(audio_data), (end_frame + 1) * frame_length // 2)
    
    return audio_data[start_sample:end_sample]


def split_audio_by_silence(audio_data: np.ndarray, sample_rate: int,
                          min_silence_duration: float = 0.5,
                          silence_threshold: float = 0.01) -> List[np.ndarray]:
    """
    Split audio into segments based on silence.
    
    Args:
        audio_data: Audio data as numpy array
        sample_rate: Sample rate
        min_silence_duration: Minimum silence duration to split on (seconds)
        silence_threshold: Silence threshold
        
    Returns:
        List of audio segments
    """
    if len(audio_data) == 0:
        return []
        
    min_silence_samples = int(min_silence_duration * sample_rate)
    frame_length = 1024
    
    # Calculate energy for each frame
    energy = []
    for i in range(0, len(audio_data) - frame_length, frame_length):
        frame_energy = np.sqrt(np.mean(audio_data[i:i+frame_length]**2))
        energy.append(frame_energy)
        
    # Find silence regions
    is_silent = np.array(energy) < silence_threshold
    
    # Find segment boundaries
    segments = []
    segment_start = 0
    silence_start = None
    
    for i, silent in enumerate(is_silent):
        sample_pos = i * frame_length
        
        if silent and silence_start is None:
            silence_start = i
        elif not silent and silence_start is not None:
            # End of silence
            silence_duration = (i - silence_start) * frame_length
            if silence_duration >= min_silence_samples:
                # Split here
                segment_end = silence_start * frame_length
                if segment_end > segment_start:
                    segments.append(audio_data[segment_start:segment_end])
                segment_start = sample_pos
            silence_start = None
            
    # Add final segment
    if segment_start < len(audio_data):
        segments.append(audio_data[segment_start:])
        
    return [seg for seg in segments if len(seg) > sample_rate * 0.1]  # Min 0.1s segments


def calculate_audio_features(audio_data: np.ndarray, sample_rate: int) -> dict:
    """
    Calculate basic audio features for analysis.
    
    Args:
        audio_data: Audio data as numpy array
        sample_rate: Sample rate
        
    Returns:
        Dictionary of audio features
    """
    if len(audio_data) == 0:
        return {}
        
    features = {
        'duration': len(audio_data) / sample_rate,
        'sample_rate': sample_rate,
        'channels': 1 if audio_data.ndim == 1 else audio_data.shape[1],
        'rms_energy': np.sqrt(np.mean(audio_data ** 2)),
        'peak_amplitude': np.max(np.abs(audio_data)),
        'zero_crossing_rate': np.mean(np.abs(np.diff(np.sign(audio_data)))) / 2,
        'spectral_centroid': _calculate_spectral_centroid(audio_data, sample_rate),
        'spectral_rolloff': _calculate_spectral_rolloff(audio_data, sample_rate)
    }
    
    return features


def _calculate_spectral_centroid(audio_data: np.ndarray, sample_rate: int) -> float:
    """Calculate spectral centroid (brightness measure)."""
    try:
        import librosa
        centroid = librosa.feature.spectral_centroid(y=audio_data, sr=sample_rate)
        return float(np.mean(centroid))
    except ImportError:
        # Fallback calculation without librosa
        fft = np.fft.fft(audio_data)
        magnitude = np.abs(fft[:len(fft)//2])
        freqs = np.fft.fftfreq(len(fft), 1/sample_rate)[:len(fft)//2]
        
        if np.sum(magnitude) > 0:
            centroid = np.sum(freqs * magnitude) / np.sum(magnitude)
            return float(centroid)
        return 0.0


def _calculate_spectral_rolloff(audio_data: np.ndarray, sample_rate: int, 
                               rolloff_percent: float = 0.85) -> float:
    """Calculate spectral rolloff frequency."""
    try:
        import librosa
        rolloff = librosa.feature.spectral_rolloff(
            y=audio_data, sr=sample_rate, roll_percent=rolloff_percent
        )
        return float(np.mean(rolloff))
    except ImportError:
        # Fallback calculation
        fft = np.fft.fft(audio_data)
        magnitude = np.abs(fft[:len(fft)//2])
        freqs = np.fft.fftfreq(len(fft), 1/sample_rate)[:len(fft)//2]
        
        total_energy = np.sum(magnitude)
        if total_energy > 0:
            cumulative_energy = np.cumsum(magnitude)
            rolloff_idx = np.where(cumulative_energy >= rolloff_percent * total_energy)[0]
            if len(rolloff_idx) > 0:
                return float(freqs[rolloff_idx[0]])
        return float(sample_rate / 4)  # Default to quarter of Nyquist frequency