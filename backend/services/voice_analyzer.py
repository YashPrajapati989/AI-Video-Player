# voice_analyzer.py
import os
import numpy as np
import librosa
import parselmouth
from parselmouth.praat import call
import soundfile as sf

class VoiceAnalyzer:
    def __init__(self):
        """Initialize the voice analyzer with emotion recognition model"""
        print(">>> VoiceAnalyzer initialized.")
        self.emotion_model = None
        self.emotion_classifier = None
        self._load_emotion_model()
    
    def _load_emotion_model(self):
        """Load SpeechBrain emotion recognition model"""
        try:
            from speechbrain.pretrained import EncoderClassifier
            print(">>> Loading emotion recognition model (first run may download ~500MB)...")
            self.emotion_classifier = EncoderClassifier.from_hparams(
                source="speechbrain/emotion-recognition-wav2vec2-IEMOCAP",
                savedir="pretrained_models/emotion-recognition"
            )
            print(">>> Emotion model loaded successfully.")
        except Exception as e:
            print(f"!!! Warning: Could not load emotion model: {e}")
            print("!!! Emotion detection will default to 'neutral'")
    
    def analyze_segment(self, audio_path):
        """
        Analyze voice characteristics from an audio segment
        
        Returns:
            dict: {
                'gender': 'male' or 'female',
                'pitch_mean': float (Hz),
                'pitch_std': float,
                'pitch_min': float,
                'pitch_max': float,
                'emotion': str ('angry', 'happy', 'sad', 'neutral', 'excited'),
                'speaking_rate': float (syllables per second),
                'energy': float (RMS energy)
            }
        """
        try:
            if not os.path.exists(audio_path):
                print(f"!!! Audio file not found: {audio_path}")
                return self._default_profile()
            
            # Load audio
            y, sr = librosa.load(audio_path, sr=None)
            
            # Analyze different characteristics
            gender = self._detect_gender(audio_path)
            pitch_stats = self._analyze_pitch(audio_path)
            emotion = self._detect_emotion(audio_path)
            speaking_rate = self._estimate_speaking_rate(y, sr)
            energy = self._analyze_energy(y)
            
            profile = {
                'gender': gender,
                'pitch_mean': pitch_stats['mean'],
                'pitch_std': pitch_stats['std'],
                'pitch_min': pitch_stats['min'],
                'pitch_max': pitch_stats['max'],
                'emotion': emotion,
                'speaking_rate': speaking_rate,
                'energy': energy
            }
            
            print(f"    Voice Profile: Gender={gender}, Pitch={pitch_stats['mean']:.1f}Hz, "
                  f"Emotion={emotion}, Rate={speaking_rate:.2f}sps, Energy={energy:.4f}")
            
            return profile
            
        except Exception as e:
            print(f"!!! Voice analysis failed: {e}")
            return self._default_profile()
    
    def _detect_gender(self, audio_path):
        """
        Detect gender based on pitch analysis
        Male voices typically have pitch < 160Hz
        Female voices typically have pitch >= 160Hz
        """
        try:
            pitch_stats = self._analyze_pitch(audio_path)
            mean_pitch = pitch_stats['mean']
            
            if mean_pitch < 160:
                return 'male'
            else:
                return 'female'
        except Exception as e:
            print(f"    Warning: Gender detection failed: {e}, defaulting to female")
            return 'female'
    
    def _analyze_pitch(self, audio_path):
        """
        Extract pitch statistics using Parselmouth/Praat
        Returns mean, std, min, max pitch in Hz
        """
        try:
            # Load sound with Parselmouth
            sound = parselmouth.Sound(audio_path)
            
            # Extract pitch (75-600 Hz range covers both male and female voices)
            pitch = call(sound, "To Pitch", 0.0, 75, 600)
            
            # Get pitch values
            pitch_values = pitch.selected_array['frequency']
            
            # Filter out unvoiced frames (0 Hz)
            pitch_values = pitch_values[pitch_values > 0]
            
            if len(pitch_values) == 0:
                # No voiced segments found, return default
                return {'mean': 150.0, 'std': 20.0, 'min': 100.0, 'max': 200.0}
            
            return {
                'mean': float(np.mean(pitch_values)),
                'std': float(np.std(pitch_values)),
                'min': float(np.min(pitch_values)),
                'max': float(np.max(pitch_values))
            }
            
        except Exception as e:
            print(f"    Warning: Pitch analysis failed: {e}")
            return {'mean': 150.0, 'std': 20.0, 'min': 100.0, 'max': 200.0}
    
    def _detect_emotion(self, audio_path):
        """
        Detect emotion using SpeechBrain model
        Returns: 'angry', 'happy', 'sad', 'neutral', or 'excited'
        """
        if self.emotion_classifier is None:
            return 'neutral'
        
        try:
            # Classify emotion
            out_prob, score, index, text_lab = self.emotion_classifier.classify_file(audio_path)
            
            # Map IEMOCAP labels to our simplified set
            emotion_map = {
                'ang': 'angry',
                'hap': 'happy',
                'sad': 'sad',
                'neu': 'neutral',
                'exc': 'excited'
            }
            
            detected_emotion = text_lab[0] if isinstance(text_lab, list) else text_lab
            emotion = emotion_map.get(detected_emotion, 'neutral')
            
            return emotion
            
        except Exception as e:
            print(f"    Warning: Emotion detection failed: {e}, defaulting to neutral")
            return 'neutral'
    
    def _estimate_speaking_rate(self, y, sr):
        """
        Estimate speaking rate in syllables per second
        Uses onset detection as a proxy for syllables
        """
        try:
            # Detect onsets (approximates syllables)
            onset_env = librosa.onset.onset_strength(y=y, sr=sr)
            onsets = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr)
            
            # Calculate duration
            duration = len(y) / sr
            
            if duration == 0:
                return 3.0  # Default speaking rate
            
            # Syllables per second (approximate)
            speaking_rate = len(onsets) / duration
            
            # Clamp to reasonable range (1-10 syllables per second)
            speaking_rate = max(1.0, min(10.0, speaking_rate))
            
            return float(speaking_rate)
            
        except Exception as e:
            print(f"    Warning: Speaking rate estimation failed: {e}")
            return 3.0  # Default moderate speaking rate
    
    def _analyze_energy(self, y):
        """
        Analyze energy/intensity using RMS energy
        """
        try:
            # Calculate RMS energy
            rms = librosa.feature.rms(y=y)
            mean_energy = float(np.mean(rms))
            
            return mean_energy
            
        except Exception as e:
            print(f"    Warning: Energy analysis failed: {e}")
            return 0.02  # Default medium energy
    
    def _default_profile(self):
        """
        Return default voice profile when analysis fails
        """
        return {
            'gender': 'female',
            'pitch_mean': 150.0,
            'pitch_std': 20.0,
            'pitch_min': 100.0,
            'pitch_max': 200.0,
            'emotion': 'neutral',
            'speaking_rate': 3.0,
            'energy': 0.02
        }
