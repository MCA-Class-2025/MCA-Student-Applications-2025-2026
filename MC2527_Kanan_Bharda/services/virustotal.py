import os
import base64
import requests

def check_virustotal(url: str) -> dict:
    key = os.getenv("VIRUSTOTAL_API_KEY")
    if not key:
        return {"status": "not_configured"}

    # VirusTotal accepts an unpadded URL-safe base64 identifier.
    url_id = base64.urlsafe_b64encode(url.encode()).decode().rstrip("=")
    endpoint = f"https://www.virustotal.com/api/v3/urls/{url_id}"

    try:
        r = requests.get(
            endpoint,
            headers={"x-apikey": key},
            timeout=15
        )
        if r.status_code == 404:
            return {"status": "not_found"}
        r.raise_for_status()

        data = r.json().get("data", {})
        attrs = data.get("attributes", {})
        stats = attrs.get("last_analysis_stats", {})

        return {
            "status": "found",
            "last_analysis_stats": stats,
            "reputation": attrs.get("reputation"),
            "times_submitted": attrs.get("times_submitted"),
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}
