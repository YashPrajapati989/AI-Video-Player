from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import uuid
import threading
import shutil
from services.speech_to_text import SpeechToText
from services.translator import Translator
from services.tts import TTSService
from services.audio_processor import AudioProcessor
from services.video_enhancer import VideoEnhancer
from services.subtitle_generator import save_srt
from services.vocal_separator import VocalSeparator
from services.voice_analyzer import VoiceAnalyzer
from pydub import AudioSegment

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER

# Ensure folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs('separated', exist_ok=True)

# In-memory task tracking
tasks = {}

def cleanup_old_files():
    """Clears old files from uploads, outputs, and separated folders on startup."""
    folders = [UPLOAD_FOLDER, OUTPUT_FOLDER, 'separated']
    print(">>> [Cleanup] Purging old session files...")
    for folder in folders:
        if os.path.exists(folder):
            for filename in os.listdir(folder):
                file_path = os.path.join(folder, filename)
                try:
                    if os.path.isfile(file_path) or os.path.islink(file_path):
                        os.unlink(file_path)
                    elif os.path.isdir(file_path): # Fixed bug
                        shutil.rmtree(file_path)
                except Exception as e:
                    print(f"Failed to delete {file_path}. Reason: {e}")
    print(">>> [Cleanup] Workspace cleared.")

# Run cleanup on startup
cleanup_old_files()

# Initialize services
stt_service = SpeechToText()
translator = Translator()
tts_service = TTSService()
audio_processor = AudioProcessor()
video_enhancer = VideoEnhancer()
vocal_separator = VocalSeparator()
voice_analyzer = VoiceAnalyzer()

def update_task(task_id, status=None, progress=None, error=None, output_url=None, subtitle_url=None):
    if task_id not in tasks:
        return
    if status: tasks[task_id]['status'] = status
    if progress is not None: tasks[task_id]['progress'] = progress
    if error: tasks[task_id]['error'] = error
    if output_url: tasks[task_id]['output_url'] = output_url
    if subtitle_url: tasks[task_id]['subtitle_url'] = subtitle_url

def extract_segment_audio(audio_path, segments, task_id):
    """
    Extract individual audio segments for voice analysis
    Returns list of segment file paths
    """
    try:
        # Load full audio with pydub
        audio = AudioSegment.from_wav(audio_path)
        segment_paths = []
        
        for i, seg in enumerate(segments):
            # Extract segment (times are in seconds, pydub uses milliseconds)
            start_ms = int(seg['start'] * 1000)
            end_ms = int(seg['end'] * 1000)
            
            segment_audio = audio[start_ms:end_ms]
            
            # Export segment
            segment_path = os.path.join(UPLOAD_FOLDER, f"{task_id}_vocal_seg_{i}.wav")
            segment_audio.export(segment_path, format="wav")
            segment_paths.append(segment_path)
        
        return segment_paths
    except Exception as e:
        print(f"!!! Error extracting segment audio: {e}")
        return []

