#translator.py
from deep_translator import GoogleTranslator

class Translator:
    def __init__(self):
        print(">>> Translator initialized (Deep-Translator).")

    def translate(self, text, from_lang='auto', to_lang='en'):
        if not text or not text.strip():
            return ""
        
        # Skip translation if source and target are the same
        if from_lang != 'auto' and from_lang == to_lang:
            print(f"    Skipping translation: source and target language are both '{to_lang}'")
            return text
        
        try:
            # deep-translator uses 'auto' for detection, but we can pass source if known
            source = from_lang if from_lang != 'auto' else 'auto'
            translator = GoogleTranslator(source=source, target=to_lang)
            result = translator.translate(text)
            
            # Handle empty translation results
            if not result or not result.strip():
                print(f"    Warning: Translation returned empty, using original text")
                return text
            
            return result
        except Exception as e:
            print(f"!!! Translation error: {e}")
            return text

    def translate_batch(self, texts, from_lang='auto', to_lang='en'):
        if not texts:
            return []
        
        # GoogleTranslator allows batch translation in some versions, 
        # but let's stick to loop for reliability with free tier or just map it.
        # deep-translator's update might support batch, but basic iteration is safer for now.
        return [self.translate(t, from_lang, to_lang) for t in texts]

