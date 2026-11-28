import re

URL_PATTERN = re.compile(r"https?://[^\s<>'\"]+|www\.[^\s<>'\"]+", re.I)
IP_PATTERN = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")

def extract_urls(text: str) -> list[str]:
    urls = URL_PATTERN.findall(text)
    normalized = []
    for u in urls:
        if u.lower().startswith("www."):
            u = "https://" + u
        normalized.append(u.rstrip(".,!?;:)"))
    return list(dict.fromkeys(normalized))

def extract_ips(text: str) -> list[str]:
    return list(dict.fromkeys(IP_PATTERN.findall(text)))
