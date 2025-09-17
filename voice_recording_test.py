#!/usr/bin/env python3
"""
Voice Recording and TTS Testing Script

This script allows you to:
1. Record voice samples for testing
2. Test the TTS engine with different parameters
3. Compare original recordings with TTS output
"""

import os
import time
import tempfile
from pathlib import Path
from typing import List, Dict, Any

from voice_reminder_system.audio.processor import AudioRecorder, AudioQualityValidator, AudioProcessor
from voice_reminder_system.audio.tts_engine import SpeechSynthesizer, VoiceParameters
from voice_reminder_system.models.data_models import VoiceModel


class VoiceRecordingTester:
    """Handles voice recording and TTS testing workflow."""
    
    def __init__(self):
        """Initialize the voice recording tester."""
        self.recorder = None
        self.synthesizer = None
        self.validator = AudioQualityValidator()
        self.processor = AudioProcessor()
        self.recordings_dir = Path("voice_samples")
        self.recordings_dir.mkdir(exist_ok=True)
        
        # Initialize components
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize audio recorder and TTS synthesizer."""
        try:
            self.recorder = AudioRecorder(sample_rate=22050, channels=1)
            print("✓ Audio recorder initialized")
        except ImportError as e:
            print(f"✗ Audio recorder initialization failed: {e}")
            print("  Please install PyAudio: pip install pyaudio")
            return False
        except Exception as e:
            print(f"✗ Audio recorder initialization failed: {e}")
            return False
        
        try:
            self.synthesizer = SpeechSynthesizer()
            print("✓ TTS synthesizer initialized")
        except Exception as e:
            print(f"✗ TTS synthesizer initialization failed: {e}")
            return False
        
        return True
    
    def show_available_devices(self):
        """Display available audio input devices."""
        if not self.recorder:
            print("✗ Audio recorder not available")
            return
        
        print("\nAvailable Audio Input Devices:")
        print("-" * 40)
        
        try:
            devices = self.recorder.get_input_devices()
            if not devices:
                print("No input devices found")
                return
            
            for device in devices:
                print(f"Device {device['index']}: {device['name']}")
                print(f"  Channels: {device['channels']}")
                print(f"  Sample Rate: {device['sample_rate']:.0f} Hz")
                print()
        except Exception as e:
            print(f"✗ Failed to get devices: {e}")
    
    def record_voice_sample(self, text: str, language: str = 'en', 
                           duration: float = 5.0, device_index: int = None) -> str:
        """
        Record a voice sample with the given text.
        
        Args:
            text: Text that should be spoken
            language: Language code
            duration: Recording duration in seconds
            device_index: Audio device index
            
        Returns:
            Path to recorded audio file
        """
        if not self.recorder:
            raise RuntimeError("Audio recorder not available")
        
        # Create filename
        timestamp = int(time.time())
        filename = f"voice_sample_{language}_{timestamp}.wav"
        file_path = self.recordings_dir / filename
        
        print(f"\nRecording voice sample...")
        print(f"Text to read: \"{text}\"")
        print(f"Language: {language.upper()}")
        print(f"Duration: {duration} seconds")
        print("\nGet ready to speak...")
        
        # Countdown
        for i in range(3, 0, -1):
            print(f"{i}...")
            time.sleep(1)
        
        print("🎤 RECORDING NOW - Please speak clearly!")
        
        try:
            success = self.recorder.record_to_file(
                str(file_path), 
                duration, 
                device_index
            )
            
            if success:
                print(f"✓ Recording saved: {file_path}")
                
                # Validate audio quality
                audio_data, sample_rate = self.processor.load_audio(str(file_path))
                metrics = self.validator.validate_audio(audio_data, sample_rate)
                
                print(f"\nAudio Quality Metrics:")
                print(f"  Duration: {metrics.duration:.2f}s")
                print(f"  Sample Rate: {metrics.sample_rate} Hz")
                print(f"  RMS Energy: {metrics.rms_energy:.4f}")
                print(f"  SNR Estimate: {metrics.snr_estimate:.1f} dB")
                print(f"  Silence Ratio: {metrics.silence_ratio:.2f}")
                print(f"  Quality Score: {metrics.quality_score:.2f}")
                print(f"  Acceptable: {'✓' if metrics.is_acceptable else '✗'}")
                
                if not metrics.is_acceptable:
                    print("\n⚠️  Audio quality may not be optimal for voice cloning")
                    print("   Consider recording again with:")
                    if metrics.duration < 3:
                        print("   - Longer duration (3-10 seconds recommended)")
                    if metrics.rms_energy < 0.01:
                        print("   - Speaking louder or closer to microphone")
                    if metrics.snr_estimate < 10:
                        print("   - Quieter environment to reduce background noise")
                    if metrics.silence_ratio > 0.3:
                        print("   - Speaking more continuously")
                
                return str(file_path)
            else:
                raise RuntimeError("Recording failed")
                
        except Exception as e:
            print(f"✗ Recording failed: {e}")
            raise
    
    def test_tts_with_parameters(self, text: str, language: str = 'en', 
                                voice_params: VoiceParameters = None) -> str:
        """
        Test TTS synthesis with given parameters.
        
        Args:
            text: Text to synthesize
            language: Language code
            voice_params: Voice parameters
            
        Returns:
            Path to generated audio file
        """
        if not self.synthesizer:
            raise RuntimeError("TTS synthesizer not available")
        
        if voice_params is None:
            voice_params = VoiceParameters()
        
        print(f"\nSynthesizing speech...")
        print(f"Text: \"{text}\"")
        print(f"Language: {language.upper()}")
        print(f"Parameters: Rate={voice_params.rate}, Volume={voice_params.volume}, Pitch={voice_params.pitch}")
        
        try:
            timestamp = int(time.time())
            filename = f"tts_output_{language}_{timestamp}.wav"
            output_path = self.recordings_dir / filename
            
            result_path = self.synthesizer.synthesize(
                text=text,
                language=language,
                voice_params=voice_params,
                output_file=str(output_path)
            )
            
            print(f"✓ TTS audio generated: {result_path}")
            
            # Validate generated audio
            if os.path.exists(result_path):
                file_size = os.path.getsize(result_path)
                print(f"  File size: {file_size} bytes")
                
                if file_size > 0:
                    audio_data, sample_rate = self.processor.load_audio(result_path)
                    duration = len(audio_data) / sample_rate
                    print(f"  Duration: {duration:.2f}s")
                else:
                    print("  ⚠️  Generated file is empty")
            
            return result_path
            
        except Exception as e:
            print(f"✗ TTS synthesis failed: {e}")
            raise
    
    def compare_voice_samples(self, original_path: str, tts_path: str):
        """
        Compare original recording with TTS output.
        
        Args:
            original_path: Path to original recording
            tts_path: Path to TTS generated audio
        """
        print(f"\nComparing voice samples...")
        print(f"Original: {original_path}")
        print(f"TTS: {tts_path}")
        
        try:
            # Load both audio files
            orig_audio, orig_sr = self.processor.load_audio(original_path)
            tts_audio, tts_sr = self.processor.load_audio(tts_path)
            
            # Calculate basic metrics
            orig_duration = len(orig_audio) / orig_sr
            tts_duration = len(tts_audio) / tts_sr
            orig_rms = float(np.sqrt(np.mean(orig_audio ** 2)))
            tts_rms = float(np.sqrt(np.mean(tts_audio ** 2)))
            
            print(f"\nComparison Results:")
            print(f"  Original Duration: {orig_duration:.2f}s")
            print(f"  TTS Duration: {tts_duration:.2f}s")
            print(f"  Duration Difference: {abs(orig_duration - tts_duration):.2f}s")
            print(f"  Original RMS Energy: {orig_rms:.4f}")
            print(f"  TTS RMS Energy: {tts_rms:.4f}")
            print(f"  Energy Ratio: {tts_rms/orig_rms:.2f}" if orig_rms > 0 else "  Energy Ratio: N/A")
            
        except Exception as e:
            print(f"✗ Comparison failed: {e}")
    
    def interactive_testing_session(self):
        """Run an interactive voice testing session."""
        print("=" * 60)
        print("Voice Recording and TTS Testing Session")
        print("=" * 60)
        
        if not self.recorder or not self.synthesizer:
            print("✗ Required components not available. Exiting.")
            return
        
        # Show available devices
        self.show_available_devices()
        
        # Get device selection
        device_index = None
        try:
            device_input = input("\nEnter device index (or press Enter for default): ").strip()
            if device_input:
                device_index = int(device_input)
        except ValueError:
            print("Invalid device index, using default")
        
        # Test phrases in different languages
        test_phrases = {
            'en': [
                "Hello, this is a test of the voice cloning system.",
                "Please take your morning medication now.",
                "It's time for your blood pressure medicine."
            ],
            'hi': [
                "नमस्ते, यह आवाज क्लोनिंग सिस्टम का परीक्षण है।",
                "कृपया अब अपनी सुबह की दवा लें।",
                "आपके ब्लड प्रेशर की दवा का समय हो गया है।"
            ],
            'mwr': [
                "नमस्कार, यो आवाज क्लोनिंग सिस्टम रो परीक्षण है।",
                "कृपया अब आपरी सुबह री दवा लो।",
                "आपरे ब्लड प्रेशर री दवा रो समय हो गयो है।"
            ]
        }
        
        # Test different voice parameters
        voice_parameter_sets = [
            VoiceParameters(rate=150, volume=0.8, pitch=0.0),  # Slow and quiet
            VoiceParameters(rate=200, volume=0.9, pitch=0.0),  # Normal
            VoiceParameters(rate=250, volume=1.0, pitch=0.0),  # Fast and loud
        ]
        
        recorded_samples = {}
        
        while True:
            print("\n" + "=" * 40)
            print("Testing Menu:")
            print("1. Record voice sample")
            print("2. Test TTS synthesis")
            print("3. Compare recordings")
            print("4. Test all languages")
            print("5. Test voice parameters")
            print("6. Show recordings")
            print("0. Exit")
            
            choice = input("\nEnter your choice (0-6): ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                # Record voice sample
                print("\nLanguages: en (English), hi (Hindi), mwr (Marwadi)")
                lang = input("Enter language (en/hi/mwr): ").strip().lower()
                if lang not in test_phrases:
                    lang = 'en'
                
                phrase_idx = 0
                if len(test_phrases[lang]) > 1:
                    print(f"\nAvailable phrases for {lang.upper()}:")
                    for i, phrase in enumerate(test_phrases[lang]):
                        print(f"{i+1}. {phrase}")
                    
                    try:
                        phrase_idx = int(input("Select phrase (1-3): ")) - 1
                        if phrase_idx < 0 or phrase_idx >= len(test_phrases[lang]):
                            phrase_idx = 0
                    except ValueError:
                        phrase_idx = 0
                
                text = test_phrases[lang][phrase_idx]
                
                try:
                    duration = float(input("Recording duration (5-10 seconds): ") or "5")
                    duration = max(3, min(15, duration))  # Clamp between 3-15 seconds
                except ValueError:
                    duration = 5.0
                
                try:
                    file_path = self.record_voice_sample(text, lang, duration, device_index)
                    recorded_samples[f"{lang}_{phrase_idx}"] = {
                        'path': file_path,
                        'text': text,
                        'language': lang
                    }
                except Exception as e:
                    print(f"Recording failed: {e}")
            
            elif choice == '2':
                # Test TTS synthesis
                print("\nLanguages: en (English), hi (Hindi), mwr (Marwadi)")
                lang = input("Enter language (en/hi/mwr): ").strip().lower()
                if lang not in test_phrases:
                    lang = 'en'
                
                text = input(f"Enter text to synthesize (or press Enter for default): ").strip()
                if not text:
                    text = test_phrases[lang][0]
                
                try:
                    self.test_tts_with_parameters(text, lang)
                except Exception as e:
                    print(f"TTS synthesis failed: {e}")
            
            elif choice == '3':
                # Compare recordings
                if not recorded_samples:
                    print("No recorded samples available. Record some samples first.")
                    continue
                
                print("\nAvailable recordings:")
                sample_keys = list(recorded_samples.keys())
                for i, key in enumerate(sample_keys):
                    sample = recorded_samples[key]
                    print(f"{i+1}. {key}: {sample['text'][:50]}...")
                
                try:
                    idx = int(input("Select recording to compare: ")) - 1
                    if 0 <= idx < len(sample_keys):
                        sample = recorded_samples[sample_keys[idx]]
                        
                        # Generate TTS for comparison
                        tts_path = self.test_tts_with_parameters(
                            sample['text'], 
                            sample['language']
                        )
                        
                        # Compare
                        self.compare_voice_samples(sample['path'], tts_path)
                    else:
                        print("Invalid selection")
                except (ValueError, IndexError):
                    print("Invalid selection")
            
            elif choice == '4':
                # Test all languages
                for lang in ['en', 'hi', 'mwr']:
                    print(f"\n--- Testing {lang.upper()} ---")
                    text = test_phrases[lang][0]
                    
                    try:
                        # Record sample
                        print(f"Recording {lang.upper()} sample...")
                        file_path = self.record_voice_sample(text, lang, 5.0, device_index)
                        
                        # Generate TTS
                        print(f"Generating {lang.upper()} TTS...")
                        tts_path = self.test_tts_with_parameters(text, lang)
                        
                        # Compare
                        self.compare_voice_samples(file_path, tts_path)
                        
                        recorded_samples[f"{lang}_auto"] = {
                            'path': file_path,
                            'text': text,
                            'language': lang
                        }
                        
                    except Exception as e:
                        print(f"Failed to test {lang}: {e}")
            
            elif choice == '5':
                # Test voice parameters
                text = input("Enter text for parameter testing: ").strip()
                if not text:
                    text = "This is a test of different voice parameters."
                
                for i, params in enumerate(voice_parameter_sets):
                    print(f"\n--- Parameter Set {i+1} ---")
                    try:
                        self.test_tts_with_parameters(text, 'en', params)
                    except Exception as e:
                        print(f"Parameter test {i+1} failed: {e}")
            
            elif choice == '6':
                # Show recordings
                if not recorded_samples:
                    print("No recordings available.")
                else:
                    print("\nRecorded Samples:")
                    for key, sample in recorded_samples.items():
                        print(f"  {key}: {sample['path']}")
                        print(f"    Text: {sample['text'][:50]}...")
                        print(f"    Language: {sample['language']}")
                        print()
            
            else:
                print("Invalid choice. Please try again.")
        
        print("\nTesting session completed!")
        print(f"Recordings saved in: {self.recordings_dir}")
        
        # Cleanup
        if self.synthesizer:
            self.synthesizer.cleanup()


def main():
    """Main function to run the voice recording test."""
    print("Voice Recording and TTS Testing Tool")
    print("=" * 40)
    
    try:
        tester = VoiceRecordingTester()
        tester.interactive_testing_session()
    except KeyboardInterrupt:
        print("\n\nTesting interrupted by user.")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
    
    print("\nGoodbye!")


if __name__ == "__main__":
    # Import numpy here to avoid issues if not available
    try:
        import numpy as np
    except ImportError:
        print("NumPy is required for audio processing. Please install it: pip install numpy")
        exit(1)
    
    main()