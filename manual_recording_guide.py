#!/usr/bin/env python3
"""
Manual Recording Guide for Voice Cloning

This script provides step-by-step instructions for manually recording
voice samples that can be used for voice cloning.
"""

import os
import time
from pathlib import Path


def show_recording_guide():
    """Show comprehensive recording guide."""
    print("🎙️  MANUAL VOICE RECORDING GUIDE")
    print("=" * 50)
    print()
    print("Since automatic recording isn't working, let's record manually!")
    print("This will still create an amazing voice model for grandma. ❤️")
    print()
    
    print("📱 STEP 1: Choose Your Recording Method")
    print("-" * 40)
    print("Option A: Windows Voice Recorder (Recommended)")
    print("   • Press Windows key + R")
    print("   • Type 'ms-windows-store://pdp/?productid=9wzdncrfhwkn'")
    print("   • Or search 'Voice Recorder' in Start menu")
    print()
    print("Option B: Use Your Phone")
    print("   • Open voice recorder app on your phone")
    print("   • Record and transfer files to computer")
    print()
    print("Option C: Online Voice Recorder")
    print("   • Go to: https://online-voice-recorder.com")
    print("   • Record directly in your browser")
    print()
    
    print("⚙️  STEP 2: Recording Settings")
    print("-" * 40)
    print("• Format: WAV (preferred) or MP3")
    print("• Quality: High/Best quality available")
    print("• Duration: 8-12 seconds per phrase")
    print("• Environment: Quiet room, no background noise")
    print()
    
    print("🎯 STEP 3: Recording Tips")
    print("-" * 40)
    print("• Speak as if you're talking directly to your grandma")
    print("• Use a caring, gentle, loving tone")
    print("• Speak clearly but naturally (not robotic)")
    print("• Keep consistent volume and pace")
    print("• Sit 6-12 inches from microphone")
    print("• Record in the same quiet location")
    print()


def show_phrases_to_record():
    """Show the phrases that should be recorded."""
    phrases = {
        'English': [
            "Good morning, Grandma! It's time to take your blood pressure medication.",
            "Don't forget to take your heart medicine with breakfast, Grandma.",
            "Time for your evening pills. Please take them with water.",
            "Your diabetes medication is due now. Take it after your meal.",
            "Remember to take your vitamin supplements today, Grandma.",
            "It's medication time! Please take your prescribed pills now.",
            "Good evening, Grandma! Time for your nighttime medication.",
            "Your morning dose is ready. Please take it with care, Grandma."
        ],
        'Hindi': [
            "सुप्रभात दादी जी! आपके ब्लड प्रेशर की दवा का समय हो गया है।",
            "नाश्ते के साथ अपनी हृदय की दवा लेना न भूलें, दादी जी।",
            "शाम की गोलियों का समय है। कृपया इन्हें पानी के साथ लें।",
            "आपकी डायबिटीज की दवा अब लेनी है। खाने के बाद लें।",
            "आज अपने विटामिन सप्लीमेंट लेना याद रखें, दादी जी।",
            "दवा का समय हो गया! कृपया अपनी निर्धारित गोलियां अब लें।",
            "शुभ संध्या दादी जी! रात की दवा का समय है।",
            "आपकी सुबह की खुराक तैयार है। कृपया सावधानी से लें, दादी जी।"
        ],
        'Marwadi': [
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
    
    print("📝 STEP 4: Phrases to Record")
    print("-" * 40)
    print("Record at least 5-8 phrases. More is better!")
    print("Choose the language(s) your grandma understands:")
    print()
    
    for language, phrase_list in phrases.items():
        print(f"🗣️  {language} Phrases:")
        for i, phrase in enumerate(phrase_list, 1):
            print(f"   {i}. \"{phrase}\"")
        print()


def show_file_organization():
    """Show how to organize recorded files."""
    print("📁 STEP 5: File Organization")
    print("-" * 40)
    print("Create this folder structure:")
    print()
    print("my_voice_recordings/")
    print("├── english/")
    print("│   ├── sample_01_en.wav")
    print("│   ├── sample_02_en.wav")
    print("│   └── ...")
    print("├── hindi/")
    print("│   ├── sample_01_hi.wav")
    print("│   ├── sample_02_hi.wav")
    print("│   └── ...")
    print("└── marwadi/")
    print("    ├── sample_01_mwr.wav")
    print("    ├── sample_02_mwr.wav")
    print("    └── ...")
    print()
    print("💡 Naming Convention:")
    print("   sample_[number]_[language].wav")
    print("   Example: sample_01_en.wav, sample_02_hi.wav")
    print()


def create_folder_structure():
    """Create the recommended folder structure."""
    base_dir = Path("my_voice_recordings")
    
    folders = [
        base_dir / "english",
        base_dir / "hindi", 
        base_dir / "marwadi"
    ]
    
    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)
    
    print(f"✅ Created folder structure at: {base_dir.absolute()}")
    
    # Create a README file with instructions
    readme_content = """Voice Recording Instructions
============================

This folder is for your voice recordings that will be used to create
a personalized voice model for grandma's medication reminders.

Folder Structure:
- english/   - English voice samples
- hindi/     - Hindi voice samples  
- marwadi/   - Marwadi voice samples

File Naming:
- sample_01_en.wav, sample_02_en.wav, etc.
- sample_01_hi.wav, sample_02_hi.wav, etc.
- sample_01_mwr.wav, sample_02_mwr.wav, etc.

Recording Tips:
- Use a quiet room
- Speak clearly and lovingly
- 8-12 seconds per recording
- WAV format preferred
- High quality settings

Next Steps:
1. Record 5-8 voice samples
2. Save them in the appropriate language folder
3. Run: python voice_cloning_setup.py
4. Add your recordings to create voice model
"""
    
    readme_file = base_dir / "README.txt"
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"📄 Instructions saved to: {readme_file}")


