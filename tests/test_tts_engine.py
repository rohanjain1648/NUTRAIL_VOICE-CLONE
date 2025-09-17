"""
Unit tests for TTS engine functionality.
"""

import pytest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

from voice_reminder_system.audio.tts_engine import (
    TTSEngine,
    SpeechSynthesizer,
    VoiceParameters
)
from voice_reminder_system.models.data_models import VoiceModel


class TestVoiceParameters:
    """Test VoiceParameters dataclass."""
    
    def test_default_parameters(self):
        """Test default voice parameters."""
        params = VoiceParameters()
        assert params.rate == 200
        assert params.volume == 0.9
        assert params.pitch == 0.0
        assert params.voice_id is None
    
    def test_custom_parameters(self):
        """Test custom voice parameters."""
        params = VoiceParameters(
            rate=150,
            volume=0.8,
            pitch=10.0,
            voice_id="test_voice"
        )
        assert params.rate == 150
        assert params.volume == 0.8
        assert params.pitch == 10.0
        assert params.voice_id == "test_voice"
    
    def test_rate_validation(self):
        """Test rate validation."""
        # Valid rates
        VoiceParameters(rate=50)
        VoiceParameters(rate=200)
        VoiceParameters(rate=300)
        
        # Invalid rates
        with pytest.raises(ValueError, match="Rate must be between 50 and 300"):
            VoiceParameters(rate=49)
        
        with pytest.raises(ValueError, match="Rate must be between 50 and 300"):
            VoiceParameters(rate=301)
    
    def test_volume_validation(self):
        """Test volume validation."""
        # Valid volumes
        VoiceParameters(volume=0.0)
        VoiceParameters(volume=0.5)
        VoiceParameters(volume=1.0)
        
        # Invalid volumes
        with pytest.raises(ValueError, match="Volume must be between 0.0 and 1.0"):
            VoiceParameters(volume=-0.1)
        
        with pytest.raises(ValueError, match="Volume must be between 0.0 and 1.0"):
            VoiceParameters(volume=1.1)
    
    def test_pitch_validation(self):
        """Test pitch validation."""
        # Valid pitch values
        VoiceParameters(pitch=-50.0)
        VoiceParameters(pitch=0.0)
        VoiceParameters(pitch=50.0)
        
        # Invalid pitch values
        with pytest.raises(ValueError, match="Pitch must be between -50 and \\+50"):
            VoiceParameters(pitch=-51.0)
        
        with pytest.raises(ValueError, match="Pitch must be between -50 and \\+50"):
            VoiceParameters(pitch=51.0)


