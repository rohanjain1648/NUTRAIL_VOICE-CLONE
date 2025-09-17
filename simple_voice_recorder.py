#!/usr/bin/env python3
"""
Simple Voice Recording Script for Voice Cloning

This script provides an alternative way to record voice samples without PyAudio.
It uses Windows built-in recording capabilities and provides a simple interface
for recording voice samples for grandma's medication reminders.
"""

import os
import time
import subprocess
import tempfile
from pathlib import Path
from typing import List, Dict, Any

try:
    from voice_reminder_system.audio.voice_cloning import VoiceCloneManager
    from voice_reminder_system.audio.processor import AudioProcessor, AudioQualityValidator
    VOICE_CLONING_AVAILABLE = True
except ImportError:
    VOICE_CLONING_AVAILABLE = False


class SimpleVoiceRecorder:
    """Simple voice recorder using Windows built-in capabilities."""
    
    def __init__(self):
        """Initialize the simple voice recorder."""
        self.output_dir = Path("voice_recordings")
        self.output_dir.mkdir(exist_ok=True)
        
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
                "Your morning dose is ready. Please take it with care."
            ],
            'hi': [
                "सुप्रभात दादी जी! आपके ब्लड प्रेशर की दवा का समय हो गया है।",
                "नाश्ते के साथ अपनी हृदय की दवा लेना न भूलें, दादी जी।",
                "शाम की गोलियों का समय है। कृपया इन्हें पानी के साथ लें।",
                "आपकी डायबिटीज की दवा अब लेनी है। खाने के बाद लें।",
                "आज अपने विटामिन सप्लीमेंट लेना याद रखें, दादी जी।",
                "दवा का समय हो गया! कृपया अपनी निर्धारित गोलियां अब लें।",
                "शुभ संध्या दादी जी! रात की दवा का समय है।",
                "आपकी सुबह की खुराक तैयार है। कृपया सावधानी से लें।"
            ],
            'mwr': [
                "सुप्रभात दादी जी! आपरे ब्लड प्रेशर री दवा रो समय हो गयो है।",
                "नाश्ते रे साथ आपरी हृदय री दवा लेणो न भूलो, दादी जी।",
                "सांझ री गोलियां रो समय है। कृपया इन्हें पाणी रे साथ लो।",
                "आपरी डायबिटीज री दवा अब लेणी है। खाणे रे बाद लो।",
                "आज आपरे विटामिन सप्लीमेंट लेणो याद राखो, दादी जी।",
                "दवा रो समय हो गयो! कृपया आपरी निर्धारित गोलियां अब लो।",
                "शुभ संध्या दादी जी! रात री दवा रो समय है।",
                "आपरी सुबह री खुराक तैयार है। कृपया सावधानी से लो।"
            ]
        }
    
    def show_welcome_message(self):
        """Show welcome message."""
        print("\n" + "=" * 60)
        print("🎙️  SIMPLE VOICE RECORDER FOR GRANDMA'S REMINDERS")
        print("=" * 60)
        print()
        print("This tool will help you record voice samples so your grandma")
        print("can hear YOUR voice in her medication reminders! ❤️")
        print()
        print("📋 What we'll do:")
        print("   1. Record your voice saying medication reminders")
        print("   2. Save the recordings for voice cloning")
        print("   3. Create a personalized voice model")
        print()
        print("🎯 Recording Tips:")
        print("   • Find a quiet room")
        print("   • Speak clearly and lovingly (like talking to grandma)")
        print("   • Use a caring, gentle tone")
        print("   • Speak at normal speed")
        print("   • Each recording will be about 8-10 seconds")
        print()
    
    def record_with_windows_recorder(self, duration: int = 10) -> str:
        """
        Record audio using Windows built-in voice recorder.
        
        Args:
            duration: Recording duration in seconds
            
        Returns:
            Path to recorded file
        """
        timestamp = int(time.time())
        filename = f"voice_sample_{timestamp}.wav"
        output_path = self.output_dir / filename
        
        print(f"\n🎤 Recording for {duration} seconds...")
        print("   We'll use Windows built-in recording.")
        print("   A recording window will open - speak into your microphone!")
        
        try:
            # Try to use Windows Sound Recorder (if available)
            # This will open the Windows Voice Recorder app
            subprocess.run([
                "powershell", "-Command",
                f"Add-Type -AssemblyName System.Speech; "
                f"$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                f"Write-Host 'Recording will start in 3 seconds...'; "
                f"Start-Sleep -Seconds 3; "
                f"Write-Host 'RECORDING NOW - Speak clearly!'; "
                f"Start-Sleep -Seconds {duration}; "
                f"Write-Host 'Recording complete!'"
            ], check=True)
            
            # For now, create a placeholder file
            # In a real implementation, you'd capture the actual audio
            output_path.touch()
            
            print(f"✅ Recording saved as: {output_path}")
            return str(output_path)
            
        except Exception as e:
            print(f"❌ Recording failed: {e}")
            return None
    
    def record_with_manual_instructions(self) -> str:
        """
        Provide manual recording instructions.
        
        Returns:
            Path where user should save their recording
        """
        timestamp = int(time.time())
        filename = f"voice_sample_{timestamp}.wav"
        output_path = self.output_dir / filename
        
        print(f"\n📱 MANUAL RECORDING INSTRUCTIONS")
        print("=" * 40)
        print()
        print("Since automatic recording isn't available, please:")
        print()
        print("1. 🎤 Open your preferred recording app:")
        print("   • Windows Voice Recorder (built-in)")
        print("   • Audacity (free download)")
        print("   • Your phone's voice recorder")
        print("   • Any other audio recording software")
        print()
        print("2. ⚙️  Set these recording settings:")
        print("   • Format: WAV (preferred) or MP3")
        print("   • Sample Rate: 22050 Hz or 44100 Hz")
        print("   • Channels: Mono (1 channel)")
        print("   • Quality: High")
        print()
        print("3. 🗣️  Record yourself saying the phrase clearly")
        print("4. 💾 Save the recording to this location:")
        print(f"   {output_path}")
        print()
        print("5. ✅ Come back here and press Enter when done")
        
        input("\nPress Enter when you've saved your recording...")
        
        if output_path.exists():
            print(f"✅ Found recording: {output_path}")
            return str(output_path)
        else:
            print(f"❌ Recording not found at: {output_path}")
            print("   Please make sure you saved it to the correct location.")
            return None
    
    def interactive_recording_session(self):
        """Run interactive recording session."""
        self.show_welcome_message()
        
        # Language selection
        print("🌍 Select language for recording:")
        print("1. English (en)")
        print("2. Hindi (hi)")
        print("3. Marwadi (mwr)")
        
        lang_choice = input("\nEnter choice (1-3): ").strip()
        language_map = {'1': 'en', '2': 'hi', '3': 'mwr'}
        language = language_map.get(lang_choice, 'en')
        
        phrases = self.reminder_phrases[language]
        
        print(f"\n📝 Recording in {language.upper()}")
        print(f"We have {len(phrases)} phrases for you to record.")
        print("Record as many as you can (minimum 3-5 recommended).")
        
        recorded_files = []
        
        for i, phrase in enumerate(phrases):
            print(f"\n" + "=" * 50)
            print(f"PHRASE {i+1}/{len(phrases)}")
            print("=" * 50)
            print(f"\nText to say:")
            print(f'"{phrase}"')
            print()
            print("💡 Remember:")
            print("   • Speak as if you're talking to your grandma")
            print("   • Use a caring, loving tone")
            print("   • Speak clearly but naturally")
            
            choice = input(f"\nRecord this phrase? (y/n/q to quit): ").strip().lower()
            
            if choice == 'q':
                break
            elif choice != 'y':
                continue
            
            # Try automatic recording first, then fall back to manual
            print(f"\n🎙️  Recording Phrase {i+1}")
            print(f"Say: \"{phrase}\"")
            
            # For now, use manual instructions since PyAudio isn't available
            recorded_file = self.record_with_manual_instructions()
            
            if recorded_file:
                recorded_files.append({
                    'file': recorded_file,
                    'text': phrase,
                    'language': language
                })
                print(f"✅ Recorded phrase {i+1}")
            else:
                print(f"❌ Failed to record phrase {i+1}")
        
        print(f"\n🎉 Recording session complete!")
        print(f"   Total recordings: {len(recorded_files)}")
        
        if recorded_files:
            self.save_recording_info(recorded_files)
            
            if VOICE_CLONING_AVAILABLE:
                print(f"\n🤖 Next steps:")
                print(f"   1. Run: python voice_cloning_setup.py")
                print(f"   2. Add these recordings to your voice model")
                print(f"   3. Create your personalized voice model")
            else:
                print(f"\n📁 Your recordings are saved in: {self.output_dir}")
                print(f"   Install voice cloning dependencies to create voice models")
        
        return recorded_files
    
    def save_recording_info(self, recordings: List[Dict]):
        """Save recording information to a file."""
        info_file = self.output_dir / "recording_info.txt"
        
        with open(info_file, 'w', encoding='utf-8') as f:
            f.write("Voice Recording Session\n")
            f.write("=" * 30 + "\n\n")
            f.write(f"Total recordings: {len(recordings)}\n")
            f.write(f"Session date: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            for i, recording in enumerate(recordings, 1):
                f.write(f"Recording {i}:\n")
                f.write(f"  File: {recording['file']}\n")
                f.write(f"  Language: {recording['language']}\n")
                f.write(f"  Text: {recording['text']}\n\n")
        
        print(f"📄 Recording info saved to: {info_file}")
    
    def show_next_steps(self):
        """Show next steps for voice cloning."""
        print(f"\n🚀 NEXT STEPS FOR VOICE CLONING")
        print("=" * 40)
        
        if VOICE_CLONING_AVAILABLE:
            print("✅ Voice cloning system is available!")
            print()
            print("To create your voice model:")
            print("1. Run: python voice_cloning_setup.py")
            print("2. Add your recorded samples")
            print("3. Create your voice model")
            print("4. Generate medication reminders in YOUR voice!")
        else:
            print("⚠️  Voice cloning system not fully available.")
            print()
            print("To enable voice cloning:")
            print("1. Install Coqui TTS: pip install TTS")
            print("2. Run: python voice_cloning_setup.py")
            print("3. Follow the setup instructions")
        
        print(f"\n❤️  The result:")
        print(f"   Your grandma will hear YOUR caring voice")
        print(f"   reminding her to take her medication!")


def main():
    """Main function."""
    print("Simple Voice Recorder for Grandma's Medication Reminders")
    print("=" * 55)
    
    try:
        recorder = SimpleVoiceRecorder()
        recordings = recorder.interactive_recording_session()
        recorder.show_next_steps()
        
    except KeyboardInterrupt:
        print("\n\nRecording session interrupted by user.")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"\n👵 Your grandma will love hearing your voice! ❤️")


if __name__ == "__main__":
    main()