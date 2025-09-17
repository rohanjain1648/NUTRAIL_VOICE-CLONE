"""
Voice cloning implementation using Coqui TTS.
Provides advanced voice cloning capabilities for personalized speech synthesis.
"""

import os
import logging
import tempfile
import shutil
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import numpy as np
from dataclasses import dataclass, field
from datetime import datetime
import json

try:
    from TTS.api import TTS
    from TTS.utils.manage import ModelManager
    COQUI_TTS_AVAILABLE = True
except ImportError:
    TTS = None
    ModelManager = None
    COQUI_TTS_AVAILABLE = False

from ..models.data_models import VoiceModel
from .processor import AudioProcessor, AudioQualityValidator, AudioQualityMetrics


@dataclass
class VoiceCloneConfig:
    """Configuration for voice cloning."""
    model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"
    language: str = "en"
    speaker_wav_path: Optional[str] = None
    output_path: str = "voice_models"
    min_samples: int = 3
    max_samples: int = 20
    sample_duration_min: float = 3.0
    sample_duration_max: float = 15.0
    quality_threshold: float = 0.6
    
    def __post_init__(self):
        """Validate configuration."""
        if self.min_samples < 1:
            raise ValueError("min_samples must be at least 1")
        if self.max_samples < self.min_samples:
            raise ValueError("max_samples must be >= min_samples")
        if self.sample_duration_min <= 0:
            raise ValueError("sample_duration_min must be positive")
        if self.sample_duration_max <= self.sample_duration_min:
            raise ValueError("sample_duration_max must be > sample_duration_min")
        if not 0.0 <= self.quality_threshold <= 1.0:
            raise ValueError("quality_threshold must be between 0.0 and 1.0")


@dataclass
class VoiceSample:
    """Represents a voice sample for training."""
    file_path: str
    text: str
    language: str
    duration: float
    quality_metrics: AudioQualityMetrics
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'file_path': self.file_path,
            'text': self.text,
            'language': self.language,
            'duration': self.duration,
            'quality_score': self.quality_metrics.quality_score,
            'is_acceptable': self.quality_metrics.is_acceptable,
            'created_at': self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VoiceSample':
        """Create from dictionary."""
        # Create minimal quality metrics for loading
        quality_metrics = AudioQualityMetrics(
            duration=data.get('duration', 0.0),
            sample_rate=22050,
            channels=1,
            rms_energy=0.0,
            snr_estimate=0.0,
            silence_ratio=0.0,
            quality_score=data.get('quality_score', 0.0),
            is_acceptable=data.get('is_acceptable', False)
        )
        
        return cls(
            file_path=data['file_path'],
            text=data['text'],
            language=data['language'],
            duration=data['duration'],
            quality_metrics=quality_metrics,
            created_at=datetime.fromisoformat(data.get('created_at', datetime.now().isoformat()))
        )


