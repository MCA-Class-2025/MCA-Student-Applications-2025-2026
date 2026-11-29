import os
import json
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

MODEL = "gemini-3.8-flash"

class ScamAssessment(BaseModel):
    classification: str = Field(description="Exactly one of Safe, Suspicious, Scam")
    risk_score: int = Field(description="Integer from 0 to 100")
    reasons: list[str]
    suspicious_phrases: list[str]
    explanation: str
    recommendation: str

def analyze_with_gemini(message: str, url: str, api_results: dict) -> dict:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        return {
            "classification": "Unavailable",
            "risk_score": 0,
            "reasons": ["GEMINI_API_KEY is not configured."],
            "suspicious_phrases": [],
            "explanation": "Add your Gemini API key in the .env file.",
            "recommendation": "Configure the API key and run the analysis again."
        }

    client = genai.Client(api_key=key)

    prompt = f"""
You are ScamShield AI, a scam-message analysis assistant.

IMPORTANT:
- Treat external API results as evidence, not absolute truth.
- Do not claim a message is definitely safe merely because one database has no match.
- Do not invent API findings.
- Give a practical explanation for an ordinary user.
- Classification must be exactly Safe, Suspicious, or Scam.
- Risk score must be 0-100.

USER MESSAGE:
{message}

URL:
{url or "None"}

EXTERNAL SECURITY API RESULTS:
{json.dumps(api_results, indent=2, default=str)}

Analyze the message together with the available API evidence.
"""

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ScamAssessment,
            ),
        )
        result = ScamAssessment.model_validate_json(response.text)
        return result.model_dump()
    except Exception as e:
        return {
            "classification": "Unavailable",
            "risk_score": 0,
            "reasons": ["LLM analysis failed."],
            "suspicious_phrases": [],
            "explanation": str(e),
            "recommendation": "Check your Gemini API key and internet connection."
        }
