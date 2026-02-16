#audio_processor.py
import os
from moviepy.editor import VideoFileClip, AudioFileClip, CompositeAudioClip
import shutil

class AudioProcessor:
    def __init__(self):
        print(">>> AudioProcessor initialized (MoviePy).")

    def extract_audio(self, video_path, output_audio_path):
        print(f">>> Extracting audio from {video_path}...")
        try:
            with VideoFileClip(video_path) as video:
                audio = video.audio
                audio.write_audiofile(output_audio_path, codec='pcm_s16le', logger=None)
        except Exception as e:
            print(f"!!! Error extracting audio: {e}")
            raise

    def create_dubbed_track(self, original_video, dubbed_segments, output_path, background_audio_path=None):
        """
        Creates a final audio track by mixing dubbed segments and background audio.
        dubbed_segments: list of {'start': float, 'end': float, 'audio_path': str}
        """
        print(f">>> Creating dubbed track with {len(dubbed_segments)} segments...")
        
        try:
            audio_clips = []

            # 1. Background Audio
            if background_audio_path and os.path.exists(background_audio_path):
                print(f">>> Loading background audio: {background_audio_path}")
                bg_clip = AudioFileClip(background_audio_path)
                # Ensure background audio matches video duration logic if needed, 
                # but usually vocal separator gives full length.
                audio_clips.append(bg_clip)
            else:
                 print(">>> No background audio provided. Dubbing will be clean.")

            # 2. Dubbed Segments
            for seg in dubbed_segments:
                if os.path.exists(seg['audio_path']):
                    clip = AudioFileClip(seg['audio_path'])
                    # Set start time for the audio clip
                    clip = clip.set_start(seg['start'])
                    audio_clips.append(clip)
            
            if audio_clips:
                final_audio = CompositeAudioClip(audio_clips)
                final_audio.write_audiofile(output_path, fps=44100, logger=None)
            else:
                print("!!! No audio clips to mix!")
                # Create a silent file or handle error?
                # For now create 1s silent to avoid crash
                from moviepy.audio.AudioClip import AudioClip
                silent = AudioClip(lambda t: 0, duration=1)
                silent.write_audiofile(output_path, fps=44100, logger=None)

        except Exception as e:
            print(f"!!! Error creating dubbed track: {e}")
            raise

    def overlay_audio(self, video_path, audio_path, output_path):
        print(f">>> Overlaying audio {audio_path} onto {video_path}...")
        try:
            video = VideoFileClip(video_path)
            audio = AudioFileClip(audio_path)
            
            # Set the audio of the video
            final_video = video.set_audio(audio)
            
            # Write the result
            final_video.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True,
                logger=None
            )
            
            video.close()
            audio.close()
            final_video.close()

        except Exception as e:
            print(f"!!! Error overlaying audio: {e}")
            raise

    def _get_duration(self, file_path):
        try:
            with VideoFileClip(file_path) as clip:
                return clip.duration
        except:
             return 0

