#!/usr/bin/env python3
"""Test PyAudio import and functionality."""

try:
    import pyaudio
    print("✓ PyAudio imported successfully")
    
    # Test PyAudio initialization
    audio = pyaudio.PyAudio()
    print("✓ PyAudio initialized successfully")
    
    # Get device count
    device_count = audio.get_device_count()
    print(f"✓ Found {device_count} audio devices")
    
    # List input devices
    input_devices = []
    for i in range(device_count):
        device_info = audio.get_device_info_by_index(i)
        if device_info['maxInputChannels'] > 0:
            input_devices.append(device_info)
    
    print(f"✓ Found {len(input_devices)} input devices")
    for device in input_devices[:3]:  # Show first 3
        print(f"  - {device['name']}")
    
    audio.terminate()
    print("✓ PyAudio test completed successfully")
    
except ImportError as e:
    print(f"✗ PyAudio import failed: {e}")
except Exception as e:
    print(f"✗ PyAudio test failed: {e}")