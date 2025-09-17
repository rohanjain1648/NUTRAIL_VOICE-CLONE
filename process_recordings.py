#!/usr/bin/env python3
"""
Process Voice Recordings for Voice Cloning

This script processes your recorded voice samples and prepares them
for voice cloning to create personalized medication reminders.
"""

import os
import shutil
from pathlib import Path
from typing import List, Dict, Any

try:
    from voice_reminder_system.audio.voice_cloning import VoiceCloneManager
    from voice_reminder_system.audio.processor import AudioProcessor
    VOICE_CLONING_AVAILABLE = True
except ImportError as e:
    print(f"Voice cloning not available: {e}")
    VOICE_CLONING_AVAILABLE = False


class RecordingProcessor:
    """Process recorded voice samples for voice cloning."""
    
    def __init__(self):
        """Initialize the recording processor."""
        self.recordings_dir = Path("my_voice_recordings")
        self.processed_dir = Path("processed_voice_samples")
        self.processed_dir.mkdir(exist_ok=True)
        
        if VOICE_CLONING_AVAILABLE:
            self.audio_processor = AudioProcessor()
            self.voice_manager = VoiceCloneManager("my_voice_model")
        
        # Medication reminder texts (matching the recorded phrases)
        self.phrase_texts = {
            'en': [
                "Good morning, Grandma! It's time to take your blood pressure medication.",
                "Don't forget to take your heart medicine with breakfast, Grandma.",
                "Time for your evening pills. Please take them with water.",
                "Your diabetes medication is due now. Take it after your meal.",
                "Remember to take your vitamin supplements today, Grandma.",
                "It's medication time! Please take your prescribed pills now.",
                "Good evening, Grandma! Time for your nighttime medication.",
                "Your morning dose is ready. Please take it with care, Grandma."
            ],
            'hi': [
                "सुप्रभात दादी जी! आपके ब्लड प्रेशर की दवा का समय हो गया है।",
                "नाश्ते के साथ अपनी हृदय की दवा लेना न भूलें, दादी जी।",
                "शाम की गोलियों का समय है। कृपया इन्हें पानी के साथ लें।",
                "आपकी डायबिटीज की दवा अब लेनी है। खाने के बाद लें।",
                "आज अपने विटामिन सप्लीमेंट लेना याद रखें, दादी जी।",
                "दवा का समय हो गया! कृपया अपनी निर्धारित गोलियां अब लें।",
                "शुभ संध्या दादी जी! रात की दवा का समय है।",
                "आपकी सुबह की खुराक तैयार है। कृपया सावधानी से लें, दादी जी।"
            ],
            'mwr': [
                "सुप्रभात दादी जी! आपरे ब्लड प्रेशर री दवा रो समय हो गयो है।",
                "नाश्ते रे साथ आपरी हृदय री दवा लेणो न भूलो, दादी जी।",
                "सांझ री गोलियां रो समय है। कृपया इन्हें पाणी रे साथ लो।",
                "आपरी डायबिटीज री दवा अब लेणी है। खाणे रे बाद लो।",
                "आज आपरे विटामिन सप्लीमेंट लेणो याद राखो, दादी जी।",
                "दवा रो समय हो गयो! कृपया आपरी निर्धारित गोलियां अब लो।",
                "शुभ संध्या दादी जी! रात री दवा रो समय है।",
                "आपरी सुबह री खुराक तैयार है। कृपया सावधानी से लो, दादी जी।"
            ]
        }
    
    def discover_recordings(self) -> Dict[str, List[Path]]:
        """Discover all recorded files."""
        recordings = {
            'english': [],
            'hindi': [],
            'marwadi': []
        }
        
        for lang_folder in ['english', 'hindi', 'marwadi']:
            lang_dir = self.recordings_dir / lang_folder
            if lang_dir.exists():
                # Find all audio files (m4a, wav, mp3)
                for ext in ['*.m4a', '*.wav', '*.mp3']:
                    recordings[lang_folder].extend(lang_dir.glob(ext))
        
        return recordings
    
    def convert_audio_files(self, recordings: Dict[str, List[Path]]) -> Dict[str, List[Path]]:
        """Convert audio files to WAV format if needed."""
        converted_files = {
            'english': [],
            'hindi': [],
            'marwadi': []
        }
        
        if not VOICE_CLONING_AVAILABLE:
            print("⚠️  Audio processing not available - skipping conversion")
            return recordings
        
        for lang, files in recordings.items():
            lang_code = {'english': 'en', 'hindi': 'hi', 'marwadi': 'mwr'}[lang]
            
            for i, file_path in enumerate(files):
                try:
                    print(f"🔄 Processing {lang} recording {i+1}: {file_path.name}")
                    
                    # Load audio file
                    audio_data, sample_rate = self.audio_processor.load_audio(str(file_path))
                    
                    # Create output filename
                    output_filename = f"sample_{i+1:02d}_{lang_code}.wav"
                    output_path = self.processed_dir / output_filename
                    
                    # Save as WAV
                    success = self.audio_processor.save_audio(
                        audio_data, str(output_path), sample_rate, 'wav'
                    )
                    
                    if success:
                        converted_files[lang].append(output_path)
                        print(f"✅ Converted to: {output_path}")
                    else:
                        print(f"❌ Failed to convert: {file_path}")
                        
                except Exception as e:
                    print(f"❌ Error processing {file_path}: {e}")
        
        return converted_files
    
    def add_samples_to_voice_cloner(self, converted_files: Dict[str, List[Path]]):
        """Add converted samples to voice cloning system."""
        if not VOICE_CLONING_AVAILABLE:
            print("⚠️  Voice cloning not available")
            return
        
        total_added = 0
        
        for lang, files in converted_files.items():
            lang_code = {'english': 'en', 'hindi': 'hi', 'marwadi': 'mwr'}[lang]
            phrases = self.phrase_texts[lang_code]
            
            print(f"\n📝 Adding {lang.upper()} samples to voice cloner...")
            
            for i, file_path in enumerate(files):
                if i < len(phrases):
                    text = phrases[i]
                    
                    try:
                        success = self.voice_manager.add_voice_sample(
                            str(file_path), text, lang_code
                        )
                        
                        if success:
                            print(f"✅ Added sample {i+1}: {file_path.name}")
                            total_added += 1
                        else:
                            print(f"⚠️  Sample {i+1} quality may be low: {file_path.name}")
                            
                    except Exception as e:
                        print(f"❌ Failed to add sample {i+1}: {e}")
                else:
                    print(f"⚠️  No text available for sample {i+1}")
        
        print(f"\n📊 Total samples added: {total_added}")
        return total_added
    
    def create_voice_model(self, model_name: str = "grandma_voice_model"):
        """Create voice model from samples."""
        if not VOICE_CLONING_AVAILABLE:
            print("⚠️  Voice cloning not available")
            return None
        
        print(f"\n🤖 Creating voice model: {model_name}")
        
        try:
            # Check if we have enough samples
            status = self.voice_manager.get_status()
            print(f"📊 Voice samples available: {status['voice_samples']}")
            print(f"📊 Ready for training: {status['ready_for_training']}")
            
            if not status['ready_for_training']:
                print(f"❌ Not enough samples for training")
                print(f"   Need at least {status['sample_requirements']['min_samples']} samples")
                return None
            
            # Create voice model (start with English)
            voice_model = self.voice_manager.create_voice_model(model_name, 'en')
            
            if voice_model:
                print(f"✅ Voice model created successfully!")
                print(f"   Model: {model_name}")
                print(f"   Quality Score: {voice_model.quality_score:.2f}")
                print(f"   Samples Used: {voice_model.sample_count}")
                return voice_model
            else:
                print(f"❌ Failed to create voice model")
                return None
                
        except Exception as e:
            print(f"❌ Voice model creation failed: {e}")
            return None
    
    def test_voice_model(self, model_name: str = "grandma_voice_model"):
        """Test the created voice model."""
        if not VOICE_CLONING_AVAILABLE:
            print("⚠️  Voice cloning not available")
            return
        
        print(f"\n🔊 Testing voice model: {model_name}")
        
        test_phrases = {
            'en': "Hello Grandma, this is a test of my cloned voice for your medication reminders.",
            'hi': "नमस्ते दादी जी, यह आपकी दवा की याददिलाने के लिए मेरी क्लोन की गई आवाज का परीक्षण है।",
            'mwr': "नमस्कार दादी जी, यो आपरी दवा री याददिलाने खातर मेरी क्लोन री गई आवाज रो परीक्षण है।"
        }
        
        test_dir = Path("voice_model_tests")
        test_dir.mkdir(exist_ok=True)
        
        for lang, phrase in test_phrases.items():
            try:
                print(f"\n🎯 Testing {lang.upper()}: {phrase[:50]}...")
                
                output_file = test_dir / f"test_{lang}_{int(time.time())}.wav"
                
                result = self.voice_manager.synthesize_speech(
                    phrase, model_name, lang, str(output_file)
                )
                
                if result and Path(result).exists():
                    file_size = Path(result).stat().st_size
                    print(f"✅ Generated: {result}")
                    print(f"   File size: {file_size} bytes")
                    
                    if file_size > 0:
                        print(f"   🎵 Audio ready for playback!")
                    else:
                        print(f"   ⚠️  Audio file is empty")
                else:
                    print(f"❌ Failed to generate test audio")
                    
            except Exception as e:
                print(f"❌ Test failed for {lang}: {e}")
    
    def generate_medication_reminders(self, model_name: str = "grandma_voice_model"):
        """Generate complete set of medication reminders."""
        if not VOICE_CLONING_AVAILABLE:
            print("⚠️  Voice cloning not available")
            return
        
        print(f"\n💊 Generating medication reminders with your voice...")
        
        reminders_dir = Path("grandma_medication_reminders")
        reminders_dir.mkdir(exist_ok=True)
        
        generated_count = 0
        
        for lang_code, phrases in self.phrase_texts.items():
            lang_name = {'en': 'English', 'hi': 'Hindi', 'mwr': 'Marwadi'}[lang_code]
            lang_dir = reminders_dir / lang_name.lower()
            lang_dir.mkdir(exist_ok=True)
            
            print(f"\n🗣️  Generating {lang_name} reminders...")
            
            for i, phrase in enumerate(phrases, 1):
                try:
                    filename = f"reminder_{i:02d}_{lang_code}.wav"
                    output_file = lang_dir / filename
                    
                    result = self.voice_manager.synthesize_speech(
                        phrase, model_name, lang_code, str(output_file)
                    )
                    
                    if result and Path(result).exists() and Path(result).stat().st_size > 0:
                        print(f"   ✅ {filename}")
                        generated_count += 1
                    else:
                        print(f"   ❌ Failed: {filename}")
                        
                except Exception as e:
                    print(f"   ❌ Error generating {filename}: {e}")
        
        print(f"\n🎉 Generated {generated_count} medication reminders!")
        print(f"   Location: {reminders_dir}")
        print(f"   Your grandma can now hear YOUR voice! ❤️")
    
    def process_all_recordings(self):
        """Process all recordings and create voice model."""
        print("🎙️  Processing Your Voice Recordings for Grandma")
        print("=" * 50)
        
        # Step 1: Discover recordings
        print("\n📁 Step 1: Discovering recordings...")
        recordings = self.discover_recordings()
        
        total_files = sum(len(files) for files in recordings.values())
        print(f"Found {total_files} recordings:")
        for lang, files in recordings.items():
            if files:
                print(f"   {lang.capitalize()}: {len(files)} files")
        
        if total_files == 0:
            print("❌ No recordings found!")
            print("   Please make sure your recordings are in:")
            print("   - my_voice_recordings/english/")
            print("   - my_voice_recordings/hindi/")
            print("   - my_voice_recordings/marwadi/")
            return
        
        # Step 2: Convert audio files
        print(f"\n🔄 Step 2: Converting audio files...")
        converted_files = self.convert_audio_files(recordings)
        
        # Step 3: Add to voice cloner
        print(f"\n📝 Step 3: Adding samples to voice cloning system...")
        samples_added = self.add_samples_to_voice_cloner(converted_files)
        
        if samples_added == 0:
            print("❌ No samples were successfully added!")
            return
        
        # Step 4: Create voice model
        print(f"\n🤖 Step 4: Creating your voice model...")
        voice_model = self.create_voice_model()
        
        if not voice_model:
            print("❌ Failed to create voice model!")
            return
        
        # Step 5: Test voice model
        print(f"\n🔊 Step 5: Testing your voice model...")
        self.test_voice_model()
        
        # Step 6: Generate medication reminders
        print(f"\n💊 Step 6: Generating medication reminders...")
        self.generate_medication_reminders()
        
        print(f"\n🎉 SUCCESS! Your voice cloning is complete!")
        print(f"   Your grandma can now hear YOUR voice reminding her")
        print(f"   to take her medication! ❤️")


def main():
    """Main function."""
    try:
        processor = RecordingProcessor()
        processor.process_all_recordings()
        
    except KeyboardInterrupt:
        print("\n\nProcessing interrupted by user.")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    import time
    main()