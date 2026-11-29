import os
import requests

def check_phishtank(url: str) -> dict:
    endpoint = "https://checkurl.phishtank.com/checkurl/"
    payload = {
        "url": url,
        "format": "json",
    }
    app_key = os.getenv("PHISHTANK_APP_KEY")
    if app_key:
        payload["app_key"] = app_key

    try:
        r = requests.post(
            endpoint,
            data=payload,
            headers={"User-Agent": "ScamShield-MCA/1.0"},
            timeout=15
        )
        r.raise_for_status()
        data = r.json()

        return {
            "status": "phishing" if data.get("results", {}).get("in_database") and data.get("results", {}).get("valid") else "not_found_or_unverified",
            "in_database": data.get("results", {}).get("in_database"),
            "valid": data.get("results", {}).get("valid"),
            "verified": data.get("results", {}).get("verified"),
            "phish_id": data.get("results", {}).get("phish_id"),
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}
