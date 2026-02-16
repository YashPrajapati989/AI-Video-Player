#speech_to_text.py
import whisper
import os

class SpeechToText:
    def __init__(self, model_name="base"):
        print(f">>> Initializing Whisper model: {model_name}")
        self.model = whisper.load_model(model_name)

    def transcribe(self, audio_path):
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        print(f">>> Transcribing {audio_path}...")
        result = self.model.transcribe(audio_path)
        
        return result['text'], result['segments'], result.get('language', 'en')
