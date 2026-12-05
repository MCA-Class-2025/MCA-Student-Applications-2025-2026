"""
=============================================================================
Module: src/collect_official_notices.py
Project: NoticeSenseAI
Description: Discovers and downloads authentic, publicly available college
             notices and circulars (PDFs) from official Mumbai university
             websites (prioritizing SNDT Women's University, plus VJTI,
             University of Mumbai, and IIT Bombay Academic Office).

Strict Integrity Rules:
  - Only downloads PDFs hosted on official institutional domains
    (.ac.in, .edu.in, .edu).
  - Never fabricates or generates synthetic notice records.
  - Verifies each PDF is readable with pypdf and records exact Source_URL,
    Institution_Name, Notice_Title, Notice_Date, Category, and extracted text.
=============================================================================
"""

import os
import re
import html as html_lib
import time
import hashlib
from datetime import datetime
from urllib.parse import urljoin, urlparse, unquote
from typing import List, Dict, Optional, Tuple, Any

import requests
import pandas as pd
from pypdf import PdfReader


OFFICIAL_DIR = os.path.join("data", "notices", "official")
MANIFEST_PATH = os.path.join("data", "official_notice_manifest.csv")
ORIGINAL_DATASET_PATH = os.path.join("data", "original_dataset.csv")

ALLOWED_DOMAIN_SUFFIXES = (
    "sndt.ac.in",
    "vjti.ac.in",
    "mu.ac.in",
    "iitb.ac.in",
)

# Official public notice/circular listing pages (prioritizing SNDT Women's University)
PORTAL_SEEDS: List[Dict[str, str]] = [
    {
        "institution": "SNDT Women's University, Mumbai",
        "code": "SNDT",
        "url": "https://sndt.ac.in/",
        "discover_subpages": True,
    },
    {
        "institution": "SNDT Women's University, Mumbai",
        "code": "SNDT",
        "url": "https://sndt.ac.in/special-cell/admission-related",
        "discover_subpages": False,
    },
    {
        "institution": "VJTI, Mumbai",
        "code": "VJTI",
        "url": "https://vjti.ac.in/",
        "discover_subpages": True,
    },
    {
        "institution": "IIT Bombay, Mumbai",
        "code": "IITB",
        "url": "https://acad.iitb.ac.in/",
        "discover_subpages": True,
    },
    {
        "institution": "IIT Bombay, Mumbai",
        "code": "IITB",
        "url": "https://acad.iitb.ac.in/circulars",
        "discover_subpages": False,
    },
]

PRIORITY_KEYWORDS = [
    "admission", "mca", "exam", "examination", "timetable", "time table",
    "fee", "fees", "tuition", "scholarship", "freeship", "mahadbt",
    "interview", "viva", "deadline", "last date", "circular", "notice",
    "notification", "schedule", "merit", "verification", "registration",
    "result", "hall ticket", "concession", "waiver", "phd", "ph.d",
]

HEADERS = {
    "User-Agent": "NoticeSenseAI/2.0 (academic-research; SNDT-MCA-project)"
}


def is_official_domain(url: str) -> bool:
    try:
        host = (urlparse(url).hostname or "").lower()
        return any(host == dom or host.endswith("." + dom) for dom in ALLOWED_DOMAIN_SUFFIXES)
    except Exception:
        return False


def classify_category(title: str, text: str) -> str:
    combined = f"{title} {text[:1500]}".lower()
    if any(k in combined for k in ["interview", "viva", "personal interaction", "shortlisted"]):
        return "Interview Schedule"
    if any(k in combined for k in ["scholarship", "freeship", "mahadbt", "fellowship", "financial aid", "concession", "waiver"]):
        return "Scholarship"
    if any(k in combined for k in ["admission", "allotment", "cap round", "merit list", "cet", "enrollment", "enrolment"]):
        return "Admission"
    if any(k in combined for k in ["fee", "fees", "tuition", "challan", "demand draft", "dd in favour"]):
        return "Fee Payment"
    if any(k in combined for k in ["exam", "examination", "hall ticket", "timetable", "time table", "revaluation", "semester", "atkt", "backlog"]):
        return "Examination"
    return "Academic Circular"


