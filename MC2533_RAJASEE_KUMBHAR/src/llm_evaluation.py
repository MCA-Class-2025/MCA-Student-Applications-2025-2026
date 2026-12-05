"""Run paired Groq trials and summarize human-reviewed, source-grounded answers."""
import argparse
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import sys
import time

import pandas as pd

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.llm_rag import FusedRAGSystem

REPORT = Path("report")
RESPONSES = REPORT / "llm_evaluation_results.csv"
REVIEW = REPORT / "llm_answer_review.csv"
SUMMARY = REPORT / "llm_before_after_summary.csv"


def build_benchmark_questions():
    original = pd.read_csv("data/original_dataset.csv").set_index("Notice_ID")
    fused = pd.read_csv("data/fused_dataset.csv").set_index("Notice_ID")
    questions = []

    def original_case(number, nid, question, answer, page):
        path = original.at[nid, "Local_PDF_Path"]
        questions.append((f"Q{number:02}", "Original", f"For notice {nid}, {question}",
                          answer, f"{nid} | {path} p. {page}"))

    original_case(1, "NOT_SNDT_001", "what exact amount is payable by demand draft for MCA admission?",
                  "INR 91,052", 1)
    original_case(2, "NOT_SNDT_001", "through what exact date must the Non Creamy Layer Certificate be valid?",
                  "2026-03-31", 1)
    original_case(3, "NOT_SNDT_003", "what city hosted the MCA entrance test and on what date was the test?",
                  "Pune; 2025-07-21", 1)
    original_case(4, "NOT_IIT_027", "what are the online application opening date and the regular deadline without a late fine?",
                  "Opening 2026-09-16; regular deadline 2026-10-17", 1)
    original_case(5, "NOT_SNDT_004", "how many pages are in the source PDF?",
                  f"{int(original.at['NOT_SNDT_004', 'Page_Count'])} pages", "1–9 (document extent)")

    def api_case(number, nid, question, fields, source):
        row = fused.loc[nid]
        if row[list(fields) + [source]].isna().any():
            raise ValueError(f"Expected API fields are not available for {nid}.")
        answer = "; ".join(f"{label}: {row[field]}" for field, label in fields.items())
        evidence = f"{nid} | {row['API_Record_ID']} | data/raw_api/{row[source]}"
        questions.append((f"Q{number:02}", "API-dependent", f"For notice {nid}, {question}", answer, evidence))

    api_case(6, "NOT_IIT_025", "what were the Open-Meteo maximum temperature and precipitation on the API date?",
             {"Temperature_Max_C": "Maximum temperature (°C)", "Precipitation_mm": "Precipitation (mm)"}, "Weather_Source")
    api_case(7, "NOT_IIT_025", "what exact domain and portal URL did the Hipo registry report?",
             {"University_Domain": "Domain", "University_Webpage": "Portal URL"}, "Hipo_Source")
    api_case(8, "NOT_IIT_035", "what were the Open-Meteo daily mean US AQI and PM2.5 values?",
             {"Air_Quality_Index_US_AQI": "Mean US AQI", "PM2_5_ug_m3": "Mean PM2.5 (µg/m³)"}, "Air_Quality_Source")
    api_case(9, "NOT_VJTI_018", "what exact latitude and longitude did Nominatim return for the campus?",
             {"Latitude": "Latitude", "Longitude": "Longitude"}, "Geocode_Source")
    api_case(10, "NOT_SNDT_003", "what were the Open-Meteo maximum temperature and maximum wind speed on the Pune entrance-test date?",
             {"Temperature_Max_C": "Maximum temperature (°C)", "Wind_Speed_Max_kmh": "Maximum wind speed (km/h)"}, "Weather_Source")

    return pd.DataFrame(questions, columns=["Question_ID", "Set", "Question", "Expected_Answer", "Supporting_Record"])


def response_digest(response):
    return hashlib.sha256(response.encode()).hexdigest()[:16]


