#!/usr/bin/env python3
"""
Windows Voice Recording Script

This script uses Windows built-in capabilities to record voice samples
for voice cloning. It provides a simple interface for recording your voice.
"""

import os
import time
import subprocess
import tempfile
from pathlib import Path


class WindowsVoiceRecorder:
    """Voice recorder using Windows built-in capabilities."""
    
    def __init__(self):
        """Initialize the Windows voice recorder."""
        self.output_dir = Path("my_voice_recordings")
        self.output_dir.mkdir(exist_ok=True)
    
    def check_recording_capability(self):
        """Check if we can record audio on Windows."""
        try:
            # Check if we have access to Windows Media Format SDK
            result = subprocess.run([
                "powershell", "-Command",
                "Get-WmiObject -Class Win32_SoundDevice | Select-Object Name"
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and result.stdout.strip():
                print("✅ Audio devices detected")
                return True
            else:
                print("❌ No audio devices found")
                return False
                
        except Exception as e:
            print(f"❌ Cannot check audio devices: {e}")
            return False
    
    def record_with_powershell(self, duration: int, output_file: str):
        """
        Record audio using PowerShell and Windows Media Format SDK.
        
        Args:
            duration: Recording duration in seconds
            output_file: Output file path
        """
        powershell_script = f'''
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public class WinMM {{
    [DllImport("winmm.dll", EntryPoint="mciSendStringA", CharSet=CharSet.Ansi)]
    public static extern int mciSendString(string lpstrCommand, string lpstrReturnString, int uReturnLength, int hwndCallback);
}}
"@

Write-Host "🎤 Starting recording for {duration} seconds..."
Write-Host "Speak clearly into your microphone!"

# Start recording
[WinMM]::mciSendString("open new Type waveaudio Alias recsound", "", 0, 0)
[WinMM]::mciSendString("record recsound", "", 0, 0)

Write-Host "🔴 RECORDING NOW - Speak your message!"
Start-Sleep -Seconds {duration}

# Stop recording and save
[WinMM]::mciSendString("stop recsound", "", 0, 0)
[WinMM]::mciSendString("save recsound {output_file}", "", 0, 0)
[WinMM]::mciSendString("close recsound", "", 0, 0)

Write-Host "✅ Recording saved to: {output_file}"
'''
        
        try:
            result = subprocess.run([
                "powershell", "-Command", powershell_script
            ], capture_output=True, text=True, timeout=duration + 10)
            
            if result.returncode == 0:
                print("✅ Recording completed successfully")
                return True
            else:
                print(f"❌ Recording failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print("❌ Recording timed out")
            return False
        except Exception as e:
            print(f"❌ Recording error: {e}")
            return False
    
    def record_voice_sample(self, text: str, language: str, duration: int = 8):
        """
        Record a voice sample.
        
        Args:
            text: Text to be spoken
            language: Language code
            duration: Recording duration in seconds
            
        Returns:
            Path to recorded file if successful
        """
        timestamp = int(time.time())
        filename = f"voice_sample_{language}_{timestamp}.wav"
        output_path = self.output_dir / filename
        
        print(f"\n" + "=" * 60)
        print(f"🎙️  RECORDING VOICE SAMPLE")
        print("=" * 60)
        print(f"\nText to say:")
        print(f'"{text}"')
        print(f"\nLanguage: {language.upper()}")
        print(f"Duration: {duration} seconds")
        print()
        print("💡 Tips:")
        print("   • Speak as if talking to your grandma")
        print("   • Use a caring, gentle tone")
        print("   • Speak clearly and naturally")
        print("   • Make sure you're in a quiet room")
        
        input("\nPress Enter when ready to record...")
        
        # Countdown
        for i in range(3, 0, -1):
            print(f"Starting in {i}...")
            time.sleep(1)
        
        # Record using PowerShell
        success = self.record_with_powershell(duration, str(output_path))
        
        if success and output_path.exists() and output_path.stat().st_size > 0:
            print(f"✅ Recording saved: {output_path}")
            print(f"   File size: {output_path.stat().st_size} bytes")
            return str(output_path)
        else:
            print(f"❌ Recording failed or file is empty")
            return None
    
    def interactive_recording_session(self):
        """Run interactive recording session."""
        print("🎙️  Windows Voice Recording for Grandma's Reminders")
        print("=" * 55)
        
        if not self.check_recording_capability():
            print("\n❌ Cannot access audio recording capabilities.")
            print("   Please ensure:")
            print("   • Your microphone is connected and working")
            print("   • Windows has permission to access your microphone")
            print("   • No other applications are using the microphone")
            return []
        
        # Sample phrases for recording
        phrases = {
            'en': [
                "Good morning, Grandma! It's time to take your blood pressure medication.",
                "Don't forget to take your heart medicine with breakfast.",
                "Time for your evening pills. Please take them with water.",
                "Your diabetes medication is due now. Take it after your meal.",
                "Remember to take your vitamin supplements today, Grandma."
            ],
            'hi': [
                "सुप्रभात दादी जी! आपके ब्लड प्रेशर की दवा का समय हो गया है।",
                "नाश्ते के साथ अपनी हृदय की दवा लेना न भूलें।",
                "शाम की गोलियों का समय है। कृपया इन्हें पानी के साथ लें।",
                "आपकी डायबिटीज की दवा अब लेनी है। खाने के बाद लें।",
                "आज अपने विटामिन सप्लीमेंट लेना याद रखें, दादी जी।"
            ]
        }
        
        # Language selection
        print("\n🌍 Select language:")
        print("1. English")
        print("2. Hindi")
        
        choice = input("Enter choice (1-2): ").strip()
        language = 'en' if choice == '1' else 'hi'
        
        selected_phrases = phrases[language]
        recorded_files = []
        
        print(f"\n📝 Recording {language.upper()} phrases")
        print(f"We have {len(selected_phrases)} phrases to record.")
        
        for i, phrase in enumerate(selected_phrases):
            print(f"\n--- Phrase {i+1}/{len(selected_phrases)} ---")
            
            record_choice = input(f"Record this phrase? (y/n/q to quit): ").strip().lower()
            
            if record_choice == 'q':
                break
            elif record_choice != 'y':
                continue
            
            recorded_file = self.record_voice_sample(phrase, language)
            
            if recorded_file:
                recorded_files.append({
                    'file': recorded_file,
                    'text': phrase,
                    'language': language
                })
                print(f"✅ Successfully recorded phrase {i+1}")
            else:
                print(f"❌ Failed to record phrase {i+1}")
                retry = input("Try again? (y/n): ").strip().lower()
                if retry == 'y':
                    recorded_file = self.record_voice_sample(phrase, language)
                    if recorded_file:
                        recorded_files.append({
                            'file': recorded_file,
                            'text': phrase,
                            'language': language
                        })
        
        print(f"\n🎉 Recording session complete!")
        print(f"   Total recordings: {len(recorded_files)}")
        print(f"   Saved in: {self.output_dir}")
        
        return recorded_files


def main():
    """Main function."""
    try:
        recorder = WindowsVoiceRecorder()
        recordings = recorder.interactive_recording_session()
        
        if recordings:
            print(f"\n🚀 Next Steps:")
            print(f"   1. Your voice samples are ready!")
            print(f"   2. Run: python voice_cloning_setup.py")
            print(f"   3. Add these recordings to create your voice model")
            print(f"   4. Generate medication reminders in YOUR voice!")
            print(f"\n❤️  Your grandma will love hearing your caring voice!")
        else:
            print(f"\n📝 No recordings were made.")
            print(f"   You can try again or use alternative recording methods.")
        
    except KeyboardInterrupt:
        print("\n\nRecording interrupted by user.")
    except Exception as e:
        print(f"\nError: {e}")


if __name__ == "__main__":
    main()