import torch
import torchaudio
import os

print(f"Torchaudio version: {torchaudio.__version__}")
try:
    # Create dummy audio
    waveform = torch.randn(1, 16000)
    sample_rate = 16000
    path = "test_audio.wav"
    
    print("Attempting to save audio...")
    torchaudio.save(path, waveform, sample_rate)
    print("Audio saved successfully!")
    
    if os.path.exists(path):
        os.remove(path)
        
except Exception as e:
    print(f"Error saving audio: {e}")
