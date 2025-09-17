"""
Text-to-Speech engine with voice modification capabilities.
Provides a fallback TTS solution using pyttsx3 with voice parameter customization.
"""

import pyttsx3
import tempfile
import os
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from pathlib import Path
import logging

from ..models.data_models import VoiceModel


@dataclass
class VoiceParameters:
    """Parameters for voice modification."""
    rate: int = 200  # Words per minute (50-300)
    volume: float = 0.9  # Volume level (0.0-1.0)
    pitch: float = 0.0  # Pitch adjustment (-50 to +50)
    voice_id: Optional[str] = None  # System voice ID
    
    def __post_init__(self):
        """Validate voice parameters."""
        self._validate_rate()
        self._validate_volume()
        self._validate_pitch()
    
    def _validate_rate(self):
        """Validate speech rate."""
        if not 50 <= self.rate <= 300:
            raise ValueError("Rate must be between 50 and 300 words per minute")
    
    def _validate_volume(self):
        """Validate volume level."""
        if not 0.0 <= self.volume <= 1.0:
            raise ValueError("Volume must be between 0.0 and 1.0")
    
    def _validate_pitch(self):
        """Validate pitch adjustment."""
        if not -50.0 <= self.pitch <= 50.0:
            raise ValueError("Pitch must be between -50 and +50")


class TTSEngine:
    """
    Text-to-Speech engine using pyttsx3 with voice modification capabilities.
    Serves as a fallback option for voice synthesis.
    """
    
    def __init__(self):
        """Initialize the TTS engine."""
        self.logger = logging.getLogger(__name__)
        self._engine = None
        self._available_voices = []
        self._initialize_engine()
    
    def _initialize_engine(self):
        """Initialize the pyttsx3 engine and discover available voices."""
        try:
            self._engine = pyttsx3.init()
            self._discover_voices()
            self.logger.info("TTS engine initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize TTS engine: {e}")
            raise RuntimeError(f"TTS engine initialization failed: {e}")
    
    def _discover_voices(self):
        """Discover available system voices."""
        if not self._engine:
            return
        
        try:
            voices = self._engine.getProperty('voices')
            self._available_voices = []
            
            for voice in voices or []:
                voice_info = {
                    'id': voice.id,
                    'name': voice.name,
                    'languages': getattr(voice, 'languages', []),
                    'gender': getattr(voice, 'gender', 'unknown')
                }
                self._available_voices.append(voice_info)
                self.logger.debug(f"Found voice: {voice_info}")
            
            self.logger.info(f"Discovered {len(self._available_voices)} system voices")
        except Exception as e:
            self.logger.warning(f"Failed to discover voices: {e}")
            self._available_voices = []
    
    def get_available_voices(self) -> List[Dict[str, Any]]:
        """Get list of available system voices."""
        return self._available_voices.copy()
    
    def get_best_voice_for_language(self, language: str) -> Optional[str]:
        """
        Get the best available voice for a specific language.
        
        Args:
            language: Language code ('en', 'hi', 'mwr')
            
        Returns:
            Voice ID if found, None otherwise
        """
        # Language mapping for voice selection
        language_keywords = {
            'en': ['english', 'en', 'us', 'uk', 'au'],
            'hi': ['hindi', 'hi', 'india', 'indian'],
            'mwr': ['hindi', 'hi', 'india', 'indian']  # Fallback to Hindi for Marwadi
        }
        
        keywords = language_keywords.get(language, ['english'])
        
        # Look for voices that match language keywords
        for voice in self._available_voices:
            voice_name_lower = voice['name'].lower()
            voice_langs = [lang.lower() for lang in voice.get('languages', [])]
            
            # Check if any keyword matches voice name or languages
            for keyword in keywords:
                if keyword in voice_name_lower or any(keyword in lang for lang in voice_langs):
                    return voice['id']
        
        # Return first available voice as fallback
        if self._available_voices:
            return self._available_voices[0]['id']
        
        return None
    
    def synthesize_speech(self, 
                         text: str, 
                         language: str = 'en',
                         voice_params: Optional[VoiceParameters] = None,
                         output_file: Optional[str] = None) -> str:
        """
        Synthesize speech from text with voice parameters.
        
        Args:
            text: Text to synthesize
            language: Language code ('en', 'hi', 'mwr')
            voice_params: Voice modification parameters
            output_file: Output file path (if None, creates temporary file)
            
        Returns:
            Path to generated audio file
            
        Raises:
            RuntimeError: If synthesis fails
        """
        if not self._engine:
            raise RuntimeError("TTS engine not initialized")
        
        if not text.strip():
            raise ValueError("Text cannot be empty")
        
        # Use default parameters if none provided
        if voice_params is None:
            voice_params = VoiceParameters()
        
        # Create output file path
        if output_file is None:
            temp_dir = tempfile.gettempdir()
            output_file = os.path.join(temp_dir, f"tts_output_{os.getpid()}.wav")
        
        try:
            # Configure voice parameters
            self._configure_voice_parameters(voice_params, language)
            
            # Generate speech
            self._engine.save_to_file(text, output_file)
            self._engine.runAndWait()
            
            # Verify file was created
            if not os.path.exists(output_file):
                raise RuntimeError("Audio file was not generated")
            
            self.logger.info(f"Speech synthesized successfully: {output_file}")
            return output_file
            
        except Exception as e:
            self.logger.error(f"Speech synthesis failed: {e}")
            # Clean up partial file if it exists
            if output_file and os.path.exists(output_file):
                try:
                    os.remove(output_file)
                except:
                    pass
            raise RuntimeError(f"Speech synthesis failed: {e}")
    
    def _configure_voice_parameters(self, voice_params: VoiceParameters, language: str):
        """Configure the TTS engine with voice parameters."""
        try:
            # Set speech rate
            self._engine.setProperty('rate', voice_params.rate)
            
            # Set volume
            self._engine.setProperty('volume', voice_params.volume)
            
            # Set voice (language-specific or user-specified)
            voice_id = voice_params.voice_id
            if not voice_id:
                voice_id = self.get_best_voice_for_language(language)
            
            if voice_id:
                self._engine.setProperty('voice', voice_id)
                self.logger.debug(f"Set voice to: {voice_id}")
            
            # Note: pyttsx3 doesn't directly support pitch modification
            # Pitch adjustment would require additional audio processing
            if voice_params.pitch != 0.0:
                self.logger.warning("Pitch modification not supported in basic TTS mode")
            
        except Exception as e:
            self.logger.warning(f"Failed to configure voice parameters: {e}")
    
    def test_voice_synthesis(self, language: str = 'en') -> bool:
        """
        Test voice synthesis with a sample phrase.
        
        Args:
            language: Language to test
            
        Returns:
            True if test successful, False otherwise
        """
        test_phrases = {
            'en': "This is a test of the voice synthesis system.",
            'hi': "यह आवाज संश्लेषण प्रणाली का परीक्षण है।",
            'mwr': "यो आवाज संश्लेषण प्रणाली रो परीक्षण है।"
        }
        
        test_text = test_phrases.get(language, test_phrases['en'])
        
        try:
            output_file = self.synthesize_speech(test_text, language)
            
            # Verify file exists and has content
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                # Clean up test file
                try:
                    os.remove(output_file)
                except:
                    pass
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Voice synthesis test failed: {e}")
            return False
    
    def create_voice_model(self, voice_params: VoiceParameters, language: str) -> VoiceModel:
        """
        Create a VoiceModel from voice parameters for compatibility.
        
        Args:
            voice_params: Voice parameters
            language: Primary language
            
        Returns:
            VoiceModel instance
        """
        # Create a simple voice model representation
        model_path = f"pyttsx3_voice_{voice_params.voice_id or 'default'}"
        
        # Test voice quality
        quality_score = 0.7 if self.test_voice_synthesis(language) else 0.3
        
        return VoiceModel(
            model_path=model_path,
            language_support=[language],
            quality_score=quality_score,
            sample_count=0,  # No samples needed for pyttsx3
            model_size_mb=0.0  # No model file for pyttsx3
        )
    
    def cleanup(self):
        """Clean up TTS engine resources."""
        if self._engine:
            try:
                self._engine.stop()
            except:
                pass
            self._engine = None
        if hasattr(self, 'logger'):
            self.logger.info("TTS engine cleaned up")
    
    def __del__(self):
        """Destructor to ensure cleanup."""
        try:
            self.cleanup()
        except:
            pass


