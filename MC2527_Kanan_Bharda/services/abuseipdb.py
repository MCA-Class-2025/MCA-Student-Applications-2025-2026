import os
import requests

def check_abuseipdb(ip: str) -> dict:
    key = os.getenv("ABUSEIPDB_API_KEY")
    if not key:
        return {"status": "not_configured", "ip": ip}

    endpoint = "https://api.abuseipdb.com/api/v2/check"
    headers = {
        "Accept": "application/json",
        "Key": key,
    }
    params = {
        "ipAddress": ip,
        "maxAgeInDays": 90,
    }

    try:
        r = requests.get(endpoint, headers=headers, params=params, timeout=10)
        r.raise_for_status()
        data = r.json().get("data", {})
        return {
            "status": "found",
            "ip": ip,
            "abuse_confidence_score": data.get("abuseConfidenceScore"),
            "total_reports": data.get("totalReports"),
            "country_code": data.get("countryCode"),
            "usage_type": data.get("usageType"),
            "isp": data.get("isp"),
            "domain": data.get("domain"),
            "last_reported_at": data.get("lastReportedAt"),
        }
    except Exception as e:
        return {"status": "error", "ip": ip, "error": str(e)}
