#time_sync.py
import librosa
import soundfile as sf
import numpy as np
import os

class TimeSync:
    def __init__(self):
        print(">>> TimeSync Service initialized.")

    def match_duration(self, input_path, target_duration, output_path=None):
        """
        Time-stretch audio to match target duration using librosa
        Preserves pitch while changing speed
        """
        if not output_path:
            base, ext = os.path.splitext(input_path)
            output_path = f"{base}_stretched{ext}"

        try:
            # Load audio
            # sr=None preserves original sampling rate
            y, sr = librosa.load(input_path, sr=None)
            
            # Calculate current duration
            current_duration = len(y) / sr
            
            if current_duration == 0:
                 print("!!! Warning: Input audio has 0 duration.")
                 return input_path
            
            # Safety: Minimum duration check
            if target_duration < 0.1:
                print(f"    Warning: Target duration too short ({target_duration:.3f}s), setting to 0.1s minimum")
                target_duration = 0.1

            # Calculate stretch ratio
            # improved logic: ensure we don't stretch silence too much or extremely short segments
            stretch_ratio = current_duration / target_duration
            
            # Safety limits for stretching (0.4x to 2.5x)
            # Cap extreme stretching to prevent robotic/unnatural sound
            if stretch_ratio > 2.5:
                print(f"    Warning: Stretch ratio {stretch_ratio:.2f}x exceeds safe limit. Capping at 2.5x speedup.")
                stretch_ratio = 2.5
                target_duration = current_duration / 2.5
            elif stretch_ratio < 0.4:
                print(f"    Warning: Stretch ratio {stretch_ratio:.2f}x exceeds safe limit. Capping at 0.4x (2.5x slower).")
                stretch_ratio = 0.4
                target_duration = current_duration / 0.4
            
            print(f"    Time-stretching: {current_duration:.2f}s -> {target_duration:.2f}s (ratio: {stretch_ratio:.2f}x)")
            
            # Apply time stretching (preserves pitch)
            # rate > 1.0 speeds up, rate < 1.0 slows down
            y_stretched = librosa.effects.time_stretch(y, rate=stretch_ratio)
            
            # Trim or pad to exact duration to avoid rounding errors
            target_samples = int(target_duration * sr)
            if len(y_stretched) > target_samples:
                y_stretched = y_stretched[:target_samples]
            elif len(y_stretched) < target_samples:
                # Pad with silence
                y_stretched = np.pad(y_stretched, (0, target_samples - len(y_stretched)))
            
            # Save stretched audio
            sf.write(output_path, y_stretched, sr)
            
            return output_path
            
        except Exception as e:
            print(f"    Warning: Time-stretching failed: {e}")
            print(f"    Using original audio without time adjustment")
            return input_path