def extract_pdf_links(html: str, base_url: str) -> List[Tuple[str, str]]:
    """Extract (absolute_pdf_url, link_text) pairs from HTML anchor tags."""
    links: List[Tuple[str, str]] = []
    seen = set()
    pattern = re.compile(
        r'<a\s+[^>]*href=["\']([^"\']+\.pdf(?:\?[^"\']*)?)["\'][^>]*>(.*?)</a>',
        re.IGNORECASE | re.DOTALL,
    )
    for href, inner in pattern.findall(html):
        abs_url = urljoin(base_url, href.strip())
        if not is_official_domain(abs_url):
            continue
        clean_text = html_lib.unescape(re.sub(r"<[^>]+>", " ", inner))
        clean_text = re.sub(r"\s+", " ", clean_text).strip()
        if not clean_text or len(clean_text) < 5 or clean_text.lower() in ("click here", "download", "view", "pdf"):
            fname = unquote(os.path.basename(urlparse(abs_url).path))
            clean_text = re.sub(r"\.pdf$", "", fname, flags=re.IGNORECASE).replace("-", " ").replace("_", " ").strip().title()
        if abs_url not in seen:
            seen.add(abs_url)
            links.append((abs_url, clean_text[:200]))
    return links


def extract_notice_subpages(html: str, base_url: str, max_pages: int = 8) -> List[str]:
    """Discover official subpages related to notices, circulars, exams, fees, admissions, scholarships."""
    sub_keywords = ["circular", "notice", "notification", "admission", "exam", "scholarship", "fee", "announcement", "timetable"]
    found = []
    seen = {base_url}
    pattern = re.compile(r'<a\s+[^>]*href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
    for href, inner in pattern.findall(html):
        if href.lower().startswith(("mailto:", "tel:", "javascript:")) or ".pdf" in href.lower():
            continue
        abs_url = urljoin(base_url, href.strip())
        if not is_official_domain(abs_url) or abs_url in seen:
            continue
        combined = f"{abs_url} {re.sub(r'<[^>]+>', ' ', inner)}".lower()
        if any(k in combined for k in sub_keywords):
            seen.add(abs_url)
            found.append(abs_url)
            if len(found) >= max_pages:
                break
    return found


def score_link_relevance(url: str, text: str) -> int:
    combined = f"{url} {text}".lower()
    score = sum(1 for kw in PRIORITY_KEYWORDS if kw in combined)
    # Deprioritize huge syllabi/prospectuses/annual reports
    if any(bad in combined for bad in ["syllabus", "annual-report", "annual_report", "tender", "quotation", "recruitment", "vacancy"]):
        score -= 5
    return score


def parse_date_from_text(text: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Extract (notice_date, deadline_date) in YYYY-MM-DD from genuine PDF text.
    Returns (None, None) if no valid date is found.
    """
    month_map = {
        "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
        "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
        "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9,
        "oct": 10, "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
    }
    found_dates: List[Tuple[int, str]] = []

    # Pattern 1: DD/MM/YYYY or DD-MM-YYYY or DD.MM.YYYY
    for m in re.finditer(r"\b(0?[1-9]|[12]\d|3[01])[/.\-](0?[1-9]|1[0-2])[/.\-](202[2-6])\b", text):
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            dt = datetime(y, mo, d).strftime("%Y-%m-%d")
            found_dates.append((m.start(), dt))
        except ValueError:
            pass

    # Pattern 2: DD Month YYYY (e.g., 31st March 2026 or 15 August 2025)
    for m in re.finditer(
        r"\b(0?[1-9]|[12]\d|3[01])(?:st|nd|rd|th)?\s+"
        r"(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
        r"Aug(?:ust)?|Sep(?:t|tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
        r"[,]?\s+(202[2-6])\b",
        text,
        re.IGNORECASE,
    ):
        d = int(m.group(1))
        mo = month_map[m.group(2).lower()]
        y = int(m.group(3))
        try:
            dt = datetime(y, mo, d).strftime("%Y-%m-%d")
            found_dates.append((m.start(), dt))
        except ValueError:
            pass

    # Pattern 3: Month DD, YYYY
    for m in re.finditer(
        r"\b(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
        r"Aug(?:ust)?|Sep(?:t|tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
        r"\s+(0?[1-9]|[12]\d|3[01])(?:st|nd|rd|th)?[,]?\s+(202[2-6])\b",
        text,
        re.IGNORECASE,
    ):
        mo = month_map[m.group(1).lower()]
        d = int(m.group(2))
        y = int(m.group(3))
        try:
            dt = datetime(y, mo, d).strftime("%Y-%m-%d")
            found_dates.append((m.start(), dt))
        except ValueError:
            pass

    if not found_dates:
        return None, None

    found_dates.sort(key=lambda x: x[0])
    # First chronological or top-of-page date as notice date
    notice_date = found_dates[0][1]

    # Look for a date near deadline keywords
    deadline_date = None
    lower = text.lower()
    for pos, dt in found_dates:
        window = lower[max(0, pos - 80):min(len(lower), pos + 40)]
        if any(k in window for k in ["last date", "deadline", "on or before", "latest by", "valid up to", "up to", "due date", "submit by"]):
            deadline_date = dt
            break

    return notice_date, deadline_date


def parse_pdf_creation_date(reader: PdfReader) -> Optional[str]:
    try:
        meta = reader.metadata or {}
        raw = str(meta.get("/CreationDate") or meta.get("/ModDate") or "")
        m = re.search(r"(202[2-6])(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])", raw)
        if m:
            y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
            return datetime(y, mo, d).strftime("%Y-%m-%d")
    except Exception:
        pass
    return None


def extract_fee_inr(text: str) -> Optional[float]:
    """Extract rupee fee amount if explicitly mentioned in the PDF text."""
    patterns = [
        r"(?:Rs\.?|INR|₹)\s*([0-9][0-9,]{1,8}(?:\.\d{1,2})?)",
        r"([0-9][0-9,]{2,8})\s*/-",
    ]
    amounts = []
    for pat in patterns:
        for m in re.finditer(pat, text, re.IGNORECASE):
            raw = m.group(1).replace(",", "")
            try:
                val = float(raw)
                if 50 <= val <= 500000:
                    amounts.append(val)
            except ValueError:
                pass
    return max(amounts) if amounts else None


def extract_department(text: str) -> str:
    for line in text.splitlines()[:15]:
        clean = re.sub(r"\s+", " ", line).strip()
        if any(k in clean.lower() for k in ["department of", "dept.", "board of examinations", "directorate", "office of", "dean", "school of", "registrar", "special cell", "academic section"]):
            if 6 <= len(clean) <= 120:
                return clean
    return "University Administration"


def inspect_pdf_file(
    pdf_path: str,
    institution: str,
    source_url: str,
    fallback_title: str,
) -> Optional[Dict[str, Any]]:
    """Read a PDF with pypdf and extract authentic metadata and text features."""
    try:
        reader = PdfReader(pdf_path)
        page_count = len(reader.pages)
        pages_text = []
        for page in reader.pages[:10]:  # cap text scan for very long docs
            t = page.extract_text() or ""
            pages_text.append(t)
        full_text = "\n".join(pages_text).strip()
    except Exception as err:
        print(f"  [Skip] Unreadable PDF '{pdf_path}': {err}")
        return None

    clean_text = re.sub(r"\s+", " ", full_text).strip()
    if len(clean_text) < 40:
        print(f"  [Skip] No selectable text ({len(clean_text)} chars): '{pdf_path}'")
        return None

    # Notice title: prefer clean anchor/URL-derived title; avoid garbled OCR lines
    title = html_lib.unescape(fallback_title).strip()
    if len(title) < 8 or title.lower().endswith(".pdf"):
        fname = unquote(os.path.basename(urlparse(source_url).path))
        if fname.lower().endswith(".pdf"):
            title = re.sub(r"\.pdf$", "", fname, flags=re.IGNORECASE).replace("-", " ").replace("_", " ").strip().title()
        else:
            first_lines = [re.sub(r"\s+", " ", ln).strip() for ln in full_text.splitlines() if len(ln.strip()) >= 8]
            if first_lines:
                title = " - ".join(first_lines[:2])[:180]

    notice_date, deadline_date = parse_date_from_text(full_text)
    date_source = "pdf_text"
    if not notice_date:
        notice_date = parse_pdf_creation_date(reader)
        date_source = "pdf_metadata" if notice_date else "not_found"

    category = classify_category(title, full_text)
    fee_inr = extract_fee_inr(full_text)
    emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", full_text)
    phones = re.findall(r"\b(?:\+91[-\s]?)?[6-9]\d{9}\b", full_text)
    urls = re.findall(r"https?://[^\s<>\"']+", full_text)

    return {
        "Institution_Name": institution,
        "Department": extract_department(full_text),
        "Notice_Title": title[:200],
        "Category": category,
        "Notice_Date": notice_date,
        "Date_Source": date_source,
        "Deadline_Date": deadline_date,
        "Page_Count": page_count,
        "Word_Count": len(clean_text.split()),
        "Char_Count": len(clean_text),
        "Fee_Amount_INR": fee_inr,
        "Contact_Email": emails[0] if emails else None,
        "Has_Email": bool(emails),
        "Has_Phone": bool(phones),
        "Has_URL": bool(urls),
        "Source_URL": source_url,
        "Local_PDF_Path": pdf_path.replace("\\", "/"),
        "Data_Provenance": "Authentic Official PDF",
        "Notice_Excerpt": clean_text[:600],
    }


def collect_official_notices(max_per_institution: int = 12, max_total: int = 35) -> pd.DataFrame:
    os.makedirs(OFFICIAL_DIR, exist_ok=True)
    records: List[Dict[str, Any]] = []
    seen_hashes = set()

    # 1. Always include the existing authentic SNDT MCA admission PDF first
    existing_pdf = os.path.join("data", "notices", "list-of-documents-for-mca-admission.pdf")
    if os.path.exists(existing_pdf):
        with open(existing_pdf, "rb") as f:
            seen_hashes.add(hashlib.sha256(f.read()).hexdigest())
        rec = inspect_pdf_file(
            pdf_path=existing_pdf,
            institution="SNDT Women's University, Mumbai",
            source_url="Local authentic circular (P.G. Dept of Computer Science, SNDT Women's University)",
            fallback_title="List of Documents for MCA Admission - P.G. Department of Computer Science, SNDT Women's University",
        )
        if rec:
            records.append(rec)
            print(f"[Included Existing] {rec['Notice_Title']} (Date: {rec['Notice_Date']}, Pages: {rec['Page_Count']})")

    # 2. Discover official PDF links from university portals (+ 1-hop notice subpages)
    candidates_by_inst: Dict[str, List[Tuple[int, str, str, str]]] = {}
    visited_pages = set()
    pages_queue = [(s["institution"], s["code"], s["url"], bool(s.get("discover_subpages", False))) for s in PORTAL_SEEDS]

    while pages_queue:
        inst, code, url, should_discover = pages_queue.pop(0)
        if url in visited_pages:
            continue
        visited_pages.add(url)
        print(f"[Crawl] Fetching official page: {url}")
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15, verify=True)
            if resp.status_code != 200:
                print(f"  [Info] HTTP {resp.status_code} for {url}")
                continue
            links = extract_pdf_links(resp.text, resp.url)
            print(f"  [Found] {len(links)} official PDF links on {url}")
            for pdf_url, text in links:
                sc = score_link_relevance(pdf_url, text)
                if sc >= 0:
                    candidates_by_inst.setdefault(inst, []).append((sc, pdf_url, text, code))
            if should_discover:
                subpages = extract_notice_subpages(resp.text, resp.url, max_pages=6)
                for sp in subpages:
                    if sp not in visited_pages:
                        pages_queue.append((inst, code, sp, False))
        except Exception as err:
            print(f"  [Warning] Could not fetch {url}: {type(err).__name__}: {err}")
        time.sleep(0.4)

    # 3. Download and validate genuine PDFs per institution
    downloaded_urls = set()
    for inst, cand_list in candidates_by_inst.items():
        # Deduplicate & sort by relevance score descending
        unique_cands = {}
        for sc, pdf_url, text, code in cand_list:
            if pdf_url not in unique_cands or sc > unique_cands[pdf_url][0]:
                unique_cands[pdf_url] = (sc, pdf_url, text, code)
        sorted_cands = sorted(unique_cands.values(), key=lambda x: x[0], reverse=True)

        inst_count = sum(1 for r in records if r["Institution_Name"] == inst)
        for sc, pdf_url, text, code in sorted_cands:
            if inst_count >= max_per_institution or len(records) >= max_total:
                break
            if pdf_url in downloaded_urls:
                continue
            downloaded_urls.add(pdf_url)

            try:
                r = requests.get(pdf_url, headers=HEADERS, timeout=20, stream=True)
                if r.status_code != 200:
                    continue
                content = r.content
                if len(content) < 500 or len(content) > 8_000_000:
                    continue
                if not content[:5].startswith(b"%PDF-"):
                    continue

                digest = hashlib.sha256(content).hexdigest()
                if digest in seen_hashes:
                    continue

                base_name = os.path.basename(urlparse(pdf_url).path) or f"{code}_{digest[:8]}.pdf"
                safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", base_name)
                if not safe_name.lower().endswith(".pdf"):
                    safe_name += ".pdf"
                out_path = os.path.join(OFFICIAL_DIR, f"{code}_{digest[:6]}_{safe_name[:80]}")

                with open(out_path, "wb") as f:
                    f.write(content)

                rec = inspect_pdf_file(out_path, inst, pdf_url, text)
                if rec:
                    seen_hashes.add(digest)
                    records.append(rec)
                    inst_count += 1
                    print(f"  [OK #{len(records)}] {inst} | {rec['Category']} | {rec['Notice_Date']} | {rec['Notice_Title'][:70]}")
                else:
                    # Remove unusable/image-only PDF so official/ contains only readable notices
                    os.remove(out_path)
            except Exception as err:
                print(f"  [Warning] Download failed for {pdf_url}: {type(err).__name__}")
            time.sleep(0.3)

    # 4. Assign clean Notice_IDs
    df = pd.DataFrame(records)
    if not df.empty:
        ids = []
        for idx, row in df.iterrows():
            code = re.sub(r"[^A-Za-z0-9]+", "", row["Institution_Name"].split()[0]).upper()[:6]
            ids.append(f"NOT_{code}_{idx + 1:03d}")
        df.insert(0, "Notice_ID", ids)
        df.to_csv(MANIFEST_PATH, index=False)
        df.to_csv(ORIGINAL_DATASET_PATH, index=False)
        print(f"\n[Summary] Saved {len(df)} authentic official notice records to '{ORIGINAL_DATASET_PATH}' and '{MANIFEST_PATH}'.")
        print(df.groupby("Institution_Name").size().to_string())
        print("\nBy Category:")
        print(df.groupby("Category").size().to_string())
    else:
        print("\n[Summary] 0 authentic notices collected.")

    return df


def rebuild_reviewed_original() -> pd.DataFrame:
    """Rebuild the fixed source corpus without rescraping or reassigning IDs."""
    original = pd.read_csv(MANIFEST_PATH, keep_default_na=False)
    review = pd.read_csv("data/notice_source_review.csv", keep_default_na=False)
    if set(original["Notice_ID"]) != set(review["Notice_ID"]):
        raise ValueError("Source review and manifest must cover the same notice IDs.")
    review = review.set_index("Notice_ID", verify_integrity=True)
    rows = []
    for row in original.to_dict("records"):
        nid = row["Notice_ID"]
        findings = review.loc[nid].to_dict()
        reader = PdfReader(row["Local_PDF_Path"])
        first_pages = " ".join((page.extract_text() or "") for page in reader.pages[:10])
        excerpt = re.sub(r"\s+", " ", first_pages).strip()
        row.update(
            Page_Count=len(reader.pages),
            Word_Count=len(excerpt.split()),
            Char_Count=len(excerpt),
            Notice_Excerpt=excerpt[:600].rstrip(),
            PDF_Metadata_Date=parse_pdf_creation_date(reader) or "",
            **findings,
        )
        issue, campus = row["Notice_Date"], row["Campus"]
        # Event-day enrichment is supported only for individually reviewed in-person records.
        event = row["Event_Date"] if nid in {"NOT_SNDT_003", "NOT_VJTI_015"} else ""
        row["Analysis_Date"] = (issue or event) if campus else ""
        row["Analysis_Date_Kind"] = (
            ("scheduled advertisement" if row["Date_Source"] == "pdf_scheduled_advertisement" else "issue") if campus and issue
            else "in-person event" if campus and event
            else ""
        )
        rows.append(row)
    result = pd.DataFrame(rows)
    for path in (MANIFEST_PATH, ORIGINAL_DATASET_PATH):
        result.to_csv(path, index=False)
    return result


if __name__ == "__main__":
    rebuild_reviewed_original()
