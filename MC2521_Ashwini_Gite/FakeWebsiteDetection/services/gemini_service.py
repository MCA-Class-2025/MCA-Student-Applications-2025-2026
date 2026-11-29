import os
from dotenv import load_dotenv

load_dotenv()

try:
    from google import genai
except ImportError:
    genai = None

API_KEY = os.getenv("GEMINI_API_KEY")


def get_gemini_client():
    if genai is None:
        raise ImportError("Run: pip install google-genai")
    if not API_KEY:
        raise ValueError("GEMINI_API_KEY is missing from .env")
    return genai.Client(api_key=API_KEY)


def ask_gemini(question: str) -> str:
    client = get_gemini_client()
    response = client.models.generate_content(
        model="gemini-1.5-flash",
        contents=question
    )
    return response.text


def analyze_website(url, prediction, confidence, features) -> str:
    client = get_gemini_client()
    prompt = f"""
You are a cybersecurity assistant. Analyze this website:

URL: {url}
ML Prediction: {prediction}
Confidence: {confidence}%
Features: {features}

Provide: 1) Risk level, 2) Suspicious indicators,
3) Why fake/legitimate, 4) Recommendation.
Mention uncertainty clearly.
"""
    response = client.models.generate_content(
        model="gemini-1.5-flash",
        contents=prompt
    )
    return response.text


# Backward-compat for app.py
def gemini_chat(question: str, language: str = "English") -> str:
    prompt = f"You are a cybersecurity expert. Answer in {language}. Question: {question}"
    return ask_gemini(prompt)