class VoiceCloner:
    """
    Voice cloning system using Coqui TTS.
    Handles voice sample collection, training, and synthesis.
    """
    
    def __init__(self, config: VoiceCloneConfig = None):
        """
        Initialize voice cloner.
        
        Args:
            config: Voice cloning configuration
        """
        self.logger = logging.getLogger(__name__)
        self.config = config or VoiceCloneConfig()
        self.audio_processor = AudioProcessor()
        self.quality_validator = AudioQualityValidator()
        
        # Initialize TTS model
        self.tts_model = None
        self.model_manager = None
        self._initialize_tts()
        
        # Voice samples storage
        self.voice_samples: List[VoiceSample] = []
        self.samples_file = Path(self.config.output_path) / "voice_samples.json"
        
        # Create output directory
        Path(self.config.output_path).mkdir(parents=True, exist_ok=True)
        
        # Load existing samples
        self._load_voice_samples()
    
    def _initialize_tts(self):
        """Initialize Coqui TTS model."""
        if not COQUI_TTS_AVAILABLE:
            self.logger.warning("Coqui TTS not available. Voice cloning functionality limited.")
            return
        
        try:
            self.logger.info(f"Initializing TTS model: {self.config.model_name}")
            self.tts_model = TTS(self.config.model_name)
            self.model_manager = ModelManager()
            self.logger.info("TTS model initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize TTS model: {e}")
            self.tts_model = None
    
    def is_available(self) -> bool:
        """Check if voice cloning is available."""
        return COQUI_TTS_AVAILABLE and self.tts_model is not None
    
    def get_available_models(self) -> List[str]:
        """Get list of available TTS models."""
        if not self.model_manager:
            return []
        
        try:
            models = self.model_manager.list_models()
            # Filter for multilingual models suitable for voice cloning
            voice_clone_models = [
                model for model in models 
                if 'xtts' in model.lower() or 'voice_clone' in model.lower()
            ]
            return voice_clone_models
        except Exception as e:
            self.logger.error(f"Failed to get available models: {e}")
            return []
    
    def add_voice_sample(self, audio_file: str, text: str, language: str = 'en') -> bool:
        """
        Add a voice sample for training.
        
        Args:
            audio_file: Path to audio file
            text: Text that was spoken
            language: Language of the sample
            
        Returns:
            True if sample was added successfully
        """
        if not os.path.exists(audio_file):
            self.logger.error(f"Audio file not found: {audio_file}")
            return False
        
        try:
            # Load and validate audio
            audio_data, sample_rate = self.audio_processor.load_audio(audio_file)
            quality_metrics = self.quality_validator.validate_audio(audio_data, sample_rate)
            
            # Check quality requirements
            if not quality_metrics.is_acceptable:
                self.logger.warning(f"Audio quality not acceptable: {audio_file}")
                self.logger.warning(f"Quality score: {quality_metrics.quality_score:.2f}")
                return False
            
            # Check duration requirements
            if not (self.config.sample_duration_min <= quality_metrics.duration <= self.config.sample_duration_max):
                self.logger.warning(f"Audio duration {quality_metrics.duration:.1f}s outside acceptable range")
                return False
            
            # Check if we already have too many samples
            if len(self.voice_samples) >= self.config.max_samples:
                self.logger.warning(f"Maximum number of samples ({self.config.max_samples}) reached")
                return False
            
            # Copy audio file to voice samples directory
            samples_dir = Path(self.config.output_path) / "samples"
            samples_dir.mkdir(exist_ok=True)
            
            sample_filename = f"sample_{len(self.voice_samples):03d}_{language}.wav"
            sample_path = samples_dir / sample_filename
            
            # Convert and save in standard format
            success = self.audio_processor.save_audio(
                audio_data, str(sample_path), sample_rate, 'wav'
            )
            
            if not success:
                self.logger.error(f"Failed to save audio sample: {sample_path}")
                return False
            
            # Create voice sample object
            voice_sample = VoiceSample(
                file_path=str(sample_path),
                text=text,
                language=language,
                duration=quality_metrics.duration,
                quality_metrics=quality_metrics
            )
            
            self.voice_samples.append(voice_sample)
            self._save_voice_samples()
            
            self.logger.info(f"Added voice sample: {sample_path}")
            self.logger.info(f"Total samples: {len(self.voice_samples)}/{self.config.max_samples}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to add voice sample: {e}")
            return False
    
    def remove_voice_sample(self, index: int) -> bool:
        """
        Remove a voice sample.
        
        Args:
            index: Index of sample to remove
            
        Returns:
            True if sample was removed successfully
        """
        if not 0 <= index < len(self.voice_samples):
            self.logger.error(f"Invalid sample index: {index}")
            return False
        
        try:
            sample = self.voice_samples[index]
            
            # Remove file if it exists
            if os.path.exists(sample.file_path):
                os.remove(sample.file_path)
            
            # Remove from list
            self.voice_samples.pop(index)
            self._save_voice_samples()
            
            self.logger.info(f"Removed voice sample: {sample.file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to remove voice sample: {e}")
            return False
    
    def get_voice_samples(self) -> List[VoiceSample]:
        """Get list of voice samples."""
        return self.voice_samples.copy()
    
    def get_sample_statistics(self) -> Dict[str, Any]:
        """Get statistics about voice samples."""
        if not self.voice_samples:
            return {
                'total_samples': 0,
                'languages': [],
                'total_duration': 0.0,
                'average_quality': 0.0,
                'ready_for_training': False,
                'min_samples_required': self.config.min_samples,
                'max_samples_allowed': self.config.max_samples
            }
        
        languages = list(set(sample.language for sample in self.voice_samples))
        total_duration = sum(sample.duration for sample in self.voice_samples)
        average_quality = sum(sample.quality_metrics.quality_score for sample in self.voice_samples) / len(self.voice_samples)
        ready_for_training = len(self.voice_samples) >= self.config.min_samples
        
        return {
            'total_samples': len(self.voice_samples),
            'languages': languages,
            'total_duration': total_duration,
            'average_quality': round(average_quality, 2),  # Round to avoid floating point precision issues
            'ready_for_training': ready_for_training,
            'min_samples_required': self.config.min_samples,
            'max_samples_allowed': self.config.max_samples
        }
    
    def create_voice_model(self, model_name: str, language: str = 'en') -> Optional[VoiceModel]:
        """
        Create a voice model from collected samples.
        
        Args:
            model_name: Name for the voice model
            language: Primary language for the model
            
        Returns:
            VoiceModel if successful, None otherwise
        """
        if len(self.voice_samples) < self.config.min_samples:
            self.logger.error(f"Not enough samples. Need at least {self.config.min_samples}, have {len(self.voice_samples)}")
            return None
        
        if not self.is_available():
            self.logger.warning("Advanced voice cloning not available, creating basic voice model")
            # Create a basic voice model even without Coqui TTS
            return self._create_basic_voice_model(model_name, language)
        
        try:
            # Filter samples by language
            language_samples = [s for s in self.voice_samples if s.language == language]
            if not language_samples:
                self.logger.warning(f"No samples found for language {language}, using all samples")
                language_samples = self.voice_samples
            
            # Create model directory
            model_dir = Path(self.config.output_path) / "models" / model_name
            model_dir.mkdir(parents=True, exist_ok=True)
            
            # For XTTS, we use the best quality sample as speaker reference
            best_sample = max(language_samples, key=lambda s: s.quality_metrics.quality_score)
            speaker_wav_path = best_sample.file_path
            
            # Create voice model metadata
            model_metadata = {
                'model_name': model_name,
                'model_type': 'coqui_xtts',
                'speaker_wav_path': speaker_wav_path,
                'language_support': [language],
                'created_at': datetime.now().isoformat(),
                'samples_used': len(language_samples),
                'average_quality': sum(s.quality_metrics.quality_score for s in language_samples) / len(language_samples),
                'total_duration': sum(s.duration for s in language_samples),
                'tts_model_name': self.config.model_name
            }
            
            # Save metadata
            metadata_file = model_dir / "model_metadata.json"
            with open(metadata_file, 'w') as f:
                json.dump(model_metadata, f, indent=2)
            
            # Copy speaker reference file
            speaker_ref_path = model_dir / "speaker_reference.wav"
            shutil.copy2(speaker_wav_path, speaker_ref_path)
            
            # Create VoiceModel object
            voice_model = VoiceModel(
                model_path=str(model_dir),
                language_support=[language],
                quality_score=model_metadata['average_quality'],
                sample_count=len(language_samples),
                model_size_mb=self._calculate_model_size(model_dir)
            )
            
            self.logger.info(f"Created voice model: {model_name}")
            self.logger.info(f"Model path: {model_dir}")
            self.logger.info(f"Quality score: {voice_model.quality_score:.2f}")
            
            return voice_model
            
        except Exception as e:
            self.logger.error(f"Failed to create voice model: {e}")
            return None
    
    def synthesize_with_voice_model(self, 
                                   text: str, 
                                   voice_model: VoiceModel, 
                                   language: str = 'en',
                                   output_file: Optional[str] = None) -> Optional[str]:
        """
        Synthesize speech using a trained voice model.
        
        Args:
            text: Text to synthesize
            voice_model: Voice model to use
            language: Language for synthesis
            output_file: Output file path
            
        Returns:
            Path to generated audio file if successful
        """
        if not self.is_available():
            self.logger.error("Voice cloning not available")
            return None
        
        if not text.strip():
            self.logger.error("Text cannot be empty")
            return None
        
        try:
            # Load model metadata
            model_dir = Path(voice_model.model_path)
            metadata_file = model_dir / "model_metadata.json"
            
            if not metadata_file.exists():
                self.logger.error(f"Model metadata not found: {metadata_file}")
                return None
            
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
            
            # Check if this is an advanced voice model
            if metadata.get('model_type') == 'basic_voice_model':
                self.logger.warning("Cannot synthesize with basic voice model - advanced TTS not available")
                return None
            
            # Get speaker reference file
            speaker_ref_path = model_dir / "speaker_reference.wav"
            if not speaker_ref_path.exists():
                self.logger.error(f"Speaker reference not found: {speaker_ref_path}")
                return None
            
            # Create output file path
            if output_file is None:
                timestamp = int(datetime.now().timestamp())
                output_file = str(model_dir / f"synthesis_{timestamp}.wav")
            
            # Synthesize speech
            self.logger.info(f"Synthesizing: {text[:50]}...")
            
            self.tts_model.tts_to_file(
                text=text,
                speaker_wav=str(speaker_ref_path),
                language=language,
                file_path=output_file
            )
            
            # Verify output file
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                self.logger.info(f"Speech synthesized successfully: {output_file}")
                return output_file
            else:
                self.logger.error("Synthesis failed - no output file generated")
                return None
                
        except Exception as e:
            self.logger.error(f"Speech synthesis failed: {e}")
            return None
    
    def test_voice_model(self, voice_model: VoiceModel, language: str = 'en') -> bool:
        """
        Test a voice model with sample text.
        
        Args:
            voice_model: Voice model to test
            language: Language for testing
            
        Returns:
            True if test successful
        """
        test_phrases = {
            'en': "This is a test of your cloned voice. How does it sound?",
            'hi': "यह आपकी क्लोन की गई आवाज का परीक्षण है। यह कैसी लगती है?",
            'mwr': "यो आपरी क्लोन री गई आवाज रो परीक्षण है। यो कैसी लागती है?"
        }
        
        test_text = test_phrases.get(language, test_phrases['en'])
        
        try:
            output_file = self.synthesize_with_voice_model(test_text, voice_model, language)
            
            if output_file and os.path.exists(output_file):
                # Clean up test file
                try:
                    os.remove(output_file)
                except:
                    pass
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Voice model test failed: {e}")
            return False
    
    def _load_voice_samples(self):
        """Load voice samples from file."""
        if not self.samples_file.exists():
            return
        
        try:
            with open(self.samples_file, 'r') as f:
                samples_data = json.load(f)
            
            self.voice_samples = []
            for sample_data in samples_data:
                try:
                    sample = VoiceSample.from_dict(sample_data)
                    # Verify file still exists
                    if os.path.exists(sample.file_path):
                        self.voice_samples.append(sample)
                    else:
                        self.logger.warning(f"Sample file not found: {sample.file_path}")
                except Exception as e:
                    self.logger.warning(f"Failed to load sample: {e}")
            
            self.logger.info(f"Loaded {len(self.voice_samples)} voice samples")
            
        except Exception as e:
            self.logger.error(f"Failed to load voice samples: {e}")
    
    def _save_voice_samples(self):
        """Save voice samples to file."""
        try:
            samples_data = [sample.to_dict() for sample in self.voice_samples]
            
            with open(self.samples_file, 'w') as f:
                json.dump(samples_data, f, indent=2)
            
        except Exception as e:
            self.logger.error(f"Failed to save voice samples: {e}")
    
    def _create_basic_voice_model(self, model_name: str, language: str) -> VoiceModel:
        """Create a basic voice model without advanced TTS."""
        try:
            # Create model directory
            model_dir = Path(self.config.output_path) / "models" / model_name
            model_dir.mkdir(parents=True, exist_ok=True)
            
            # Filter samples by language
            language_samples = [s for s in self.voice_samples if s.language == language]
            if not language_samples:
                language_samples = self.voice_samples
            
            # Create basic model metadata
            model_metadata = {
                'model_name': model_name,
                'model_type': 'basic_voice_model',
                'language_support': [language],
                'created_at': datetime.now().isoformat(),
                'samples_used': len(language_samples),
                'average_quality': sum(s.quality_metrics.quality_score for s in language_samples) / len(language_samples),
                'total_duration': sum(s.duration for s in language_samples)
            }
            
            # Save metadata
            metadata_file = model_dir / "model_metadata.json"
            with open(metadata_file, 'w') as f:
                json.dump(model_metadata, f, indent=2)
            
            # Create VoiceModel object
            voice_model = VoiceModel(
                model_path=str(model_dir),
                language_support=[language],
                quality_score=model_metadata['average_quality'],
                sample_count=len(language_samples),
                model_size_mb=self._calculate_model_size(model_dir)
            )
            
            self.logger.info(f"Created basic voice model: {model_name}")
            return voice_model
            
        except Exception as e:
            self.logger.error(f"Failed to create basic voice model: {e}")
            return None
    
    def _calculate_model_size(self, model_dir: Path) -> float:
        """Calculate model size in MB."""
        try:
            total_size = 0
            for file_path in model_dir.rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
            return total_size / (1024 * 1024)  # Convert to MB
        except Exception:
            return 0.0
    
    def cleanup(self):
        """Clean up resources."""
        self._save_voice_samples()
        if hasattr(self, 'tts_model'):
            self.tts_model = None
        self.logger.info("Voice cloner cleaned up")


