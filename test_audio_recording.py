#!/usr/bin/env python3
"""
Test audio recording functionality.
"""

def test_pyaudio():
    """Test PyAudio functionality."""
    try:
        import pyaudio
        print("✅ PyAudio imported successfully")
        
        # Initialize PyAudio
        p = pyaudio.PyAudio()
        print("✅ PyAudio initialized")
        
        # Get device count
        device_count = p.get_device_count()
        print(f"✅ Found {device_count} audio devices")
        
        # List input devices
        input_devices = []
        for i in range(device_count):
            try:
                device_info = p.get_device_info_by_index(i)
                if device_info['maxInputChannels'] > 0:
                    input_devices.append(device_info)
                    print(f"   📱 Device {i}: {device_info['name']}")
                    print(f"      Channels: {device_info['maxInputChannels']}")
                    print(f"      Sample Rate: {device_info['defaultSampleRate']:.0f} Hz")
            except Exception as e:
                print(f"   ❌ Error getting device {i}: {e}")
        
        print(f"✅ Found {len(input_devices)} input devices")
        
        # Test basic recording setup (don't actually record)
        if input_devices:
            try:
                stream = p.open(
                    format=pyaudio.paInt16,
                    channels=1,
                    rate=22050,
                    input=True,
                    frames_per_buffer=1024
                )
                print("✅ Audio stream opened successfully")
                stream.close()
                print("✅ Audio stream closed successfully")
            except Exception as e:
                print(f"❌ Failed to open audio stream: {e}")
        
        p.terminate()
        print("✅ PyAudio terminated successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ PyAudio import failed: {e}")
        return False
    except Exception as e:
        print(f"❌ PyAudio test failed: {e}")
        return False


def test_voice_recorder():
    """Test the voice recorder from our system."""
    try:
        from voice_reminder_system.audio.processor import AudioRecorder
        print("✅ AudioRecorder imported successfully")
        
        recorder = AudioRecorder(sample_rate=22050, channels=1)
        print("✅ AudioRecorder initialized successfully")
        
        devices = recorder.get_input_devices()
        print(f"✅ Found {len(devices)} input devices through AudioRecorder")
        
        for device in devices[:3]:  # Show first 3
            print(f"   📱 {device['name']}")
        
        return True
        
    except Exception as e:
        print(f"❌ AudioRecorder test failed: {e}")
        return False


def main():
    """Main test function."""
    print("🎤 Audio Recording System Test")
    print("=" * 40)
    
    pyaudio_works = test_pyaudio()
    print()
    
    if pyaudio_works:
        recorder_works = test_voice_recorder()
        print()
        
        if recorder_works:
            print("🎉 Audio recording system is ready!")
            print("   You can now record voice samples for voice cloning.")
            print("   Run: python voice_cloning_setup.py")
        else:
            print("⚠️  AudioRecorder has issues, but PyAudio works.")
            print("   You may need to debug the AudioRecorder class.")
    else:
        print("❌ PyAudio is not working properly.")
        print("   Voice recording will not be available.")
        print("   Try: conda install pyaudio")


if __name__ == "__main__":
    main()