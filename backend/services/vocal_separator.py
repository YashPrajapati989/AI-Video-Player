#vocal_separator.py
import os
import subprocess
import shutil

class VocalSeparator:
    def __init__(self):
        print(">>> VocalSeparator initialized.")

    def separate(self, audio_path):
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        print(f">>> Running Demucs separation on {audio_path}...")
        output_dir = "separated"
        os.makedirs(output_dir, exist_ok=True)
        
        # Run demucs command
        # Syntax: demucs -o [output_dir] [audio_path]
        try:
            # We use --two-stems=vocals to get just vocals and background (no drums/bass separately)
            cmd = ["demucs", "--two-stems", "vocals", "-o", output_dir, audio_path]
            subprocess.run(cmd, check=True)
            
            # Demucs creates a subfolder structure: separated/htdemucs/[filename]/...
            filename = os.path.splitext(os.path.basename(audio_path))[0]
            track_folder = os.path.join(output_dir, "htdemucs", filename)
            
            vocals_path = os.path.join(track_folder, "vocals.wav")
            background_path = os.path.join(track_folder, "no_vocals.wav")
            
            if not os.path.exists(vocals_path):
                # Fallback if structure is different
                return audio_path, None
                
            return vocals_path, background_path
            
        except Exception as e:
            print(f"!!! Separation failed: {e}")
            return audio_path, None