class SpeechSynthesizer:
    """
    High-level speech synthesis interface that accepts text and voice parameters.
    Provides a unified interface for different TTS backends.
    """
    
    def __init__(self):
        """Initialize the speech synthesizer."""
        self.logger = logging.getLogger(__name__)
        self.tts_engine = TTSEngine()
    
    def synthesize(self, 
                  text: str,
                  language: str = 'en',
                  voice_model: Optional[VoiceModel] = None,
                  voice_params: Optional[VoiceParameters] = None,
                  output_file: Optional[str] = None) -> str:
        """
        Synthesize speech from text using specified parameters.
        
        Args:
            text: Text to synthesize
            language: Language code
            voice_model: Voice model (optional, for compatibility)
            voice_params: Voice parameters
            output_file: Output file path
            
        Returns:
            Path to generated audio file
        """
        # Use default parameters if none provided
        if voice_params is None:
            voice_params = VoiceParameters()
        
        # If voice_model is provided, try to extract voice_id
        if voice_model and not voice_params.voice_id:
            # Extract voice ID from model path if it's a pyttsx3 model
            if voice_model.model_path.startswith('pyttsx3_voice_'):
                extracted_id = voice_model.model_path.replace('pyttsx3_voice_', '')
                if extracted_id != 'default':
                    voice_params.voice_id = extracted_id
        
        return self.tts_engine.synthesize_speech(
            text=text,
            language=language,
            voice_params=voice_params,
            output_file=output_file
        )
    
    def get_available_voices(self) -> List[Dict[str, Any]]:
        """Get available voices."""
        return self.tts_engine.get_available_voices()
    
    def test_synthesis(self, language: str = 'en') -> bool:
        """Test speech synthesis."""
        return self.tts_engine.test_voice_synthesis(language)
    
    def create_voice_model(self, voice_params: VoiceParameters, language: str) -> VoiceModel:
        """Create a voice model."""
        return self.tts_engine.create_voice_model(voice_params, language)
    
    def cleanup(self):
        """Clean up resources."""
        if self.tts_engine:
            self.tts_engine.cleanup()