#!/usr/bin/env python3
"""
Demo script for TTS engine functionality.
"""

import os
import tempfile
from voice_reminder_system.audio.tts_engine import SpeechSynthesizer, VoiceParameters


def main():
    """Demo the TTS functionality."""
    print("Voice Reminder System - TTS Engine Demo")
    print("=" * 40)
    
    # Initialize synthesizer
    try:
        synthesizer = SpeechSynthesizer()
        print("✓ TTS Engine initialized successfully")
    except Exception as e:
        print(f"✗ Failed to initialize TTS engine: {e}")
        return
    
    # Get available voices
    try:
        voices = synthesizer.get_available_voices()
        print(f"✓ Found {len(voices)} available voices:")
        for i, voice in enumerate(voices[:3]):  # Show first 3 voices
            print(f"  {i+1}. {voice['name']} (ID: {voice['id']})")
    except Exception as e:
        print(f"✗ Failed to get voices: {e}")
    
    # Test basic synthesis
    print("\nTesting basic speech synthesis...")
    test_texts = {
        'en': "Hello! This is a test of the voice synthesis system.",
        'hi': "नमस्ते! यह आवाज संश्लेषण प्रणाली का परीक्षण है।",
        'mwr': "नमस्कार! यो आवाज संश्लेषण प्रणाली रो परीक्षण है।"
    }
    
    for language, text in test_texts.items():
        try:
            print(f"\nTesting {language.upper()} synthesis...")
            
            # Test with default parameters
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
                output_file = synthesizer.synthesize(
                    text=text,
                    language=language,
                    output_file=tmp_file.name
                )
                
                if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                    print(f"✓ Generated audio file: {output_file}")
                    print(f"  File size: {os.path.getsize(output_file)} bytes")
                    
                    # Clean up
                    os.unlink(output_file)
                else:
                    print(f"✗ Failed to generate audio file")
                    
        except Exception as e:
            print(f"✗ Synthesis failed for {language}: {e}")
    
    # Test voice parameter modification
    print("\nTesting voice parameter modification...")
    try:
        # Test with different parameters
        params = VoiceParameters(
            rate=150,  # Slower speech
            volume=0.8,  # Slightly quieter
            pitch=0.0  # Normal pitch (pitch modification not supported in pyttsx3)
        )
        
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            output_file = synthesizer.synthesize(
                text="This is a test with modified voice parameters.",
                language='en',
                voice_params=params,
                output_file=tmp_file.name
            )
            
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                print(f"✓ Generated audio with custom parameters: {output_file}")
                print(f"  Rate: {params.rate} WPM, Volume: {params.volume}")
                
                # Clean up
                os.unlink(output_file)
            else:
                print(f"✗ Failed to generate audio with custom parameters")
                
    except Exception as e:
        print(f"✗ Parameter modification test failed: {e}")
    
    # Test voice model creation
    print("\nTesting voice model creation...")
    try:
        params = VoiceParameters(rate=200, volume=0.9)
        voice_model = synthesizer.create_voice_model(params, 'en')
        
        print(f"✓ Created voice model:")
        print(f"  Model path: {voice_model.model_path}")
        print(f"  Language support: {voice_model.language_support}")
        print(f"  Quality score: {voice_model.quality_score}")
        
    except Exception as e:
        print(f"✗ Voice model creation failed: {e}")
    
    # Test synthesis capability
    print("\nTesting synthesis capability...")
    for language in ['en', 'hi', 'mwr']:
        try:
            result = synthesizer.test_synthesis(language)
            status = "✓ Working" if result else "✗ Failed"
            print(f"  {language.upper()}: {status}")
        except Exception as e:
            print(f"  {language.upper()}: ✗ Error - {e}")
    
    # Cleanup
    try:
        synthesizer.cleanup()
        print("\n✓ TTS engine cleaned up successfully")
    except Exception as e:
        print(f"\n✗ Cleanup failed: {e}")
    
    print("\nDemo completed!")


if __name__ == "__main__":
    main()