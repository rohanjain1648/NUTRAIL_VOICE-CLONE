#!/usr/bin/env python3
"""
Manual Voice Recording Setup

Since PyAudio is having issues, this script provides alternative ways
to record your voice samples for the voice cloning system.
"""

import os
import time
import subprocess
from pathlib import Path
from typing import List, Dict, Any

try:
    from voice_reminder_system.audio.voice_cloning import VoiceCloneManager
    from voice_reminder_system.audio.processor import AudioProcessor, AudioQualityValidator
except ImportError as e:
    print(f"Error importing modules: {e}")
    exit(1)


class ManualVoiceRecorder:
    """Manual voice recording using external tools or user-provided files."""
    
    def __init__(self):
        """Initialize the manual recorder."""
        self.voice_manager = VoiceCloneManager("my_voice_model")
        self.audio_processor = AudioProcessor()
        self.quality_validator = AudioQualityValidator()
        self.recordings_dir = Path("voice_recordings")
        self.recordings_dir.mkdir(exist_ok=True)
        
        # Medication reminder phrases for recording
        self.reminder_phrases = {
            'en': [
                "Good morning, Grandma! It's time to take your blood pressure medication.",
                "Don't forget to take your heart medicine with breakfast, Grandma.",
                "Time for your evening pills. Please take them with water.",
                "Your diabetes medication is due now. Take it after your meal.",
                "Remember to take your vitamin supplements today, Grandma.",
                "It's medication time! Please take your prescribed pills now.",
                "Good evening, Grandma! Time for your nighttime medication.",
                "Your morning dose is ready. Please take it now with love."
            ],
            'hi': [
                "सुप्रभात दादी जी! आपके ब्लड प्रेशर की दवा का समय हो गया है।",
                "नाश्ते के साथ अपनी हृदय की दवा लेना न भूलें, दादी जी।",
                "शाम की गोलियों का समय है। कृपया इन्हें पानी के साथ लें।",
                "आपकी डायबिटीज की दवा अब लेनी है। खाने के बाद लें।",
                "आज अपने विटामिन सप्लीमेंट लेना याद रखें, दादी जी।",
                "दवा का समय हो गया! कृपया अपनी निर्धारित गोलियां लें।",
                "शुभ संध्या दादी जी! रात की दवा का समय है।",
                "आपकी सुबह की खुराक तैयार है। कृपया प्रेम से लें।"
            ],
            'mwr': [
                "सुप्रभात दादी जी! आपरे ब्लड प्रेशर री दवा रो समय हो गयो है।",
                "नाश्ते रे साथ आपरी हृदय री दवा लेणो न भूलो, दादी जी।",
                "सांझ री गोलियां रो समय है। कृपया इन्हें पाणी रे साथ लो।",
                "आपरी डायबिटीज री दवा अब लेणी है। खाणे रे बाद लो।",
                "आज आपरे विटामिन सप्लीमेंट लेणो याद राखो, दादी जी।",
                "दवा रो समय हो गयो! कृपया आपरी निर्धारित गोलियां लो।",
                "शुभ संध्या दादी जी! रात री दवा रो समय है।",
                "आपरी सुबह री खुराक तैयार है। कृपया प्रेम से लो।"
            ]
        }
    
    def show_welcome_message(self):
        """Show welcome and instructions."""
        print("🎙️  MANUAL VOICE RECORDING FOR GRANDMA'S REMINDERS")
        print("=" * 55)
        print()
        print("Since automatic recording isn't available, we'll use manual methods")
        print("to record your voice samples for creating personalized reminders.")
        print()
        print("📋 What you'll need:")
        print("   • A microphone (laptop built-in or external)")
        print("   • A quiet environment")
        print("   • 5-10 minutes of your time")
        print("   • Your caring voice for grandma! ❤️")
        print()
    
    def show_recording_methods(self):
        """Show available recording methods."""
        print("🎤 RECORDING METHODS")
        print("=" * 30)
        print()
        print("Choose one of these methods to record your voice:")
        print()
        print("1. 🎙️  Windows Voice Recorder (Recommended)")
        print("   • Open 'Voice Recorder' app from Start menu")
        print("   • Click record, speak the phrase, click stop")
        print("   • Save as .wav or .mp3 file")
        print()
        print("2. 📱 Phone Recording")
        print("   • Use your phone's voice recorder app")
        print("   • Transfer files to your computer")
        print("   • Convert to .wav format if needed")
        print()
        print("3. 🌐 Online Voice Recorder")
        print("   • Visit: https://online-voice-recorder.com")
        print("   • Record directly in browser")
        print("   • Download as .wav file")
        print()
        print("4. 🎵 Audacity (Advanced)")
        print("   • Download free Audacity software")
        print("   • Record and edit your voice samples")
        print("   • Export as .wav files")
        print()
    
    def show_recording_tips(self):
        """Show recording tips."""
        print("💡 RECORDING TIPS FOR BEST RESULTS")
        print("=" * 40)
        print()
        tips = [
            "🔇 Record in a quiet room (no background noise)",
            "🎙️ Speak 6-12 inches from your microphone",
            "💬 Use a caring, gentle tone (like talking to grandma)",
            "⏱️ Each recording should be 5-10 seconds long",
            "🗣️ Speak clearly and at normal speed",
            "❤️ Put emotion in your voice - show you care",
            "🔄 Record multiple takes if needed",
            "📁 Save files as .wav format (best quality)"
        ]
        
        for tip in tips:
            print(f"   {tip}")
        print()
    
    def show_phrases_to_record(self):
        """Show phrases to record."""
        print("📝 PHRASES TO RECORD")
        print("=" * 25)
        print()
        print("Record yourself saying these medication reminders.")
        print("Choose the language(s) you want:")
        print()
        
        for lang, phrases in self.reminder_phrases.items():
            lang_names = {'en': 'English', 'hi': 'Hindi', 'mwr': 'Marwadi'}
            print(f"🗣️  {lang_names[lang]} ({lang.upper()}):")
            
            for i, phrase in enumerate(phrases[:5], 1):  # Show first 5
                print(f"   {i}. \"{phrase}\"")
            print()
        
        print("💡 Tip: Record at least 3-5 phrases in your preferred language.")
        print("    More recordings = better voice cloning quality!")
        print()
    
    def process_recorded_files(self):
        """Process user-provided recorded files."""
        print("📁 PROCESSING YOUR RECORDED FILES")
        print("=" * 40)
        print()
        print("Place your recorded .wav files in the 'voice_recordings' folder")
        print(f"Folder location: {self.recordings_dir.absolute()}")
        print()
        
        # Check for existing files
        audio_files = list(self.recordings_dir.glob("*.wav")) + list(self.recordings_dir.glob("*.mp3"))
        
        if not audio_files:
            print("❌ No audio files found in the recordings folder.")
            print()
            print("📋 To add your recordings:")
            print("   1. Record your voice using one of the methods above")
            print("   2. Save/copy the files to the 'voice_recordings' folder")
            print("   3. Name them descriptively (e.g., 'morning_reminder_en.wav')")
            print("   4. Run this script again")
            return False
        
        print(f"✅ Found {len(audio_files)} audio files:")
        for file in audio_files:
            print(f"   📄 {file.name}")
        print()
        
        # Process each file
        processed_count = 0
        
        for audio_file in audio_files:
            print(f"🔄 Processing: {audio_file.name}")
            
            # Get text and language from user
            print(f"   What phrase did you say in this recording?")
            text = input("   Text: ").strip()
            
            if not text:
                print("   ⏭️  Skipping (no text provided)")
                continue
            
            print("   Language? (en/hi/mwr)")
            language = input("   Language: ").strip().lower()
            if language not in ['en', 'hi', 'mwr']:
                language = 'en'
            
            try:
                # Validate audio quality
                audio_data, sample_rate = self.audio_processor.load_audio(str(audio_file))
                quality_metrics = self.quality_validator.validate_audio(audio_data, sample_rate)
                
                print(f"   📊 Quality Score: {quality_metrics.quality_score:.2f}")
                print(f"   ⏱️  Duration: {quality_metrics.duration:.1f}s")
                print(f"   ✅ Acceptable: {'Yes' if quality_metrics.is_acceptable else 'No'}")
                
                # Add to voice manager
                success = self.voice_manager.add_voice_sample(str(audio_file), text, language)
                
                if success:
                    processed_count += 1
                    print(f"   ✅ Added to voice model!")
                else:
                    print(f"   ⚠️  Quality may be low, but file is saved")
                
            except Exception as e:
                print(f"   ❌ Error processing file: {e}")
            
            print()
        
        print(f"🎉 Processed {processed_count} voice samples!")
        
        # Show status
        status = self.voice_manager.get_status()
        print(f"📊 Total samples: {status['voice_samples']}")
        print(f"🎯 Ready for training: {'Yes' if status['ready_for_training'] else 'No'}")
        
        if status['ready_for_training']:
            print("✅ You have enough samples to create a voice model!")
            return True
        else:
            needed = status['sample_requirements']['min_samples'] - status['voice_samples']
            print(f"📝 Need {needed} more samples for voice model creation.")
            return False
    
    def create_voice_model_interactive(self):
        """Create voice model from processed samples."""
        status = self.voice_manager.get_status()
        
        if not status['ready_for_training']:
            print("❌ Not enough voice samples for training")
            return None
        
        print("🤖 CREATING YOUR VOICE MODEL")
        print("=" * 35)
        
        model_name = input("Enter voice model name (default: my_voice_for_grandma): ").strip()
        if not model_name:
            model_name = "my_voice_for_grandma"
        
        print("Select primary language:")
        print("1. English (en)")
        print("2. Hindi (hi)")
        print("3. Marwadi (mwr)")
        
        lang_choice = input("Enter choice (1-3): ").strip()
        language_map = {'1': 'en', '2': 'hi', '3': 'mwr'}
        language = language_map.get(lang_choice, 'en')
        
        print(f"\n🔄 Creating voice model '{model_name}' for {language}...")
        
        try:
            voice_model = self.voice_manager.create_voice_model(model_name, language)
            
            if voice_model:
                print(f"✅ Voice model created successfully!")
                print(f"   Model: {model_name}")
                print(f"   Language: {language}")
                print(f"   Quality Score: {voice_model.quality_score:.2f}")
                print(f"   Samples Used: {voice_model.sample_count}")
                return model_name
            else:
                print("❌ Failed to create voice model")
                return None
                
        except Exception as e:
            print(f"❌ Voice model creation failed: {e}")
            return None
    
    def test_voice_model(self, model_name: str):
        """Test the created voice model."""
        if not model_name:
            return
        
        print(f"\n🔊 TESTING VOICE MODEL: {model_name}")
        print("=" * 40)
        
        test_phrases = {
            'en': "Hello Grandma, this is a test of my cloned voice.",
            'hi': "नमस्ते दादी जी, यह मेरी क्लोन की गई आवाज का परीक्षण है।",
            'mwr': "नमस्कार दादी जी, यो मेरी क्लोन री गई आवाज रो परीक्षण है।"
        }
        
        print("Select language for testing:")
        print("1. English (en)")
        print("2. Hindi (hi)")
        print("3. Marwadi (mwr)")
        
        lang_choice = input("Enter choice (1-3): ").strip()
        language_map = {'1': 'en', '2': 'hi', '3': 'mwr'}
        language = language_map.get(lang_choice, 'en')
        
        text = test_phrases[language]
        print(f"\nGenerating: \"{text}\"")
        
        try:
            timestamp = int(time.time())
            output_file = f"test_voice_{language}_{timestamp}.wav"
            
            result = self.voice_manager.synthesize_speech(
                text, model_name, language, output_file
            )
            
            if result:
                print(f"✅ Generated: {result}")
                print("🎵 You can now play this file to hear your cloned voice!")
            else:
                print("❌ Failed to generate test audio")
                
        except Exception as e:
            print(f"❌ Test failed: {e}")
    
    def generate_all_reminders(self, model_name: str):
        """Generate all medication reminders."""
        if not model_name:
            return
        
        print(f"\n💊 GENERATING MEDICATION REMINDERS")
        print("=" * 40)
        
        reminders_dir = Path("medication_reminders")
        reminders_dir.mkdir(exist_ok=True)
        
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
                    print(f"   ❌ Error: {filename} - {e}")
        
        print(f"\n🎉 Medication reminders generated!")
        print(f"   Location: {reminders_dir.absolute()}")
        print(f"   Your grandma can now hear YOUR voice! ❤️")
    
    def run_manual_setup(self):
        """Run the manual voice recording setup."""
        self.show_welcome_message()
        self.show_recording_methods()
        self.show_recording_tips()
        self.show_phrases_to_record()
        
        input("Press Enter when you've recorded your voice samples...")
        
        # Process recorded files
        ready = self.process_recorded_files()
        
        if ready:
            # Create voice model
            model_name = self.create_voice_model_interactive()
            
            if model_name:
                # Test voice model
                self.test_voice_model(model_name)
                
                # Generate all reminders
                generate = input("\nGenerate all medication reminders? (y/n): ").strip().lower()
                if generate == 'y':
                    self.generate_all_reminders(model_name)
        
        print("\n🎉 Manual voice recording setup complete!")
        print("Thank you for creating personalized reminders for your grandma! ❤️")


def main():
    """Main function."""
    print("Manual Voice Recording Setup")
    print("=" * 30)
    
    try:
        recorder = ManualVoiceRecorder()
        recorder.run_manual_setup()
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user.")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()