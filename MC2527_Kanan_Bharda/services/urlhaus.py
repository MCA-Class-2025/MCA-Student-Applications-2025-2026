import os
import requests

def check_urlhaus(url: str) -> dict:
    # URLhaus requires an Auth-Key for automated API queries.
    key = os.getenv("URLHAUS_AUTH_KEY")
    if not key:
        return {"status": "not_configured"}

    endpoint = "https://urlhaus-api.abuse.ch/v1/url/"
    try:
        r = requests.post(
            endpoint,
            data={"url": url},
            headers={"Auth-Key": key},
            timeout=15
        )
        r.raise_for_status()
        data = r.json()

        return {
            "status": data.get("query_status", "unknown"),
            "query_status": data.get("query_status"),
            "id": data.get("id"),
            "urlhaus_reference": data.get("urlhaus_reference"),
            "threat": data.get("threat"),
            "tags": data.get("tags"),
            "url_status": data.get("url_status"),
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}
