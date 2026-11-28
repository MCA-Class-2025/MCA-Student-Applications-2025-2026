import re
from urllib.parse import urlparse


def extract_url_features(url: str) -> dict:
    features = {}
    features["url_length"] = len(url)
    features["hostname_length"] = len(urlparse(url).netloc)
    features["count_dots"] = url.count(".")
    features["count_hyphens"] = url.count("-")
    features["count_at"] = url.count("@")
    features["count_slashes"] = url.count("/")
    features["count_digits"] = sum(c.isdigit() for c in url)
    features["has_https"] = 1 if url.startswith("https://") else 0
    features["has_ip"] = 1 if re.match(r"\d+\.\d+\.\d+\.\d+", urlparse(url).netloc) else 0
    suspicious = ["login", "verify", "secure", "account", "update", "signin", "banking", "confirm"]
    features["suspicious_word_count"] = sum(1 for w in suspicious if w in url.lower())
    return features


def extract_features(url: str) -> dict:
    """Alias for extract_url_features"""
    return extract_url_features(url)


def get_risk_level(score: float) -> str:
    """Convert numeric score to risk level"""
    if score >= 75:
        return "High"
    elif score >= 50:
        return "Medium"
    elif score >= 25:
        return "Low"
    return "Safe"


def load_model():
    """Placeholder for loading an ML model"""
    return None


def load_model_prediction(url: str):
    """Rule-based prediction. Returns (result, score, reasons)"""
    features = extract_url_features(url)
    risk_score = 0
    reasons = []

    if features["has_ip"]:
        risk_score += 40
        reasons.append("URL uses an IP address instead of a domain name.")
    if not features["has_https"]:
        risk_score += 20
        reasons.append("Website does not use HTTPS.")
    if features["suspicious_word_count"] > 0:
        risk_score += 30
        reasons.append(f"Contains {features['suspicious_word_count']} suspicious keyword(s).")
    if features["url_length"] > 75:
        risk_score += 10
        reasons.append("URL is unusually long.")
    if features["count_at"] > 0:
        risk_score += 10
        reasons.append("URL contains '@' symbol which can hide the real domain.")

    risk_score = min(100, risk_score)
    result = "Fake" if risk_score >= 50 else "Safe"
    if not reasons:
        reasons.append("No suspicious indicators found.")
    return result, risk_score, reasons


def detect_website(url: str) -> dict:
    """Full detection returning a dict"""
    result, score, reasons = load_model_prediction(url)
    return {
        "url": url,
        "result": result,
        "score": score,
        "risk_level": get_risk_level(score),
        "reasons": reasons,
        "features": extract_url_features(url)
    }