class TestTTSEngine:
    """Test TTSEngine class."""
    
    @pytest.fixture
    def mock_pyttsx3_engine(self):
        """Mock pyttsx3 engine."""
        mock_engine = Mock()
        mock_voice = Mock()
        mock_voice.id = "test_voice_1"
        mock_voice.name = "Test Voice 1"
        mock_voice.languages = ["en"]
        mock_voice.gender = "female"
        
        mock_engine.getProperty.return_value = [mock_voice]
        return mock_engine
    
    @pytest.fixture
    def tts_engine(self, mock_pyttsx3_engine):
        """Create TTS engine with mocked pyttsx3."""
        with patch('voice_reminder_system.audio.tts_engine.pyttsx3.init', return_value=mock_pyttsx3_engine):
            engine = TTSEngine()
            return engine
    
    def test_initialization_success(self, mock_pyttsx3_engine):
        """Test successful TTS engine initialization."""
        with patch('voice_reminder_system.audio.tts_engine.pyttsx3.init', return_value=mock_pyttsx3_engine):
            engine = TTSEngine()
            assert engine._engine is not None
            assert len(engine._available_voices) == 1
    
    def test_initialization_failure(self):
        """Test TTS engine initialization failure."""
        with patch('voice_reminder_system.audio.tts_engine.pyttsx3.init', side_effect=Exception("Init failed")):
            with pytest.raises(RuntimeError, match="TTS engine initialization failed"):
                TTSEngine()
    
    def test_get_available_voices(self, tts_engine):
        """Test getting available voices."""
        voices = tts_engine.get_available_voices()
        assert len(voices) == 1
        assert voices[0]['id'] == "test_voice_1"
        assert voices[0]['name'] == "Test Voice 1"
        assert voices[0]['languages'] == ["en"]
    
    def test_get_best_voice_for_language(self, tts_engine):
        """Test getting best voice for language."""
        # Test English
        voice_id = tts_engine.get_best_voice_for_language('en')
        assert voice_id == "test_voice_1"
        
        # Test Hindi (should fallback to first available)
        voice_id = tts_engine.get_best_voice_for_language('hi')
        assert voice_id == "test_voice_1"
    
    def test_get_best_voice_no_voices(self):
        """Test getting best voice when no voices available."""
        with patch('voice_reminder_system.audio.tts_engine.pyttsx3.init') as mock_init:
            mock_engine = Mock()
            mock_engine.getProperty.return_value = []
            mock_init.return_value = mock_engine
            
            engine = TTSEngine()
            voice_id = engine.get_best_voice_for_language('en')
            assert voice_id is None
    
    def test_synthesize_speech_success(self, tts_engine):
        """Test successful speech synthesis."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, "test_output.wav")
            
            # Mock file creation
            def mock_save_to_file(text, filename):
                Path(filename).touch()
            
            tts_engine._engine.save_to_file = mock_save_to_file
            
            result = tts_engine.synthesize_speech(
                text="Hello world",
                language="en",
                output_file=output_file
            )
            
            assert result == output_file
            assert os.path.exists(output_file)
    
    def test_synthesize_speech_empty_text(self, tts_engine):
        """Test speech synthesis with empty text."""
        with pytest.raises(ValueError, match="Text cannot be empty"):
            tts_engine.synthesize_speech("")
    
    def test_synthesize_speech_no_engine(self):
        """Test speech synthesis without initialized engine."""
        engine = TTSEngine.__new__(TTSEngine)  # Create without calling __init__
        engine._engine = None
        
        with pytest.raises(RuntimeError, match="TTS engine not initialized"):
            engine.synthesize_speech("Hello world")
    
    def test_synthesize_speech_with_parameters(self, tts_engine):
        """Test speech synthesis with custom parameters."""
        params = VoiceParameters(rate=150, volume=0.8, voice_id="test_voice_1")
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, "test_output.wav")
            
            # Mock file creation
            def mock_save_to_file(text, filename):
                Path(filename).touch()
            
            tts_engine._engine.save_to_file = mock_save_to_file
            
            result = tts_engine.synthesize_speech(
                text="Hello world",
                language="en",
                voice_params=params,
                output_file=output_file
            )
            
            # Verify engine properties were set
            tts_engine._engine.setProperty.assert_any_call('rate', 150)
            tts_engine._engine.setProperty.assert_any_call('volume', 0.8)
            tts_engine._engine.setProperty.assert_any_call('voice', 'test_voice_1')
    
    def test_synthesize_speech_file_not_created(self, tts_engine):
        """Test speech synthesis when file is not created."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, "test_output.wav")
            
            # Don't create the file to simulate failure
            tts_engine._engine.save_to_file = Mock()
            
            with pytest.raises(RuntimeError, match="Audio file was not generated"):
                tts_engine.synthesize_speech(
                    text="Hello world",
                    output_file=output_file
                )
    
    def test_test_voice_synthesis_success(self, tts_engine):
        """Test voice synthesis testing - success case."""
        with patch.object(tts_engine, 'synthesize_speech') as mock_synth:
            mock_synth.return_value = "/tmp/test.wav"
            
            with patch('os.path.exists', return_value=True), \
                 patch('os.path.getsize', return_value=1000), \
                 patch('os.remove'):
                
                result = tts_engine.test_voice_synthesis('en')
                assert result is True
    
    def test_test_voice_synthesis_failure(self, tts_engine):
        """Test voice synthesis testing - failure case."""
        with patch.object(tts_engine, 'synthesize_speech', side_effect=Exception("Synthesis failed")):
            result = tts_engine.test_voice_synthesis('en')
            assert result is False
    
    def test_create_voice_model(self, tts_engine):
        """Test creating voice model."""
        params = VoiceParameters(voice_id="test_voice")
        
        with patch.object(tts_engine, 'test_voice_synthesis', return_value=True):
            model = tts_engine.create_voice_model(params, 'en')
            
            assert isinstance(model, VoiceModel)
            assert model.model_path == "pyttsx3_voice_test_voice"
            assert model.language_support == ['en']
            assert model.quality_score == 0.7
            assert model.sample_count == 0
            assert model.model_size_mb == 0.0
    
    def test_cleanup(self, tts_engine):
        """Test engine cleanup."""
        # Store reference to engine before cleanup
        engine_mock = tts_engine._engine
        tts_engine.cleanup()
        engine_mock.stop.assert_called_once()
        assert tts_engine._engine is None


