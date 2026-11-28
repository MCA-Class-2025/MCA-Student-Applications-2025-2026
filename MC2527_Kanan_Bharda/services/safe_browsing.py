import os
import requests

def check_safe_browsing(url: str) -> dict:
    key = os.getenv("GOOGLE_SAFE_BROWSING_API_KEY")
    if not key:
        return {"status": "not_configured"}

    endpoint = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={key}"
    payload = {
        "client": {
            "clientId": "scamshield-mca",
            "clientVersion": "1.0"
        },
        "threatInfo": {
            "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE"],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": url}]
        }
    }

    try:
        r = requests.post(endpoint, json=payload, timeout=10)
        r.raise_for_status()
        data = r.json()
        matches = data.get("matches", [])
        return {
            "status": "threat_found" if matches else "no_match",
            "matches": matches,
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}