def process_video_task(task_id, video_path, dub_lang, sub_lang):
    try:
        # Step 1: Audio Extraction
        update_task(task_id, status='Extracting Audio', progress=10)
        audio_path = os.path.join(UPLOAD_FOLDER, f"{task_id}.wav")
        audio_processor.extract_audio(video_path, audio_path)
        
        # Step 2: Vocal Separation
        update_task(task_id, status='Separating Vocals', progress=25)
        vocals_path, background_path = vocal_separator.separate(audio_path)

        # Step 3: Transcription
        update_task(task_id, status='Transcribing Speech', progress=40)
        text, segments, detected_lang = stt_service.transcribe(vocals_path)
        
        # Filter valid segments (non-empty text)
        segment_texts = [seg['text'].strip() for seg in segments if seg['text'].strip()]
        valid_segments = [seg for seg in segments if seg['text'].strip()]
        
        # Step 4: Extract Segment Audio for Voice Analysis
        update_task(task_id, status='Analyzing Voice Characteristics', progress=50)
        print(f">>> Extracting {len(valid_segments)} audio segments for voice analysis...")
        segment_audio_paths = extract_segment_audio(vocals_path, valid_segments, task_id)
        
        # Step 5: Translation
        update_task(task_id, status='Translating', progress=60)
        
        if detected_lang == dub_lang:
            print(f">>> Source and Target languages are the same ({detected_lang}). Skipping translation.")
            translated_texts = segment_texts
        else:
            translated_texts = translator.translate_batch(segment_texts, from_lang=detected_lang, to_lang=dub_lang)

        # Step 6: TTS Generation with Voice Analysis & Time-Sync
        update_task(task_id, status='Generating Emotion-Aware Dubbing', progress=75)
        dubbed_segments_data = []
        
        # Initialize TimeSync
        from services.time_sync import TimeSync
        time_sync_service = TimeSync()

        for i, (seg, trans_text) in enumerate(zip(valid_segments, translated_texts)):
            print(f"\n>>> Processing segment {i+1}/{len(valid_segments)}")
            
            # Analyze voice characteristics from original segment
            voice_profile = None
            if i < len(segment_audio_paths) and os.path.exists(segment_audio_paths[i]):
                print(f">>> Analyzing voice for segment {i}...")
                voice_profile = voice_analyzer.analyze_segment(segment_audio_paths[i])
            else:
                print(f"    Warning: Segment audio not found, using default voice profile")
            
            seg_audio_path = os.path.join(UPLOAD_FOLDER, f"{task_id}_seg_{i}.mp3")
            
            # Generate TTS with voice profile
            tts_success = tts_service.generate_speech(trans_text, seg_audio_path, lang=dub_lang, voice_profile=voice_profile)
            
            if tts_success and os.path.exists(seg_audio_path):
                # Calculate target duration from original segment
                target_duration = seg['end'] - seg['start']
                
                # Apply time-stretching
                # New output path for stretched audio
                stretched_path = os.path.join(UPLOAD_FOLDER, f"{task_id}_seg_{i}_synced.wav")
                final_path = time_sync_service.match_duration(seg_audio_path, target_duration, stretched_path)
                
                dubbed_segments_data.append({
                    'start': seg['start'], 
                    'end': seg['end'], 
                    'audio_path': final_path
                })

        # Step 7: Mixing & Enhancement
        update_task(task_id, status='Merging Audio', progress=90)
        dubbed_audio_path = os.path.join(OUTPUT_FOLDER, f"{task_id}_final_dub.wav")
        audio_processor.create_dubbed_track(video_path, dubbed_segments_data, dubbed_audio_path, background_audio_path=background_path)

        subtitle_name = f"{task_id}_subs.srt"
        subtitle_path = os.path.join(OUTPUT_FOLDER, subtitle_name)
        # Re-map segments for subtitles
        sub_segments = []
        for i, seg in enumerate(segments):
             if i < len(translated_texts):
                 s = seg.copy()
                 s['text'] = translated_texts[i]
                 sub_segments.append(s)
        save_srt(sub_segments, subtitle_path)

        merged_video_path = os.path.join(OUTPUT_FOLDER, f"{task_id}_merged.mp4")
        audio_processor.overlay_audio(video_path, dubbed_audio_path, merged_video_path)
        
        output_video_name = f"enhanced_{task_id}.mp4"
        output_video_path = os.path.join(OUTPUT_FOLDER, output_video_name)
        video_enhancer.upscale_video(merged_video_path, output_video_path)

        update_task(task_id, status='Completed', progress=100, 
                    output_url=f"/download/{output_video_name}", 
                    subtitle_url=f"/download/{subtitle_name}")
        
    except Exception as e:
        update_task(task_id, status='Failed', error=str(e))
        print(f"!!! TASK FAILED: {e}")

@app.route('/upload-video', methods=['POST'])
def upload_video():
    if 'video' not in request.files:
        return jsonify({"error": "No video file provided"}), 400
    
    video_file = request.files['video']
    task_id = str(uuid.uuid4())
    video_path = os.path.join(UPLOAD_FOLDER, f"{task_id}_{video_file.filename}")
    video_file.save(video_path)
    
    tasks[task_id] = {
        "status": "Uploaded",
        "progress": 0,
        "video_path": video_path
    }
    return jsonify({"task_id": task_id}), 202

@app.route('/process-video', methods=['POST'])
def process_video():
    data = request.json
    task_id = data.get('task_id')
    dub_lang = data.get('dub_lang', 'hi')
    sub_lang = data.get('sub_lang', 'en')

    if task_id not in tasks:
        return jsonify({"error": "Invalid task ID"}), 404

    thread = threading.Thread(target=process_video_task, args=(task_id, tasks[task_id]['video_path'], dub_lang, sub_lang))
    thread.start()
    return jsonify({"status": "Processing started"}), 202

@app.route('/status/<task_id>', methods=['GET'])
def get_status(task_id):
    if task_id not in tasks:
        return jsonify({"error": "Invalid task ID"}), 404
    return jsonify(tasks[task_id])

@app.route('/download/<filename>', methods=['GET'])
def download_file(filename):
    return send_from_directory(OUTPUT_FOLDER, filename)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