class TestSpeechSynthesizer:
    """Test SpeechSynthesizer class."""
    
    @pytest.fixture
    def mock_tts_engine(self):
        """Mock TTS engine."""
        return Mock(spec=TTSEngine)
    
    @pytest.fixture
    def synthesizer(self, mock_tts_engine):
        """Create speech synthesizer with mocked TTS engine."""
        with patch('voice_reminder_system.audio.tts_engine.TTSEngine', return_value=mock_tts_engine):
            return SpeechSynthesizer()
    
    def test_synthesize_basic(self, synthesizer, mock_tts_engine):
        """Test basic speech synthesis."""
        mock_tts_engine.synthesize_speech.return_value = "/tmp/output.wav"
        
        result = synthesizer.synthesize("Hello world")
        
        mock_tts_engine.synthesize_speech.assert_called_once()
        args, kwargs = mock_tts_engine.synthesize_speech.call_args
        assert kwargs['text'] == "Hello world"
        assert kwargs['language'] == 'en'
        assert result == "/tmp/output.wav"
    
    def test_synthesize_with_voice_model(self, synthesizer, mock_tts_engine):
        """Test synthesis with voice model."""
        mock_tts_engine.synthesize_speech.return_value = "/tmp/output.wav"
        
        voice_model = VoiceModel(
            model_path="pyttsx3_voice_custom_voice",
            language_support=['en']
        )
        
        result = synthesizer.synthesize(
            text="Hello world",
            voice_model=voice_model
        )
        
        # Should extract voice_id from model_path
        args, kwargs = mock_tts_engine.synthesize_speech.call_args
        assert kwargs['voice_params'].voice_id == "custom_voice"
    
    def test_synthesize_with_parameters(self, synthesizer, mock_tts_engine):
        """Test synthesis with custom parameters."""
        mock_tts_engine.synthesize_speech.return_value = "/tmp/output.wav"
        
        params = VoiceParameters(rate=150, volume=0.8)
        
        result = synthesizer.synthesize(
            text="Hello world",
            language="hi",
            voice_params=params,
            output_file="/custom/path.wav"
        )
        
        args, kwargs = mock_tts_engine.synthesize_speech.call_args
        assert kwargs['text'] == "Hello world"
        assert kwargs['language'] == "hi"
        assert kwargs['voice_params'] == params
        assert kwargs['output_file'] == "/custom/path.wav"
    
    def test_get_available_voices(self, synthesizer, mock_tts_engine):
        """Test getting available voices."""
        mock_voices = [{'id': 'voice1', 'name': 'Voice 1'}]
        mock_tts_engine.get_available_voices.return_value = mock_voices
        
        result = synthesizer.get_available_voices()
        
        assert result == mock_voices
        mock_tts_engine.get_available_voices.assert_called_once()
    
    def test_test_synthesis(self, synthesizer, mock_tts_engine):
        """Test synthesis testing."""
        mock_tts_engine.test_voice_synthesis.return_value = True
        
        result = synthesizer.test_synthesis('en')
        
        assert result is True
        mock_tts_engine.test_voice_synthesis.assert_called_once_with('en')
    
    def test_create_voice_model(self, synthesizer, mock_tts_engine):
        """Test creating voice model."""
        params = VoiceParameters(voice_id="test_voice")
        mock_model = VoiceModel(model_path="test", language_support=['en'])
        mock_tts_engine.create_voice_model.return_value = mock_model
        
        result = synthesizer.create_voice_model(params, 'en')
        
        assert result == mock_model
        mock_tts_engine.create_voice_model.assert_called_once_with(params, 'en')
    
    def test_cleanup(self, synthesizer, mock_tts_engine):
        """Test synthesizer cleanup."""
        synthesizer.cleanup()
        mock_tts_engine.cleanup.assert_called_once()


class TestIntegration:
    """Integration tests for TTS functionality."""
    
    @pytest.mark.integration
    def test_end_to_end_synthesis(self):
        """Test end-to-end speech synthesis (requires pyttsx3)."""
        try:
            import pyttsx3
        except ImportError:
            pytest.skip("pyttsx3 not available for integration test")
        
        # This test would run with actual pyttsx3 if available
        synthesizer = SpeechSynthesizer()
        
        # Test basic functionality
        voices = synthesizer.get_available_voices()
        assert isinstance(voices, list)
        
        # Test synthesis capability
        test_result = synthesizer.test_synthesis('en')
        assert isinstance(test_result, bool)
        
        synthesizer.cleanup()
    
    def test_multilingual_text_handling(self):
        """Test handling of multilingual text."""
        with patch('voice_reminder_system.audio.tts_engine.pyttsx3.init'):
            synthesizer = SpeechSynthesizer()
            
            # Test different languages
            test_texts = {
                'en': "Take your medicine now.",
                'hi': "अब अपनी दवा लें।",
                'mwr': "अब आपरी दवा लो।"
            }
            
            for lang, text in test_texts.items():
                # Should not raise exceptions
                try:
                    with patch.object(synthesizer.tts_engine, 'synthesize_speech', return_value="/tmp/test.wav"):
                        result = synthesizer.synthesize(text, language=lang)
                        assert result == "/tmp/test.wav"
                except Exception as e:
                    pytest.fail(f"Failed to handle {lang} text: {e}")


if __name__ == "__main__":
    pytest.main([__file__])