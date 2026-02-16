import os
import sys

# Ensure backend directory is in path
sys.path.append(os.getcwd())

try:
    print(">>> Testing Imports...")
    # Core
    import moviepy.editor as mp
    from deep_translator import GoogleTranslator
    import edge_tts
    import librosa
    import soundfile
    import numpy
    
    # Internal Services
    from services.speech_to_text import SpeechToText
    from services.translator import Translator
    from services.tts import TTSService
    from services.audio_processor import AudioProcessor
    from services.time_sync import TimeSync

    print(">>> Initializing Services...")
    translator = Translator()
    tts = TTSService()
    audio = AudioProcessor()
    time_sync = TimeSync()
    
    print(">>> Testing Torchaudio/Demucs capability...")
    # Quick check if torchaudio loads without torchcodec error
    import torchaudio
    print(f"Torchaudio version: {torchaudio.__version__}")
    
    print(">>> Verification Successful!")
    
except Exception as e:
    print(f"!!! Verification Failed: {e}")
    sys.exit(1)