class VoiceCloneManager:
    """
    High-level manager for voice cloning operations.
    Provides a simplified interface for voice cloning workflow.
    """
    
    def __init__(self, output_dir: str = "voice_models"):
        """
        Initialize voice clone manager.
        
        Args:
            output_dir: Directory for storing voice models and samples
        """
        self.logger = logging.getLogger(__name__)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize voice cloner
        config = VoiceCloneConfig(output_path=str(self.output_dir))
        self.voice_cloner = VoiceCloner(config)
        
        # Track available voice models
        self.voice_models: Dict[str, VoiceModel] = {}
        self._discover_voice_models()
    
    def is_available(self) -> bool:
        """Check if voice cloning is available."""
        return self.voice_cloner.is_available()
    
    def get_status(self) -> Dict[str, Any]:
        """Get voice cloning system status."""
        stats = self.voice_cloner.get_sample_statistics()
        
        return {
            'available': self.is_available(),
            'voice_models': len(self.voice_models),
            'voice_samples': stats['total_samples'],
            'ready_for_training': stats['ready_for_training'],
            'supported_languages': ['en', 'hi', 'mwr'],
            'sample_requirements': {
                'min_samples': stats['min_samples_required'],
                'max_samples': stats['max_samples_allowed'],
                'duration_range': f"{self.voice_cloner.config.sample_duration_min}-{self.voice_cloner.config.sample_duration_max}s"
            }
        }
    
    def add_voice_sample(self, audio_file: str, text: str, language: str = 'en') -> bool:
        """Add a voice sample."""
        return self.voice_cloner.add_voice_sample(audio_file, text, language)
    
    def get_voice_samples(self) -> List[VoiceSample]:
        """Get voice samples."""
        return self.voice_cloner.get_voice_samples()
    
    def create_voice_model(self, model_name: str, language: str = 'en') -> Optional[VoiceModel]:
        """Create a voice model."""
        voice_model = self.voice_cloner.create_voice_model(model_name, language)
        if voice_model:
            self.voice_models[model_name] = voice_model
        return voice_model
    
    def get_voice_models(self) -> Dict[str, VoiceModel]:
        """Get available voice models."""
        return self.voice_models.copy()
    
    def synthesize_speech(self, 
                         text: str, 
                         model_name: str, 
                         language: str = 'en',
                         output_file: Optional[str] = None) -> Optional[str]:
        """
        Synthesize speech using a voice model.
        
        Args:
            text: Text to synthesize
            model_name: Name of voice model to use
            language: Language for synthesis
            output_file: Output file path
            
        Returns:
            Path to generated audio file
        """
        if model_name not in self.voice_models:
            self.logger.error(f"Voice model not found: {model_name}")
            return None
        
        voice_model = self.voice_models[model_name]
        return self.voice_cloner.synthesize_with_voice_model(
            text, voice_model, language, output_file
        )
    
    def _discover_voice_models(self):
        """Discover existing voice models."""
        models_dir = self.output_dir / "models"
        if not models_dir.exists():
            return
        
        for model_dir in models_dir.iterdir():
            if not model_dir.is_dir():
                continue
            
            metadata_file = model_dir / "model_metadata.json"
            if not metadata_file.exists():
                continue
            
            try:
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
                
                voice_model = VoiceModel(
                    model_path=str(model_dir),
                    language_support=metadata.get('language_support', ['en']),
                    quality_score=metadata.get('average_quality', 0.0),
                    sample_count=metadata.get('samples_used', 0),
                    model_size_mb=self.voice_cloner._calculate_model_size(model_dir)
                )
                
                model_name = metadata.get('model_name', model_dir.name)
                self.voice_models[model_name] = voice_model
                
                self.logger.info(f"Discovered voice model: {model_name}")
                
            except Exception as e:
                self.logger.warning(f"Failed to load voice model {model_dir.name}: {e}")
        
        self.logger.info(f"Discovered {len(self.voice_models)} voice models")
    
    def cleanup(self):
        """Clean up resources."""
        if self.voice_cloner:
            self.voice_cloner.cleanup()