print("Starting...")
try:
    import moviepy
    print("MoviePy imported")
except ImportError as e:
    print(f"MoviePy failed: {e}")

try:
    from deep_translator import GoogleTranslator
    print("DeepTranslator imported")
except ImportError as e:
    print(f"DeepTranslator failed: {e}")

print("Done")
