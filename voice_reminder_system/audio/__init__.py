"""
Audio processing module for the voice reminder system.

This module provides functionality for:
- Audio file handling (load, save, convert)
- Audio recording for voice samples
- Audio quality validation
- Audio processing utilities
- Text-to-speech synthesis with voice modification
"""

from .processor import (
    AudioProcessor,
    AudioRecorder,
    AudioQualityValidator,
    AudioQualityMetrics
)
from .utils import (
    get_audio_files,
    create_audio_directory,
    validate_audio_file,
    normalize_audio,
    trim_silence,
    split_audio_by_silence,
    calculate_audio_features
)
from .tts_engine import (
    TTSEngine,
    SpeechSynthesizer,
    VoiceParameters
)
from .voice_cloning import (
    VoiceCloner,
    VoiceCloneManager,
    VoiceCloneConfig,
    VoiceSample
)

__all__ = [
    'AudioProcessor',
    'AudioRecorder', 
    'AudioQualityValidator',
    'AudioQualityMetrics',
    'get_audio_files',
    'create_audio_directory',
    'validate_audio_file',
    'normalize_audio',
    'trim_silence',
    'split_audio_by_silence',
    'calculate_audio_features',
    'TTSEngine',
    'SpeechSynthesizer',
    'VoiceParameters',
    'VoiceCloner',
    'VoiceCloneManager',
    'VoiceCloneConfig',
    'VoiceSample'
]