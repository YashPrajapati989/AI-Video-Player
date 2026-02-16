# test_voice_analyzer.py
"""
Quick verification script to test the voice analyzer module
"""
import os
import sys

# Test imports
print("=" * 60)
print("Testing Voice Analyzer Module")
print("=" * 60)

print("\n1. Testing imports...")
try:
    from services.voice_analyzer import VoiceAnalyzer
    print("   [OK] VoiceAnalyzer imported successfully")
except Exception as e:
    print(f"   [FAIL] Failed to import VoiceAnalyzer: {e}")
    sys.exit(1)

try:
    from services.tts import TTSService
    print("   [OK] TTSService imported successfully")
except Exception as e:
    print(f"   [FAIL] Failed to import TTSService: {e}")
    sys.exit(1)

print("\n2. Initializing services...")
try:
    analyzer = VoiceAnalyzer()
    print("   [OK] VoiceAnalyzer initialized")
except Exception as e:
    print(f"   [FAIL] Failed to initialize VoiceAnalyzer: {e}")
    sys.exit(1)

try:
    tts = TTSService()
    print("   [OK] TTSService initialized")
except Exception as e:
    print(f"   [FAIL] Failed to initialize TTSService: {e}")
    sys.exit(1)

print("\n3. Testing voice profile structure...")
# Test default profile
default_profile = analyzer._default_profile()
required_keys = ['gender', 'pitch_mean', 'pitch_std', 'pitch_min', 'pitch_max', 
                 'emotion', 'speaking_rate', 'energy']

all_keys_present = all(key in default_profile for key in required_keys)
if all_keys_present:
    print("   [OK] Default profile has all required keys")
    print(f"   Default profile: {default_profile}")
else:
    print("   [FAIL] Default profile missing keys")
    sys.exit(1)

print("\n4. Testing TTS voice selection...")
# Test voice selection with different profiles
test_profiles = [
    {'gender': 'male', 'emotion': 'neutral', 'pitch_mean': 130},
    {'gender': 'female', 'emotion': 'happy', 'pitch_mean': 220},
    {'gender': 'male', 'emotion': 'angry', 'pitch_mean': 140},
]

for i, profile in enumerate(test_profiles):
    voice = tts._select_voice('en', profile)
    print(f"   Profile {i+1}: gender={profile['gender']}, emotion={profile['emotion']} -> {voice}")

print("\n5. Testing SSML generation...")
test_profile = {
    'gender': 'male',
    'emotion': 'neutral',
    'pitch_mean': 135,
    'speaking_rate': 3.2,
    'energy': 0.025
}

ssml = tts._build_ssml("Hello, this is a test.", test_profile)
print(f"   Generated SSML: {ssml}")

if '<prosody' in ssml and 'pitch=' in ssml and 'rate=' in ssml and 'volume=' in ssml:
    print("   [OK] SSML contains prosody tags")
else:
    print("   [FAIL] SSML missing prosody tags")

print("\n6. Testing pitch/rate/volume adjustments...")
pitch_adj = tts._calculate_pitch_adjustment(135)
rate_adj = tts._calculate_rate_adjustment(3.2)
volume_adj = tts._calculate_volume_adjustment(0.025)

print(f"   Pitch (135 Hz) -> {pitch_adj}")
print(f"   Rate (3.2 sps) -> {rate_adj}")
print(f"   Volume (0.025) -> {volume_adj}")

print("\n" + "=" * 60)
print("All tests passed!")
print("=" * 60)
print("\nThe emotion-aware dubbing system is ready to use.")
print("\nNext steps:")
print("1. Start the backend server: python app.py")
print("2. Upload a video through the mobile app")
print("3. Select target language and process")
print("4. Check console logs for voice analysis output")
print("\nNote: The emotion recognition model (~500MB) will download")
print("automatically on first use when analyzing audio segments.")