def capture():
    qs = build_benchmark_questions()
    original = FusedRAGSystem(include_api=False)
    fused = FusedRAGSystem(include_api=True, model_name=original.model_name)
    print(f"Original and fused index counts: {original.initialize_knowledge_base()}, {fused.initialize_knowledge_base()}", flush=True)
    if not original.model_name:
        raise ValueError("Model name is missing.")
    run_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rows = []
    for question in qs.to_dict("records"):
        for name, system in (("Original-only", original), ("Fused", fused)):
            try:
                answer, docs, latency = system.query(question["Question"])
                sources = " | ".join(
                    f"{d.metadata['notice_id']}"
                    + (f" + {d.metadata['api_record_id']}" if d.metadata["api_record_id"] != "Not available" else "")
                    for d in docs
                )
                status = "observed"
            except Exception as exc:
                answer, sources, latency = "", "", None
                status = f"request_failed:{type(exc).__name__}:{getattr(exc, 'status_code', '') or ''}"
            rows.append({**question, "System": name, "Model": system.model_name, "Run_UTC": run_at,
                         "Actual_Response": answer, "Response_Digest": response_digest(answer),
                         "Retrieved_Sources": sources, "Latency_ms": latency, "Run_Status": status})
            print(question["Question_ID"], name, status, flush=True)
            time.sleep(1)
        pd.DataFrame(rows).to_csv(RESPONSES, index=False)
    if any(row["Run_Status"] != "observed" for row in rows):
        raise RuntimeError("Some provider requests failed. See Run_Status in the captured CSV.")


def summarize():
    results = pd.read_csv(RESPONSES, keep_default_na=False)
    expected = {(qid, name) for qid in build_benchmark_questions()["Question_ID"] for name in ("Original-only", "Fused")}
    actual = set(zip(results["Question_ID"], results["System"]))
    if len(results) != len(expected) or expected != actual or not results["Run_Status"].eq("observed").all():
        raise ValueError("The summary requires all 20 observed responses.")
    review = pd.read_csv(REVIEW, keep_default_na=False)
    keys = ["Question_ID", "System", "Response_Digest"]
    results = results.drop(columns=[c for c in review if c not in keys and c in results])
    if not results["Actual_Response"].map(response_digest).eq(results["Response_Digest"]).all():
        raise ValueError("Transcript text differs from its recorded digest.")
    reviewed = results.merge(review, on=keys, how="left", validate="one_to_one")
    allowed = {"Correct", "Partial", "Incorrect", "Appropriate abstention"}
    if len(review) != len(expected) or not reviewed["Correctness"].isin(allowed).all():
        raise ValueError("Review every captured answer against its source and use the matching transcript digest.")
    if not reviewed["Completeness"].between(0, 1).all() or not reviewed["Relevance"].isin(["Yes", "No"]).all():
        raise ValueError("Completeness must be 0–1 and relevance must be Yes or No.")

    def tally(data, status):
        return int(data["Correctness"].eq(status).sum())

    def format_group(data, subset):
        subset = data[data["Set"].eq(subset)]
        return f"{tally(subset, 'Correct')}/{len(subset)}"

    metrics = [
        ("Questions tested", len),
        ("Correct answers", lambda d: tally(d, "Correct")),
        ("Incorrect answers", lambda d: tally(d, "Incorrect")),
        ("Partial answers", lambda d: tally(d, "Partial")),
        ("Appropriate abstentions", lambda d: tally(d, "Appropriate abstention")),
        ("Set 1 original correct", lambda d: format_group(d, "Original")),
        ("Set 2 API correct", lambda d: format_group(d, "API-dependent")),
        ("Mean factual completeness", lambda d: f"{d['Completeness'].mean():.0%}"),
        ("Relevant answers", lambda d: int(d["Relevance"].eq("Yes").sum())),
        ("Answers with unsupported claims", lambda d: int(d["Unsupported_Claims"].ne("None").sum())),
        ("Mean response time (ms)", lambda d: round(pd.to_numeric(d["Latency_ms"]).mean(), 1)),
    ]
    original = reviewed[reviewed["System"].eq("Original-only")]
    fused = reviewed[reviewed["System"].eq("Fused")]
    summary = pd.DataFrame([(name, calc(original), calc(fused)) for name, calc in metrics],
                           columns=["Evaluation Parameter", "Original-only", "Enhanced fused"])
    reviewed.to_csv(RESPONSES, index=False)
    summary.to_csv(SUMMARY, index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--summarize", action="store_true", help="Summarize the reviewed current transcript.")
    args = parser.parse_args()
    (summarize if args.summarize else capture)()
