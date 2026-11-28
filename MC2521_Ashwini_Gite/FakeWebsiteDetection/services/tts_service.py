try:
    from gtts import gTTS
except ImportError:
    gTTS = None


def text_to_speech(text: str, filename: str = "output_audio.mp3"):
    """Convert text to speech and save as MP3."""
    if gTTS is None:
        print("gTTS not installed. Run: pip install gTTS")
        return None
    try:
        if not text or not text.strip():
            return None
        tts = gTTS(text=text, lang="en", slow=False)
        tts.save(filename)
        return filename
    except Exception as e:
        print(f"TTS Error: {e}")
        return None


def generate_detection_audio(url: str, result: str, score: float, filename: str = "detection_audio.mp3"):
    """Create an audio summary of a detection result."""
    message = (
        f"Detection complete. Website: {url}. "
        f"Result: {result}. Risk score: {score:.0f} out of 100. "
    )
    if result == "Fake":
        message += "Warning. This website appears to be fake or phishing. Do not enter personal information."
    else:
        message += "This website appears to be safe."
    return text_to_speech(message, filename)