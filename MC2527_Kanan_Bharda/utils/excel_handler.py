from pathlib import Path
from datetime import datetime
import json
from openpyxl import Workbook, load_workbook

DATA_DIR = Path("data")
FILE = DATA_DIR / "scamshield_dataset.xlsx"

HEADERS = [
    "ID", "Timestamp", "Message", "URL",
    "SafeBrowsing_Status", "SafeBrowsing_Details",
    "VirusTotal_Status", "VirusTotal_Detections", "VirusTotal_Reputation",
    "AbuseIPDB_Status", "AbuseIPDB_IP", "AbuseIPDB_Score", "AbuseIPDB_Reports",
    "PhishTank_Status", "PhishTank_InDatabase", "PhishTank_Verified",
    "URLhaus_Status", "URLhaus_Threat", "URLhaus_URL_Status",
    "LLM_Classification", "LLM_Risk_Score",
    "LLM_Reasons", "LLM_Suspicious_Phrases",
    "LLM_Explanation", "LLM_Recommendation"
]

def _ensure_file():
    DATA_DIR.mkdir(exist_ok=True)
    if not FILE.exists():
        wb = Workbook()
        ws = wb.active
        ws.title = "Scam Data"
        ws.append(HEADERS)
        wb.save(FILE)

def save_record(record: dict):
    _ensure_file()
    wb = load_workbook(FILE)
    ws = wb["Scam Data"]

    api = record["assessment"]
    sb = record["safe_browsing"]
    vt = record["virustotal"]
    ab = record["abuseipdb"]
    pt = record["phishtank"]
    uh = record["urlhaus"]

    next_id = ws.max_row  # header is row 1, so first record = 1
    ws.append([
        next_id,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        record["message"],
        record["url"],
        sb.get("status"),
        json.dumps(sb.get("matches", []), default=str),
        vt.get("status"),
        json.dumps(vt.get("last_analysis_stats", {}), default=str),
        vt.get("reputation"),
        ab.get("status"),
        ab.get("ip"),
        ab.get("abuse_confidence_score"),
        ab.get("total_reports"),
        pt.get("status"),
        pt.get("in_database"),
        pt.get("verified"),
        uh.get("status"),
        uh.get("threat"),
        uh.get("url_status"),
        api.get("classification"),
        api.get("risk_score"),
        " | ".join(api.get("reasons", [])),
        " | ".join(api.get("suspicious_phrases", [])),
        api.get("explanation"),
        api.get("recommendation"),
    ])
    wb.save(FILE)
