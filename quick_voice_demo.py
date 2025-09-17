#!/usr/bin/env python3
"""
Quick Voice Cloning Demo

This script demonstrates the voice cloning functionality without requiring
the full Coqui TTS download. It shows you how the system works.
"""

import os
import tempfile
from pathlib import Path

def demo_voice_cloning_system():
    """Demonstrate the voice cloning system."""
    print("🎙️  VOICE CLONING SYSTEM DEMO")
    print("=" * 40)
    
    try:
        from voice_reminder_system.audio.voice_cloning import VoiceCloneManager
        
        # Create demo directory
        demo_dir = Path("voice_demo")
        demo_dir.mkdir(exist_ok=True)
        
        # Initialize voice clone manager
        print("📋 Initializing voice cloning system...")
        manager = VoiceCloneManager(str(demo_dir))
        
        # Show system status
        status = manager.get_status()
        print(f"\n📊 System Status:")
        print(f"   Advanced Voice Cloning: {'✅' if status['available'] else '❌'}")
        print(f"   Voice Samples: {status['voice_samples']}")
        print(f"   Voice Models: {status['voice_models']}")
        print(f"   Supported Languages: {', '.join(status['supported_languages'])}")
        
        if not status['available']:
            print(f"\n💡 To enable advanced voice cloning:")
            print(f"   1. Install Coqui TTS: pip install TTS")
            print(f"   2. Accept the license when prompted")
            print(f"   3. Wait for model download (1.87GB)")
        
        # Show sample medication reminders
        print(f"\n💊 Sample Medication Reminders:")
        print(f"   (These would be generated in YOUR voice)")
        
        sample_reminders = [
            "Good morning, Grandma! Time to take your blood pressure medication.",
            "Don't forget your heart medicine with breakfast.",
            "Your evening pills are ready. Please take them with water.",
            "Time for your diabetes medication after your meal."
        ]
        
        for i, reminder in enumerate(sample_reminders, 1):
            print(f"   {i}. {reminder}")
        
        # Show workflow
        print(f"\n🔄 Voice Cloning Workflow:")
        print(f"   1. Record 5-8 voice samples (medication reminders)")
        print(f"   2. System creates your personal voice model")
        print(f"   3. Generate reminders in YOUR voice")
        print(f"   4. Grandma hears YOUR voice, not a robot!")
        
        # Show file structure
        print(f"\n📁 Generated Files Structure:")
        print(f"   my_voice_model/")
        print(f"   ├── recordings/           # Your voice recordings")
        print(f"   ├── models/              # Your voice model")
        print(f"   └── medication_reminders/ # Generated reminders")
        print(f"       ├── en/              # English reminders")
        print(f"       ├── hi/              # Hindi reminders")
        print(f"       └── mwr/             # Marwadi reminders")
        
        print(f"\n🎯 Next Steps:")
        if status['available']:
            print(f"   ✅ Run: python voice_cloning_setup.py")
            print(f"   ✅ Follow the interactive setup")
            print(f"   ✅ Record your voice samples")
            print(f"   ✅ Create your voice model")
        else:
            print(f"   1. Install TTS: pip install TTS")
            print(f"   2. Run: python voice_cloning_setup.py")
            print(f"   3. Accept license and wait for download")
            print(f"   4. Record your voice samples")
        
        print(f"\n❤️  The Result:")
        print(f"   Your grandma will hear YOUR caring voice")
        print(f"   reminding her to take her medication!")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print(f"   Please ensure the voice reminder system is properly installed")
    except Exception as e:
        print(f"❌ Error: {e}")


def show_voice_recording_tips():
    """Show tips for recording good voice samples."""
    print(f"\n🎤 VOICE RECORDING TIPS")
    print(f"=" * 30)
    
    tips = [
        "🔇 Record in a quiet room (no background noise)",
        "🎙️ Speak 6-12 inches from your microphone",
        "💬 Use a caring, gentle tone (like talking to grandma)",
        "⏱️ Each recording should be 5-10 seconds long",
        "🗣️ Speak clearly and at normal speed",
        "❤️ Put emotion in your voice - show you care",
        "🔄 Record multiple takes if needed",
        "📱 Use a good quality microphone if available"
    ]
    
    for tip in tips:
        print(f"   {tip}")
    
    print(f"\n📝 Sample Phrases to Practice:")
    practice_phrases = [
        "Good morning, Grandma! Time for your medication.",
        "Don't forget to take your pills with water.",
        "Your evening medicine is ready, Grandma.",
        "Please take your heart medication now."
    ]
    
    for i, phrase in enumerate(practice_phrases, 1):
        print(f"   {i}. \"{phrase}\"")


def main():
    """Main demo function."""
    print("Voice Cloning Demo for Grandma's Medication Reminders")
    print("=" * 55)
    
    demo_voice_cloning_system()
    show_voice_recording_tips()
    
    print(f"\n🚀 Ready to get started?")
    print(f"   Run: python voice_cloning_setup.py")
    print(f"\n👵 Your grandma will love hearing your voice! ❤️")


if __name__ == "__main__":
    main()