#!/usr/bin/env python3
"""
Simple TTS Testing Script (without audio recording)

This script allows you to test the TTS engine with different parameters
and texts without requiring audio recording capabilities.
"""

import os
import time
from pathlib import Path
from voice_reminder_system.audio.tts_engine import SpeechSynthesizer, VoiceParameters


class SimpleTTSTester:
    """Simple TTS testing without audio recording."""
    
    def __init__(self):
        """Initialize the TTS tester."""
        self.synthesizer = None
        self.output_dir = Path("tts_output")
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize TTS synthesizer
        self._initialize_synthesizer()
    
    def _initialize_synthesizer(self):
        """Initialize TTS synthesizer."""
        try:
            self.synthesizer = SpeechSynthesizer()
            print("✓ TTS synthesizer initialized successfully")
            return True
        except Exception as e:
            print(f"✗ TTS synthesizer initialization failed: {e}")
            return False
    
    def show_available_voices(self):
        """Display available TTS voices."""
        if not self.synthesizer:
            print("✗ TTS synthesizer not available")
            return
        
        print("\nAvailable TTS Voices:")
        print("-" * 40)
        
        try:
            voices = self.synthesizer.get_available_voices()
            if not voices:
                print("No voices found")
                return
            
            for i, voice in enumerate(voices):
                print(f"{i+1}. {voice['name']}")
                print(f"   ID: {voice['id']}")
                if 'languages' in voice:
                    print(f"   Languages: {voice['languages']}")
                if 'gender' in voice:
                    print(f"   Gender: {voice['gender']}")
                print()
        except Exception as e:
            print(f"✗ Failed to get voices: {e}")
    
    def test_basic_synthesis(self):
        """Test basic TTS synthesis."""
        if not self.synthesizer:
            print("✗ TTS synthesizer not available")
            return
        
        print("\n" + "=" * 50)
        print("Basic TTS Synthesis Test")
        print("=" * 50)
        
        # Test phrases for different languages
        test_phrases = {
            'en': [
                "Hello! This is a test of the text-to-speech system.",
                "Please take your morning medication now.",
                "It's time for your blood pressure medicine.",
                "Don't forget to drink water with your pills."
            ],
            'hi': [
                "नमस्ते! यह टेक्स्ट-टू-स्पीच सिस्टम का परीक्षण है।",
                "कृपया अब अपनी सुबह की दवा लें।",
                "आपके ब्लड प्रेशर की दवा का समय हो गया है।",
                "गोलियों के साथ पानी पीना न भूलें।"
            ],
            'mwr': [
                "नमस्कार! यो टेक्स्ट-टू-स्पीच सिस्टम रो परीक्षण है।",
                "कृपया अब आपरी सुबह री दवा लो।",
                "आपरे ब्लड प्रेशर री दवा रो समय हो गयो है।",
                "गोलियां रे साथ पाणी पीणो न भूलो।"
            ]
        }
        
        for language, phrases in test_phrases.items():
            print(f"\n--- Testing {language.upper()} ---")
            
            for i, text in enumerate(phrases):
                try:
                    print(f"\nPhrase {i+1}: {text}")
                    
                    # Generate filename
                    timestamp = int(time.time())
                    filename = f"tts_{language}_{i+1}_{timestamp}.wav"
                    output_path = self.output_dir / filename
                    
                    # Synthesize speech
                    result_path = self.synthesizer.synthesize(
                        text=text,
                        language=language,
                        output_file=str(output_path)
                    )
                    
                    if os.path.exists(result_path):
                        file_size = os.path.getsize(result_path)
                        print(f"✓ Generated: {result_path}")
                        print(f"  File size: {file_size} bytes")
                        
                        if file_size == 0:
                            print("  ⚠️  Warning: Generated file is empty")
                    else:
                        print(f"✗ Failed to generate audio file")
                        
                except Exception as e:
                    print(f"✗ Synthesis failed: {e}")
    
    def test_voice_parameters(self):
        """Test different voice parameters."""
        if not self.synthesizer:
            print("✗ TTS synthesizer not available")
            return
        
        print("\n" + "=" * 50)
        print("Voice Parameters Test")
        print("=" * 50)
        
        test_text = "This is a test of voice parameter modification."
        
        # Different parameter combinations
        parameter_sets = [
            ("Normal", VoiceParameters(rate=200, volume=0.9, pitch=0.0)),
            ("Slow & Quiet", VoiceParameters(rate=120, volume=0.6, pitch=0.0)),
            ("Fast & Loud", VoiceParameters(rate=280, volume=1.0, pitch=0.0)),
            ("Very Slow", VoiceParameters(rate=80, volume=0.8, pitch=0.0)),
            ("Very Fast", VoiceParameters(rate=300, volume=0.9, pitch=0.0)),
        ]
        
        for name, params in parameter_sets:
            try:
                print(f"\n--- {name} ---")
                print(f"Rate: {params.rate} WPM")
                print(f"Volume: {params.volume}")
                print(f"Pitch: {params.pitch}")
                
                # Generate filename
                timestamp = int(time.time())
                safe_name = name.lower().replace(" ", "_").replace("&", "and")
                filename = f"tts_params_{safe_name}_{timestamp}.wav"
                output_path = self.output_dir / filename
                
                # Synthesize with parameters
                result_path = self.synthesizer.synthesize(
                    text=test_text,
                    language='en',
                    voice_params=params,
                    output_file=str(output_path)
                )
                
                if os.path.exists(result_path):
                    file_size = os.path.getsize(result_path)
                    print(f"✓ Generated: {result_path}")
                    print(f"  File size: {file_size} bytes")
                else:
                    print(f"✗ Failed to generate audio file")
                    
            except Exception as e:
                print(f"✗ Parameter test '{name}' failed: {e}")
    
    def test_medication_reminders(self):
        """Test medication reminder messages."""
        if not self.synthesizer:
            print("✗ TTS synthesizer not available")
            return
        
        print("\n" + "=" * 50)
        print("Medication Reminder Messages Test")
        print("=" * 50)
        
        # Realistic medication reminders
        reminders = {
            'en': [
                "Good morning! It's time to take your blood pressure medication.",
                "Please take one tablet of Lisinopril with a glass of water.",
                "Don't forget your evening diabetes medication.",
                "Time for your heart medication. Take it with food.",
                "Your vitamin D supplement is due now."
            ],
            'hi': [
                "सुप्रभात! आपके ब्लड प्रेशर की दवा का समय हो गया है।",
                "कृपया एक गिलास पानी के साथ लिसिनोप्रिल की एक गोली लें।",
                "अपनी शाम की डायबिटीज की दवा न भूलें।",
                "आपके हृदय की दवा का समय है। इसे खाने के साथ लें।",
                "आपका विटामिन डी सप्लीमेंट अब लेना है।"
            ],
            'mwr': [
                "सुप्रभात! आपरे ब्लड प्रेशर री दवा रो समय हो गयो है।",
                "कृपया एक गिलास पाणी रे साथ लिसिनोप्रिल री एक गोली लो।",
                "आपरी सांझ री डायबिटीज री दवा न भूलो।",
                "आपरे हृदय री दवा रो समय है। इसे खाणे रे साथ लो।",
                "आपरो विटामिन डी सप्लीमेंट अब लेणो है।"
            ]
        }
        
        for language, messages in reminders.items():
            print(f"\n--- {language.upper()} Medication Reminders ---")
            
            for i, message in enumerate(messages):
                try:
                    print(f"\nReminder {i+1}: {message}")
                    
                    # Generate filename
                    timestamp = int(time.time())
                    filename = f"reminder_{language}_{i+1}_{timestamp}.wav"
                    output_path = self.output_dir / filename
                    
                    # Synthesize reminder
                    result_path = self.synthesizer.synthesize(
                        text=message,
                        language=language,
                        output_file=str(output_path)
                    )
                    
                    if os.path.exists(result_path):
                        file_size = os.path.getsize(result_path)
                        print(f"✓ Generated: {result_path}")
                        print(f"  File size: {file_size} bytes")
                    else:
                        print(f"✗ Failed to generate reminder audio")
                        
                except Exception as e:
                    print(f"✗ Reminder synthesis failed: {e}")
    
    def interactive_test(self):
        """Run interactive TTS testing."""
        if not self.synthesizer:
            print("✗ TTS synthesizer not available")
            return
        
        print("\n" + "=" * 50)
        print("Interactive TTS Testing")
        print("=" * 50)
        
        while True:
            print("\nTesting Options:")
            print("1. Test custom text")
            print("2. Show available voices")
            print("3. Test basic synthesis")
            print("4. Test voice parameters")
            print("5. Test medication reminders")
            print("6. Test synthesis capability")
            print("0. Exit")
            
            choice = input("\nEnter your choice (0-6): ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                # Custom text test
                text = input("\nEnter text to synthesize: ").strip()
                if not text:
                    print("No text entered.")
                    continue
                
                print("Languages: en (English), hi (Hindi), mwr (Marwadi)")
                lang = input("Enter language (en/hi/mwr): ").strip().lower()
                if lang not in ['en', 'hi', 'mwr']:
                    lang = 'en'
                
                try:
                    timestamp = int(time.time())
                    filename = f"custom_{lang}_{timestamp}.wav"
                    output_path = self.output_dir / filename
                    
                    result_path = self.synthesizer.synthesize(
                        text=text,
                        language=lang,
                        output_file=str(output_path)
                    )
                    
                    if os.path.exists(result_path):
                        file_size = os.path.getsize(result_path)
                        print(f"✓ Generated: {result_path}")
                        print(f"  File size: {file_size} bytes")
                    else:
                        print(f"✗ Failed to generate audio")
                        
                except Exception as e:
                    print(f"✗ Synthesis failed: {e}")
            
            elif choice == '2':
                self.show_available_voices()
            elif choice == '3':
                self.test_basic_synthesis()
            elif choice == '4':
                self.test_voice_parameters()
            elif choice == '5':
                self.test_medication_reminders()
            elif choice == '6':
                # Test synthesis capability
                print("\nTesting synthesis capability...")
                for lang in ['en', 'hi', 'mwr']:
                    try:
                        result = self.synthesizer.test_synthesis(lang)
                        status = "✓ Working" if result else "✗ Failed"
                        print(f"  {lang.upper()}: {status}")
                    except Exception as e:
                        print(f"  {lang.upper()}: ✗ Error - {e}")
            else:
                print("Invalid choice. Please try again.")
        
        print(f"\nAll generated files are saved in: {self.output_dir}")
    
    def cleanup(self):
        """Clean up resources."""
        if self.synthesizer:
            self.synthesizer.cleanup()


def main():
    """Main function."""
    print("Simple TTS Testing Tool")
    print("=" * 30)
    
    try:
        tester = SimpleTTSTester()
        if tester.synthesizer:
            tester.interactive_test()
        else:
            print("TTS synthesizer not available. Cannot proceed.")
    except KeyboardInterrupt:
        print("\n\nTesting interrupted by user.")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
    finally:
        try:
            tester.cleanup()
        except:
            pass
    
    print("\nGoodbye!")


if __name__ == "__main__":
    main()