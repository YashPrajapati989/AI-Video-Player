# tts.py
import edge_tts
import asyncio
import os

class TTSService:
    def __init__(self):
        # Expanded voice map with gender and emotion variants
        # Structure: {language: {gender: {emotion: voice_name}}}
        self.voice_map = {
            'en': {
                'female': {
                    'neutral': 'en-US-AriaNeural',
                    'happy': 'en-US-JennyNeural',
                    'sad': 'en-US-SaraNeural',
                    'angry': 'en-US-AriaNeural',
                    'excited': 'en-US-JennyNeural'
                },
                'male': {
                    'neutral': 'en-US-GuyNeural',
                    'happy': 'en-US-DavisNeural',
                    'sad': 'en-US-TonyNeural',
                    'angry': 'en-US-JasonNeural',
                    'excited': 'en-US-DavisNeural'
                }
            },
            'hi': {
                'female': {
                    'neutral': 'hi-IN-SwaraNeural',
                    'happy': 'hi-IN-SwaraNeural',
                    'sad': 'hi-IN-SwaraNeural',
                    'angry': 'hi-IN-SwaraNeural',
                    'excited': 'hi-IN-SwaraNeural'
                },
                'male': {
                    'neutral': 'hi-IN-MadhurNeural',
                    'happy': 'hi-IN-MadhurNeural',
                    'sad': 'hi-IN-MadhurNeural',
                    'angry': 'hi-IN-MadhurNeural',
                    'excited': 'hi-IN-MadhurNeural'
                }
            },
            'mr': {
                'female': {
                    'neutral': 'mr-IN-AarohiNeural',
                    'happy': 'mr-IN-AarohiNeural',
                    'sad': 'mr-IN-AarohiNeural',
                    'angry': 'mr-IN-AarohiNeural',
                    'excited': 'mr-IN-AarohiNeural'
                },
                'male': {
                    'neutral': 'mr-IN-ManoharNeural',
                    'happy': 'mr-IN-ManoharNeural',
                    'sad': 'mr-IN-ManoharNeural',
                    'angry': 'mr-IN-ManoharNeural',
                    'excited': 'mr-IN-ManoharNeural'
                }
            },
            'gu': {
                'female': {
                    'neutral': 'gu-IN-DhwaniNeural',
                    'happy': 'gu-IN-DhwaniNeural',
                    'sad': 'gu-IN-DhwaniNeural',
                    'angry': 'gu-IN-DhwaniNeural',
                    'excited': 'gu-IN-DhwaniNeural'
                },
                'male': {
                    'neutral': 'gu-IN-NiranjanNeural',
                    'happy': 'gu-IN-NiranjanNeural',
                    'sad': 'gu-IN-NiranjanNeural',
                    'angry': 'gu-IN-NiranjanNeural',
                    'excited': 'gu-IN-NiranjanNeural'
                }
            },
            'es': {
                'female': {
                    'neutral': 'es-ES-ElviraNeural',
                    'happy': 'es-ES-ElviraNeural',
                    'sad': 'es-ES-ElviraNeural',
                    'angry': 'es-ES-ElviraNeural',
                    'excited': 'es-ES-ElviraNeural'
                },
                'male': {
                    'neutral': 'es-ES-AlvaroNeural',
                    'happy': 'es-ES-AlvaroNeural',
                    'sad': 'es-ES-AlvaroNeural',
                    'angry': 'es-ES-AlvaroNeural',
                    'excited': 'es-ES-AlvaroNeural'
                }
            },
            'fr': {
                'female': {
                    'neutral': 'fr-FR-DeniseNeural',
                    'happy': 'fr-FR-DeniseNeural',
                    'sad': 'fr-FR-DeniseNeural',
                    'angry': 'fr-FR-DeniseNeural',
                    'excited': 'fr-FR-DeniseNeural'
                },
                'male': {
                    'neutral': 'fr-FR-HenriNeural',
                    'happy': 'fr-FR-HenriNeural',
                    'sad': 'fr-FR-HenriNeural',
                    'angry': 'fr-FR-HenriNeural',
                    'excited': 'fr-FR-HenriNeural'
                }
            },
            'de': {
                'female': {
                    'neutral': 'de-DE-KatjaNeural',
                    'happy': 'de-DE-KatjaNeural',
                    'sad': 'de-DE-KatjaNeural',
                    'angry': 'de-DE-KatjaNeural',
                    'excited': 'de-DE-KatjaNeural'
                },
                'male': {
                    'neutral': 'de-DE-ConradNeural',
                    'happy': 'de-DE-ConradNeural',
                    'sad': 'de-DE-ConradNeural',
                    'angry': 'de-DE-ConradNeural',
                    'excited': 'de-DE-ConradNeural'
                }
            }
        }
        print(">>> TTS Service initialized with emotion-aware voice mapping.")

    def generate_speech(self, text, output_path, lang='en', voice_profile=None):
        """
        Generate speech with emotion, gender, pitch, and rate matching
        
        Args:
            text: Text to synthesize
            output_path: Output audio file path
            lang: Target language code
            voice_profile: Optional dict with voice characteristics
                {
                    'gender': 'male' or 'female',
                    'emotion': 'neutral', 'happy', 'sad', 'angry', 'excited',
                    'pitch_mean': float (Hz),
                    'speaking_rate': float (syllables per second),
                    'energy': float (RMS energy)
                }
        """
        if not text.strip():
            return False
        
        # Select appropriate voice
        voice = self._select_voice(lang, voice_profile)
        
        # Build SSML with prosody adjustments if voice profile provided
        if voice_profile:
            ssml_text = self._build_ssml(text, voice_profile)
            print(f">>> Generating TTS: {text[:30]}... | Voice: {voice} | "
                  f"Gender: {voice_profile.get('gender', 'N/A')} | "
                  f"Emotion: {voice_profile.get('emotion', 'N/A')}")
        else:
            ssml_text = text
            print(f">>> Generating TTS: {text[:30]}... | Voice: {voice}")
        
        async def _run():
            communicate = edge_tts.Communicate(ssml_text, voice)
            await communicate.save(output_path)

        try:
            # Create a dedicated event loop for this thread to avoid conflicts
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(_run())
            loop.close()
            return True
        except Exception as e:
            print(f"!!! TTS Generation failed: {e}")
            return False

    def _select_voice(self, lang, voice_profile):
        """
        Select appropriate voice based on language, gender, and emotion
        """
        # Default to female neutral if no profile
        if not voice_profile:
            # Fallback to old simple mapping for backward compatibility
            simple_fallback = {
                'en': 'en-US-AriaNeural',
                'es': 'es-ES-ElviraNeural',
                'fr': 'fr-FR-DeniseNeural',
                'de': 'de-DE-KatjaNeural',
                'hi': 'hi-IN-SwaraNeural',
                'mr': 'mr-IN-AarohiNeural',
                'gu': 'gu-IN-DhwaniNeural'
            }
            return simple_fallback.get(lang.lower(), 'en-US-AriaNeural')
        
        gender = voice_profile.get('gender', 'female')
        emotion = voice_profile.get('emotion', 'neutral')
        
        # Get language voices
        lang_voices = self.voice_map.get(lang.lower())
        if not lang_voices:
            # Language not in map, use English as fallback
            lang_voices = self.voice_map['en']
        
        # Get gender voices
        gender_voices = lang_voices.get(gender, lang_voices.get('female'))
        
        # Get emotion voice
        voice = gender_voices.get(emotion, gender_voices.get('neutral'))
        
        return voice

    def _build_ssml(self, text, voice_profile):
        """
        Build SSML with prosody adjustments based on voice profile
        """
        pitch_adjustment = self._calculate_pitch_adjustment(voice_profile.get('pitch_mean', 150))
        rate_adjustment = self._calculate_rate_adjustment(voice_profile.get('speaking_rate', 3.0))
        volume_adjustment = self._calculate_volume_adjustment(voice_profile.get('energy', 0.02))
        
        # Build SSML with prosody tags
        ssml = f'<speak><prosody pitch="{pitch_adjustment}" rate="{rate_adjustment}" volume="{volume_adjustment}">{text}</prosody></speak>'
        
        return ssml

    def _calculate_pitch_adjustment(self, pitch_mean):
        """
        Convert pitch in Hz to SSML pitch percentage
        
        Pitch ranges:
        - <120Hz: -20%
        - 120-160Hz: -10%
        - 160-200Hz: 0% (neutral)
        - 200-240Hz: +10%
        - >240Hz: +20%
        """
        if pitch_mean < 120:
            return "-20%"
        elif pitch_mean < 160:
            return "-10%"
        elif pitch_mean < 200:
            return "+0%"
        elif pitch_mean < 240:
            return "+10%"
        else:
            return "+20%"

    def _calculate_rate_adjustment(self, speaking_rate):
        """
        Convert speaking rate (syllables per second) to SSML rate
        
        Rate ranges:
        - <2.5 sps: slow
        - 2.5-3.5 sps: medium
        - 3.5-4.5 sps: fast
        - >4.5 sps: x-fast
        """
        if speaking_rate < 2.5:
            return "slow"
        elif speaking_rate < 3.5:
            return "medium"
        elif speaking_rate < 4.5:
            return "fast"
        else:
            return "x-fast"

    def _calculate_volume_adjustment(self, energy):
        """
        Convert RMS energy to SSML volume
        
        Energy ranges:
        - <0.015: soft
        - 0.015-0.03: medium
        - 0.03-0.05: loud
        - >0.05: x-loud
        """
        if energy < 0.015:
            return "soft"
        elif energy < 0.03:
            return "medium"
        elif energy < 0.05:
            return "loud"
        else:
            return "x-loud"
