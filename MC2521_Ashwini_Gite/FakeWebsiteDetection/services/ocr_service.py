from PIL import Image

try:
    import pytesseract
except ImportError:
    pytesseract = None

# Windows users: uncomment & set your path
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def extract_text_from_image(uploaded_image) -> str:
    """Extract text using OCR."""
    if pytesseract is None:
        return "pytesseract not installed. Run: pip install pytesseract Pillow"
    try:
        image = Image.open(uploaded_image)
        if image.mode != "RGB":
            image = image.convert("RGB")
        text = pytesseract.image_to_string(image)
        return text.strip() if text.strip() else "No readable text found."
    except Exception as e:
        return f"OCR Error: {e}"


def analyze_screenshot(uploaded_image) -> dict:
    """Extract text and return a simple analysis dict."""
    text = extract_text_from_image(uploaded_image)
    suspicious = ["login", "password", "verify", "urgent", "payment", "click here", "account"]
    found = [w for w in suspicious if w.lower() in text.lower()]
    score = min(100, len(found) * 15)
    return {
        "text": text,
        "suspicious_words": found,
        "risk_score": score,
        "result": "Fake" if score >= 30 else "Safe"
    }


# Backward-compat for app.py
def image_to_text(uploaded_image) -> str:
    return extract_text_from_image(uploaded_image)