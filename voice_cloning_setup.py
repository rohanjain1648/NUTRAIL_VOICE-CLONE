#!/usr/bin/env python3
"""
Voice Cloning Setup Script

This script helps you record voice samples and create a personalized voice model
for medication reminders. Your grandma will hear your actual voice!
"""

import os
import time
import sys
from pathlib import Path
from typing import List, Dict, Any

try:
    from voice_reminder_system.audio.voice_cloning import VoiceCloneManager, VoiceCloneConfig
    from voice_reminder_system.audio.processor import AudioRecorder, AudioQualityValidator
except ImportError as e:
    print(f"Error importing voice cloning modules: {e}")
    print("Please make sure all dependencies are installed.")
    sys.exit(1)


class VoiceCloningSetup:
    """Interactive voice cloning setup assistant."""
    
    def __init__(self):
        """Initialize the setup assistant."""
        self.voice_manager = None
        self.recorder = None
        self.output_dir = Path("my_voice_model")
        self.output_dir.mkdir(exist_ok=True)
        
        # Medication reminder phrases for different languages
        self.reminder_phrases = {
            'en': [
                "Good morning, Grandma! It's time to take your blood pressure medication.",
                "Don't forget to take your heart medicine with breakfast.",
                "Time for your evening pills. Please take them with water.",
                "Your diabetes medication is due now. Take it after your meal.",
                "Remember to take your vitamin supplements today.",
                "It's medication time! Please take your prescribed pills.",
                "Good evening! Time for your nighttime medication.",
                "Your morning dose is ready. Please take it now."
            ],
            'hi': [
                "सुप्रभात दादी जी! आपके ब्लड प्रेशर की दवा का समय हो गया है।",
                "नाश्ते के साथ अपनी हृदय की दवा लेना न भूलें।",
                "शाम की गोलियों का समय है। कृपया इन्हें पानी के साथ लें।",
                "आपकी डायबिटीज की दवा अब लेनी है। खाने के बाद लें।",
                "आज अपने विटामिन सप्लीमेंट लेना याद रखें।",
                "दवा का समय हो गया! कृपया अपनी निर्धारित गोलियां लें।",
                "शुभ संध्या! रात की दवा का समय है।",
                "आपकी सुबह की खुराक तैयार है। कृपया अब लें।"
            ],
            'mwr': [
                "सुप्रभात दादी जी! आपरे ब्लड प्रेशर री दवा रो समय हो गयो है।",
                "नाश्ते रे साथ आपरी हृदय री दवा लेणो न भूलो।",
                "सांझ री गोलियां रो समय है। कृपया इन्हें पाणी रे साथ लो।",
                "आपरी डायबिटीज री दवा अब लेणी है। खाणे रे बाद लो।",
                "आज आपरे विटामिन सप्लीमेंट लेणो याद राखो।",
                "दवा रो समय हो गयो! कृपया आपरी निर्धारित गोलियां लो।",
                "शुभ संध्या! रात री दवा रो समय है।",
                "आपरी सुबह री खुराक तैयार है। कृपया अब लो।"
            ]
        }
        
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize voice cloning and recording components."""
        print("🎤 Initializing Voice Cloning System...")
        
        try:
            # Initialize voice cloning manager
            self.voice_manager = VoiceCloneManager(str(self.output_dir))
            
            if not self.voice_manager.is_available():
                print("⚠️  Advanced voice cloning (Coqui TTS) is not available.")
                print("   You can still record samples, but voice cloning will be limited.")
                print("   To enable full voice cloning, install: pip install TTS")
            else:
                print("✅ Advanced voice cloning is available!")
            
        except Exception as e:
            print(f"❌ Failed to initialize voice cloning: {e}")
            return False
        
        try:
            # Initialize audio recorder
            self.recorder = AudioRecorder(sample_rate=22050, channels=1)
            print("✅ Audio recorder initialized")
        except Exception as e:
            print(f"❌ Failed to initialize audio recorder: {e}")
            print("   Voice recording will not be available.")
            print("   Please install PyAudio: pip install pyaudio")
            return False
        
        return True
    
    def show_welcome_message(self):
        """Show welcome message and instructions."""
        print("\n" + "=" * 60)
        print("🎙️  VOICE CLONING SETUP FOR GRANDMA'S REMINDERS")
        print("=" * 60)
        print()
        print("This tool will help you create a personalized voice model")
        print("so your grandma can hear YOUR voice in her medication reminders!")
        print()
        print("📋 What we'll do:")
        print("   1. Record your voice saying medication reminders")
        print("   2. Create a voice model from your recordings")
        print("   3. Test the voice model")
        print("   4. Generate sample reminders in your voice")
        print()
        print("🎯 Tips for best results:")
        print("   • Speak clearly and naturally")
        print("   • Record in a quiet environment")
        print("   • Use a consistent tone (caring, gentle)")
        print("   • Each recording should be 5-10 seconds")
        print("   • We need at least 3-5 good recordings")
        print()
    
    def show_system_status(self):
        """Show current system status."""
        if not self.voice_manager:
            print("❌ Voice cloning system not available")
            return
        
        status = self.voice_manager.get_status()
        
        print("\n📊 System Status:")
        print(f"   Voice Cloning Available: {'✅' if status['available'] else '❌'}")
        print(f"   Voice Samples Recorded: {status['voice_samples']}")
        print(f"   Voice Models Created: {status['voice_models']}")
        print(f"   Ready for Training: {'✅' if status['ready_for_training'] else '❌'}")
        print(f"   Supported Languages: {', '.join(status['supported_languages'])}")
        
        if status['voice_samples'] > 0:
            samples = self.voice_manager.get_voice_samples()
            print(f"\n📝 Recorded Samples:")
            for i, sample in enumerate(samples):
                print(f"   {i+1}. {sample.text[:50]}... ({sample.language}, {sample.duration:.1f}s)")
    
    def show_available_devices(self):
        """Show available audio input devices."""
        if not self.recorder:
            print("❌ Audio recorder not available")
            return
        
        print("\n🎤 Available Audio Input Devices:")
        print("-" * 40)
        
        try:
            devices = self.recorder.get_input_devices()
            if not devices:
                print("No input devices found")
                return
            
            for device in devices:
                print(f"Device {device['index']}: {device['name']}")
                print(f"   Channels: {device['channels']}")
                print(f"   Sample Rate: {device['sample_rate']:.0f} Hz")
                print()
        except Exception as e:
            print(f"❌ Failed to get devices: {e}")
    
    def record_voice_samples_interactive(self):
        """Interactive voice sample recording."""
        if not self.recorder or not self.voice_manager:
            print("❌ Recording not available")
            return
        
        print("\n🎙️  VOICE SAMPLE RECORDING")
        print("=" * 40)
        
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
        
        # Language selection
        print("\nSelect language for recording:")
        print("1. English (en)")
        print("2. Hindi (hi)")
        print("3. Marwadi (mwr)")
        
        lang_choice = input("Enter choice (1-3): ").strip()
        language_map = {'1': 'en', '2': 'hi', '3': 'mwr'}
        language = language_map.get(lang_choice, 'en')
        
        phrases = self.reminder_phrases[language]
        
        print(f"\n📝 Recording in {language.upper()}")
        print(f"We have {len(phrases)} phrases for you to record.")
        print("You can record as many or as few as you like (minimum 3 recommended).")
        
        recorded_count = 0
        
        for i, phrase in enumerate(phrases):
            print(f"\n--- Phrase {i+1}/{len(phrases)} ---")
            print(f"Text: \"{phrase}\"")
            
            choice = input("\nRecord this phrase? (y/n/q to quit): ").strip().lower()
            
            if choice == 'q':
                break
            elif choice != 'y':
                continue
            
            try:
                print("\nGet ready to record...")
                print("Speak clearly and naturally, as if talking to your grandma.")
                
                # Countdown
                for j in range(3, 0, -1):
                    print(f"{j}...")
                    time.sleep(1)
                
                print("🎤 RECORDING NOW - Please speak!")
                print(f"Say: \"{phrase}\"")
                
                # Record for 8 seconds (good length for these phrases)
                duration = 8.0
                timestamp = int(time.time())
                filename = f"voice_sample_{language}_{i+1}_{timestamp}.wav"
                file_path = self.output_dir / "recordings" / filename
                file_path.parent.mkdir(exist_ok=True)
                
                success = self.recorder.record_to_file(str(file_path), duration, device_index)
                
                if success:
                    print(f"✅ Recording saved: {file_path}")
                    
                    # Add to voice manager
                    added = self.voice_manager.add_voice_sample(str(file_path), phrase, language)
                    
                    if added:
                        recorded_count += 1
                        print(f"✅ Sample added to voice model ({recorded_count} total)")
                    else:
                        print("⚠️  Sample quality may not be optimal, but it's saved")
                        
                        # Ask if they want to re-record
                        retry = input("Re-record this phrase? (y/n): ").strip().lower()
                        if retry == 'y':
                            continue
                else:
                    print("❌ Recording failed")
                
            except Exception as e:
                print(f"❌ Recording error: {e}")
            
            # Show progress
            status = self.voice_manager.get_status()
            if status['ready_for_training']:
                print(f"🎯 Great! You have enough samples to create a voice model.")
            else:
                needed = status['sample_requirements']['min_samples'] - status['voice_samples']
                print(f"📊 Need {needed} more samples for voice model creation.")
        
        print(f"\n🎉 Recording session complete!")
        print(f"   Total samples recorded: {recorded_count}")
        
        # Show final status
        self.show_system_status()
    
    def create_voice_model_interactive(self):
        """Interactive voice model creation."""
        if not self.voice_manager:
            print("❌ Voice cloning not available")
            return
        
        status = self.voice_manager.get_status()
        
        if not status['ready_for_training']:
            print("❌ Not enough voice samples for training")
            print(f"   Need at least {status['sample_requirements']['min_samples']} samples")
            print(f"   Currently have: {status['voice_samples']}")
            return
        
        print("\n🤖 VOICE MODEL CREATION")
        print("=" * 40)
        
        # Get model name
        default_name = "my_voice_for_grandma"
        model_name = input(f"Enter voice model name (default: {default_name}): ").strip()
        if not model_name:
            model_name = default_name
        
        # Get primary language
        samples = self.voice_manager.get_voice_samples()
        languages = list(set(sample.language for sample in samples))
        
        if len(languages) == 1:
            language = languages[0]
            print(f"Using language: {language}")
        else:
            print(f"Available languages: {', '.join(languages)}")
            language = input("Enter primary language (en/hi/mwr): ").strip()
            if language not in languages:
                language = languages[0]
        
        print(f"\n🔄 Creating voice model '{model_name}' for {language}...")
        print("This may take a moment...")
        
        try:
            voice_model = self.voice_manager.create_voice_model(model_name, language)
            
            if voice_model:
                print(f"✅ Voice model created successfully!")
                print(f"   Model: {model_name}")
                print(f"   Language: {language}")
                print(f"   Quality Score: {voice_model.quality_score:.2f}")
                print(f"   Samples Used: {voice_model.sample_count}")
                print(f"   Model Size: {voice_model.model_size_mb:.1f} MB")
                
                return model_name
            else:
                print("❌ Failed to create voice model")
                return None
                
        except Exception as e:
            print(f"❌ Voice model creation failed: {e}")
            return None
    
    def test_voice_model_interactive(self):
        """Interactive voice model testing."""
        if not self.voice_manager:
            print("❌ Voice cloning not available")
            return
        
        models = self.voice_manager.get_voice_models()
        
        if not models:
            print("❌ No voice models available")
            print("   Create a voice model first")
            return
        
        print("\n🔊 VOICE MODEL TESTING")
        print("=" * 40)
        
        # Select model
        if len(models) == 1:
            model_name = list(models.keys())[0]
            print(f"Using model: {model_name}")
        else:
            print("Available models:")
            model_list = list(models.keys())
            for i, name in enumerate(model_list):
                print(f"   {i+1}. {name}")
            
            try:
                choice = int(input("Select model (1-{}): ".format(len(model_list))))
                model_name = model_list[choice - 1]
            except (ValueError, IndexError):
                model_name = model_list[0]
        
        # Test with sample phrases
        print(f"\n🎯 Testing voice model: {model_name}")
        
        test_phrases = {
            'en': [
                "Hello Grandma, this is a test of my cloned voice.",
                "Good morning! Time to take your medication.",
                "Don't forget your evening pills, Grandma."
            ],
            'hi': [
                "नमस्ते दादी जी, यह मेरी क्लोन की गई आवाज का परीक्षण है।",
                "सुप्रभात! दवा लेने का समय हो गया है।",
                "शाम की गोलियां लेना न भूलें, दादी जी।"
            ],
            'mwr': [
                "नमस्कार दादी जी, यो मेरी क्लोन री गई आवाज रो परीक्षण है।",
                "सुप्रभात! दवा लेणे रो समय हो गयो है।",
                "सांझ री गोलियां लेणो न भूलो, दादी जी।"
            ]
        }
        
        # Language selection
        print("\nSelect language for testing:")
        print("1. English (en)")
        print("2. Hindi (hi)")
        print("3. Marwadi (mwr)")
        
        lang_choice = input("Enter choice (1-3): ").strip()
        language_map = {'1': 'en', '2': 'hi', '3': 'mwr'}
        language = language_map.get(lang_choice, 'en')
        
        phrases = test_phrases[language]
        
        for i, phrase in enumerate(phrases):
            print(f"\n--- Test {i+1} ---")
            print(f"Text: \"{phrase}\"")
            
            try:
                timestamp = int(time.time())
                output_file = self.output_dir / f"test_output_{i+1}_{timestamp}.wav"
                
                result = self.voice_manager.synthesize_speech(
                    phrase, model_name, language, str(output_file)
                )
                
                if result:
                    print(f"✅ Generated: {result}")
                    file_size = os.path.getsize(result) if os.path.exists(result) else 0
                    print(f"   File size: {file_size} bytes")
                    
                    if file_size > 0:
                        print("   🎵 Audio file ready for playback!")
                    else:
                        print("   ⚠️  Audio file is empty")
                else:
                    print("❌ Failed to generate audio")
                    
            except Exception as e:
                print(f"❌ Test failed: {e}")
        
        print(f"\n🎉 Voice model testing complete!")
        print(f"Check the generated audio files in: {self.output_dir}")
    
    def generate_medication_reminders(self):
        """Generate complete set of medication reminders."""
        if not self.voice_manager:
            print("❌ Voice cloning not available")
            return
        
        models = self.voice_manager.get_voice_models()
        
        if not models:
            print("❌ No voice models available")
            return
        
        print("\n💊 MEDICATION REMINDER GENERATION")
        print("=" * 40)
        
        # Select model
        model_name = list(models.keys())[0]
        print(f"Using voice model: {model_name}")
        
        # Create reminders directory
        reminders_dir = self.output_dir / "medication_reminders"
        reminders_dir.mkdir(exist_ok=True)
        
        # Generate for all languages
        for language, phrases in self.reminder_phrases.items():
            lang_dir = reminders_dir / language
            lang_dir.mkdir(exist_ok=True)
            
            print(f"\n🗣️  Generating {language.upper()} reminders...")
            
            for i, phrase in enumerate(phrases):
                try:
                    filename = f"reminder_{i+1:02d}_{language}.wav"
                    output_file = lang_dir / filename
                    
                    result = self.voice_manager.synthesize_speech(
                        phrase, model_name, language, str(output_file)
                    )
                    
                    if result and os.path.exists(result) and os.path.getsize(result) > 0:
                        print(f"   ✅ {filename}")
                    else:
                        print(f"   ❌ Failed: {filename}")
                        
                except Exception as e:
                    print(f"   ❌ Error generating {filename}: {e}")
        
        print(f"\n🎉 Medication reminders generated!")
        print(f"   Location: {reminders_dir}")
        print(f"   Your grandma can now hear YOUR voice reminding her to take her medication!")
    
    def run_interactive_setup(self):
        """Run the complete interactive setup."""
        self.show_welcome_message()
        
        if not self.voice_manager and not self.recorder:
            print("❌ Cannot proceed without voice cloning or recording capabilities")
            return
        
        while True:
            print("\n" + "=" * 50)
            print("VOICE CLONING SETUP MENU")
            print("=" * 50)
            print("1. Show system status")
            print("2. Show audio devices")
            print("3. Record voice samples")
            print("4. Create voice model")
            print("5. Test voice model")
            print("6. Generate medication reminders")
            print("0. Exit")
            
            choice = input("\nEnter your choice (0-6): ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                self.show_system_status()
            elif choice == '2':
                self.show_available_devices()
            elif choice == '3':
                self.record_voice_samples_interactive()
            elif choice == '4':
                self.create_voice_model_interactive()
            elif choice == '5':
                self.test_voice_model_interactive()
            elif choice == '6':
                self.generate_medication_reminders()
            else:
                print("Invalid choice. Please try again.")
        
        print("\n🎉 Voice cloning setup complete!")
        print(f"All files saved in: {self.output_dir}")
        print("\nYour personalized voice model is ready to help remind")
        print("your grandma about her medications in YOUR voice! ❤️")


def main():
    """Main function."""
    print("Voice Cloning Setup for Grandma's Medication Reminders")
    print("=" * 55)
    
    try:
        setup = VoiceCloningSetup()
        setup.run_interactive_setup()
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user.")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\nGoodbye! 👋")


if __name__ == "__main__":
    main()