def show_next_steps():
    """Show next steps after recording."""
    print("🚀 STEP 6: After Recording")
    print("-" * 40)
    print("Once you have recorded 5-8 voice samples:")
    print()
    print("1. ✅ Organize files in the folder structure")
    print("2. 🎧 Listen to each recording to ensure quality")
    print("3. 🤖 Run: python voice_cloning_setup.py")
    print("4. 📁 Add your recordings to the voice cloning system")
    print("5. 🎭 Create your personalized voice model")
    print("6. 💊 Generate medication reminders in YOUR voice!")
    print()
    print("❤️  The Result:")
    print("   Your grandma will hear YOUR caring voice")
    print("   reminding her to take her medication!")
    print()


def interactive_guide():
    """Run interactive recording guide."""
    print("Manual Voice Recording Guide for Grandma's Reminders")
    print("=" * 55)
    
    while True:
        print("\n📋 What would you like to do?")
        print("1. Show recording setup guide")
        print("2. Show phrases to record")
        print("3. Create folder structure")
        print("4. Show file organization")
        print("5. Show next steps")
        print("0. Exit")
        
        choice = input("\nEnter choice (0-5): ").strip()
        
        if choice == '0':
            break
        elif choice == '1':
            show_recording_guide()
        elif choice == '2':
            show_phrases_to_record()
        elif choice == '3':
            create_folder_structure()
        elif choice == '4':
            show_file_organization()
        elif choice == '5':
            show_next_steps()
        else:
            print("Invalid choice. Please try again.")
        
        input("\nPress Enter to continue...")
    
    print("\n🎉 Happy recording!")
    print("Your grandma will love hearing your voice! ❤️")


def main():
    """Main function."""
    try:
        interactive_guide()
    except KeyboardInterrupt:
        print("\n\nGuide interrupted by user.")
    except Exception as e:
        print(f"\nError: {e}")


if __name__ == "__main__":
    main()