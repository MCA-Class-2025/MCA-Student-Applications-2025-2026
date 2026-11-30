from __future__ import annotations

import argparse
import json
import os
import time
import shutil
from pathlib import Path
from typing import Any, Callable

import pandas as pd
from dotenv import load_dotenv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from assignment.common import (
    API_FILE, FINAL_FILE, ORIGINAL_FILE, REPORTS, WEATHER_FUSED_FILE,
    ARTIFACTS, ensure_dirs, normalize_key, read_csv_safely,
)

QUESTIONS = [
    ("original", "How many attraction records are in the original dataset?", "record_count"),
    ("original", "How many different cities are covered by the attractions dataset?", "city_count"),
    ("original", "Which attraction has the highest Google review rating?", "top_rating"),
    ("original", "What is the average entrance fee in Indian rupees?", "average_fee"),
    ("original", "Which attraction type appears most often in the dataset?", "top_type"),
    ("api", "Which city had the highest current temperature in the collected OpenWeatherMap data?", "hottest_city"),
    ("api", "Which city had the lowest current temperature in the collected OpenWeatherMap data?", "coldest_city"),
    ("api", "Which city had the highest humidity in the collected OpenWeatherMap data?", "highest_humidity"),
    ("api", "Which city had the strongest wind speed in the collected OpenWeatherMap data?", "strongest_wind"),
    ("api", "Which cities had rain recorded in the current weather snapshot?", "rain_cities"),
]


def safe_num(df: pd.DataFrame, col: str) -> pd.Series:
    return pd.to_numeric(df[col], errors="coerce") if col in df else pd.Series(dtype=float)


def expected_answer(df: pd.DataFrame, kind: str, weather_available: bool) -> str:
    if kind == "record_count":
        return f"{len(df)} attraction records."
    if kind == "city_count":
        city_col = "City" if "City" in df else "destination"
        normalized_count = df[city_col].map(normalize_key).replace("", pd.NA).nunique()
        return f"{normalized_count} distinct normalized city keys ({df[city_col].nunique()} raw city labels)."
    if kind == "top_rating":
        if "Google review rating" not in df:
            return "Rating field is not available."
        rating = safe_num(df, "Google review rating")
        if rating.notna().sum() == 0: return "No rating values are available."
        row = df.loc[rating.idxmax()]
        return f"{row.get('Name', row.get('name', 'Unknown'))} with rating {rating.max():.1f}/5."
    if kind == "average_fee":
        fee = safe_num(df, "Entrance Fee in INR")
        return f"₹{fee.mean():.2f} average among {fee.notna().sum()} records with a fee value." if fee.notna().sum() else "No fee data available."
    if kind == "top_type":
        if "Type" not in df: return "Attraction type is unavailable."
        counts = df["Type"].dropna().value_counts()
        return f"{counts.index[0]} ({int(counts.iloc[0])} records)." if len(counts) else "No attraction types available."
    weather_cols = {"temperature_c", "humidity_pct", "wind_speed_mps", "weather_description"}
    if not weather_available or not weather_cols.intersection(df.columns):
        return "Not answerable from the original dataset; OpenWeatherMap collection has not been completed."
    if kind in ("hottest_city", "coldest_city"):
        s = safe_num(df, "temperature_c")
        if not s.notna().any(): return "No temperature values available."
        i = s.idxmax() if kind == "hottest_city" else s.idxmin()
        return f"{df.loc[i, 'City']} at {s.loc[i]:.1f}°C."
    if kind == "highest_humidity":
        s = safe_num(df, "humidity_pct")
        if not s.notna().any(): return "No humidity values available."
        i = s.idxmax(); return f"{df.loc[i, 'City']} at {s.loc[i]:.0f}% humidity."
    if kind == "strongest_wind":
        s = safe_num(df, "wind_speed_mps")
        if not s.notna().any(): return "No wind speed values available."
        i = s.idxmax(); return f"{df.loc[i, 'City']} at {s.loc[i]:.1f} m/s."
    if kind == "rain_cities":
        if "rain_1h_mm" in df:
            rain = safe_num(df, "rain_1h_mm").fillna(0)
            names = df.loc[rain.gt(0), "City"].astype(str).drop_duplicates().tolist()
        elif "weather_description" in df:
            names = df.loc[df.weather_description.astype(str).str.contains("rain", case=False, na=False), "City"].astype(str).drop_duplicates().tolist()
        else: names = []
        return ", ".join(names[:20]) if names else "No rain was recorded in the collected snapshot."
    return "Expected answer not defined."


def docs_from_df(df: pd.DataFrame) -> list[str]:
    docs = []
    for _, row in df.iterrows():
        parts = []
        for key, value in row.items():
            if pd.notna(value):
                parts.append(f"{key}: {value}")
        docs.append(" | ".join(parts))
    # A compact, dataset-level evidence document makes aggregate questions retrievable.
    summary = [f"Dataset summary: {len(df)} rows."]
    city_col = "City" if "City" in df.columns else "destination" if "destination" in df.columns else None
    if city_col:
        summary.append(f"Unique cities: {df[city_col].nunique()}.")
    if "State" in df.columns:
        summary.append(f"Unique states: {df['State'].nunique()}.")
    if "Google review rating" in df.columns:
        ratings = pd.to_numeric(df["Google review rating"], errors="coerce")
        if ratings.notna().any():
            idx = ratings.idxmax()
            summary.append(f"Average Google review rating: {ratings.mean():.2f}/5.")
            summary.append(f"Highest rated attraction: {df.loc[idx].get('Name', 'Unknown')} ({ratings.loc[idx]:.1f}/5).")
    if "Entrance Fee in INR" in df.columns:
        fees = pd.to_numeric(df["Entrance Fee in INR"], errors="coerce")
        if fees.notna().any():
            summary.append(f"Average entrance fee: INR {fees.mean():.2f}; median INR {fees.median():.2f}; maximum INR {fees.max():.2f}.")
    if "Type" in df.columns:
        counts = df["Type"].dropna().value_counts()
        if len(counts): summary.append(f"Most frequent attraction type: {counts.index[0]} ({int(counts.iloc[0])} rows).")
    if city_col and "temperature_c" in df.columns:
        weather = df.drop_duplicates(subset=[city_col])
        for column, label, is_max in [("temperature_c", "hottest city", True), ("temperature_c", "coldest city", False), ("humidity_pct", "highest humidity city", True), ("wind_speed_mps", "strongest wind city", True)]:
            if column in weather:
                values = pd.to_numeric(weather[column], errors="coerce")
                if values.notna().any():
                    idx = values.idxmax() if is_max else values.idxmin()
                    summary.append(f"{label}: {weather.loc[idx, city_col]} ({values.loc[idx]} {column}).")
        if "rain_1h_mm" in weather:
            rain = pd.to_numeric(weather["rain_1h_mm"], errors="coerce").fillna(0)
            names = weather.loc[rain.gt(0), city_col].astype(str).tolist()
            summary.append("Cities with recorded rain: " + (", ".join(names[:20]) if names else "none recorded") + ".")
    docs.append(" ".join(summary))
    return docs


def answer_with_gemini(question: str, context: str, api_key: str, model: str) -> str:
    from langchain_google_genai import ChatGoogleGenerativeAI
    llm = ChatGoogleGenerativeAI(model=model, google_api_key=api_key, temperature=0)
    prompt = (
        "Answer the question using only the supplied CSV record context. "
        "If the answer is not contained in the context, say that the dataset does not contain it. "
        "Do not invent facts. Include relevant city/place names and numeric units.\n\n"
        f"QUESTION: {question}\n\nRETRIEVED RECORDS:\n{context}"
    )
    result = llm.invoke(prompt)
    return str(result.content)



def build_retriever(df: pd.DataFrame, system_name: str, api_key: str, top_k: int):
    """Prefer Gemini embeddings + persistent Chroma when configured; otherwise use local TF-IDF."""
    docs = docs_from_df(df)
    labels = []
    for _, row in df.iterrows():
        place = row.get("Name", row.get("name", "record"))
        city = row.get("City", row.get("destination", ""))
        labels.append(f"{place} ({city})")
    labels.append("Dataset summary statistics")
    embedding_model = os.getenv("GEMINI_EMBEDDING_MODEL", "models/gemini-embedding-001")
    if api_key:
        try:
            from langchain_core.documents import Document
            from langchain_google_genai import GoogleGenerativeAIEmbeddings
            from langchain_chroma import Chroma
            directory = ARTIFACTS / f"chroma_{system_name}"
            if directory.exists():
                shutil.rmtree(directory)
            embeddings = GoogleGenerativeAIEmbeddings(model=embedding_model, google_api_key=api_key)
            lang_docs = []
            for idx, page in enumerate(docs):
                row = df.iloc[idx] if idx < len(df) else None
                lang_docs.append(Document(page_content=page, metadata={
                    "row_index": idx,
                    "name": str(row.get("Name", row.get("name", ""))) if row is not None else "Dataset summary",
                    "city": str(row.get("City", row.get("destination", ""))) if row is not None else "All cities",
                }))
            vectorstore = Chroma(
                collection_name=f"tripease_{system_name}",
                embedding_function=embeddings,
                persist_directory=str(directory),
            )
            if lang_docs:
                vectorstore.add_documents(lang_docs)
            def chroma_retrieve(question: str):
                found = vectorstore.similarity_search(question, k=max(1, top_k))
                pages = [item.page_content for item in found]
                srcs = [f"{item.metadata.get('name', 'record')} ({item.metadata.get('city', '')})" for item in found]
                return pages, srcs, None
            return chroma_retrieve, "Gemini embeddings + ChromaDB", docs
        except Exception as exc:
            print(f"WARNING: Chroma/Gemini embedding setup failed for {system_name}; using TF-IDF instead: {exc}")
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", max_features=50000)
    matrix = vectorizer.fit_transform(docs) if docs else None
    def tfidf_retrieve(question: str):
        if matrix is None:
            return [], [], 0.0
        qvec = vectorizer.transform([question])
        scores = cosine_similarity(qvec, matrix).ravel()
        indices = scores.argsort()[::-1][:max(1, top_k)]
        pages = [docs[int(i)] for i in indices]
        srcs = [labels[int(i)] for i in indices]
        top_score = float(scores[int(indices[0])]) if len(indices) else 0.0
        return pages, srcs, top_score
    return tfidf_retrieve, "local TF-IDF cosine similarity", docs


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare original-data and weather-enhanced TripEase RAG responses.")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--no-llm", action="store_true", help="Use fully local TF-IDF retrieval and skip Gemini embeddings and answer generation.")
    args = parser.parse_args()
    ensure_dirs(); load_dotenv()
    original = read_csv_safely(ORIGINAL_FILE)
    enhanced_path = WEATHER_FUSED_FILE if WEATHER_FUSED_FILE.exists() else (FINAL_FILE if not (FINAL_FILE.parent / "fused_dataset_geoapify.csv").exists() else FINAL_FILE.parent / "fused_dataset_geoapify.csv")
    enhanced = read_csv_safely(enhanced_path)
    api_ready = WEATHER_FUSED_FILE.exists() and API_FILE.exists()
    api_df = read_csv_safely(API_FILE) if API_FILE.exists() else pd.DataFrame()
    if api_ready:
        # Weather metrics are unique per city; join them to an attraction-level table for RAG records.
        question_df = read_csv_safely(WEATHER_FUSED_FILE)
    else:
        question_df = enhanced
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    use_llm = bool(api_key) and not args.no_llm
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    result_rows: list[dict[str, Any]] = []
    retrieval_rows: list[dict[str, Any]] = []
    retrievers = {}
    retriever_modes = {}
    retriever_key = "" if args.no_llm else api_key
    for system_name, source_df in [("rag_original", original), ("rag_enhanced", question_df)]:
        if source_df is not None and not source_df.empty:
            retrievers[system_name], retriever_modes[system_name], _ = build_retriever(source_df, system_name, retriever_key, args.top_k)

    for category, question, kind in QUESTIONS:
        for system_name, source_df, weather_available in [
            ("rag_original", original, False),
            ("rag_enhanced", question_df, api_ready),
        ]:
            # API questions must not be answered from the original-only table.
            if category == "api" and not weather_available:
                if system_name == "rag_original":
                    response = "The original attraction dataset has no live weather fields, so this question is not answerable by the original-data system."
                    expected = "Not available in original dataset."
                else:
                    response = "Weather API data has not been collected yet. Run assignment.collect_weather and assignment.prepare_fusion."
                    expected = "Weather data not collected yet."
                result_rows.append({"system": system_name, "category": category, "question": question, "response": response, "expected_answer": expected, "retrieved_sources": "None", "response_time_seconds": 0.0, "correctness": "Not evaluated – required weather data unavailable"})
                continue

            if system_name not in retrievers:
                result_rows.append({"system": system_name, "category": category, "question": question, "response": "No records available.", "expected_answer": "No records available.", "retrieved_sources": "None", "response_time_seconds": 0.0, "correctness": "Not evaluated"})
                continue
            started = time.perf_counter()
            context_docs, source_labels, top_score = retrievers[system_name](question)
            context = "\n".join(context_docs)
            if use_llm:
                try:
                    response = answer_with_gemini(question, context, api_key, model_name)
                except Exception as exc:
                    response = "Gemini generation failed; retrieved evidence is listed below. " + context[:1800] + f"\nError: {str(exc)[:180]}"
            else:
                response = "Retrieved evidence (local TF-IDF RAG; no Gemini generation):\n" + "\n".join(context_docs[:3])
            elapsed = round(time.perf_counter() - started, 3)
            expected = expected_answer(source_df, kind, weather_available)
            # Correctness is deliberately left for human review: a retrieved response must be checked against all supporting records.
            result_rows.append({
                "system": system_name, "category": category, "question": question,
                "response": response, "expected_answer": expected,
                "retrieved_sources": "; ".join(source_labels),
                "response_time_seconds": elapsed, "correctness": "Manual review required",
            })
            retrieval_rows.append({"system": system_name, "retriever": retriever_modes.get(system_name, "unknown"), "question": question, "top1_similarity": round(float(top_score), 4) if top_score is not None else "", "retrieved_sources": "; ".join(source_labels)})

    results = pd.DataFrame(result_rows)
    pd.DataFrame([{"category": c, "question": q, "expected_answer_type": k} for c, q, k in QUESTIONS]).to_csv(REPORTS / "rag_test_questions.csv", index=False, encoding="utf-8-sig")
    results.to_csv(REPORTS / "rag_evaluation_results.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(retrieval_rows).to_csv(REPORTS / "rag_retrieval_evidence.csv", index=False, encoding="utf-8-sig")
    comparison = results.groupby("system").agg(
        questions_tested=("question", "count"),
        avg_response_time_seconds=("response_time_seconds", "mean"),
        manual_review_count=("correctness", lambda s: int(s.astype(str).str.contains("Manual review").sum())),
        not_evaluated_count=("correctness", lambda s: int(s.astype(str).str.contains("Not evaluated").sum())),
    ).reset_index()
    comparison.to_csv(REPORTS / "rag_before_after_comparison.csv", index=False, encoding="utf-8-sig")
    metadata = {
        "retriever": retriever_modes,
        "generator": f"Gemini model {model_name}" if use_llm else "Disabled; retrieved evidence only",
        "weather_api_data_available": bool(api_ready),
        "enhanced_dataset_used": str(enhanced_path.name),
        "correctness_policy": "Generated answers are marked Manual review required rather than falsely claiming correctness. Review response against expected_answer and retrieved_sources, then update correctness to Correct/Incorrect.",
    }
    (REPORTS / "rag_evaluation_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Saved {len(results)} RAG test rows to {REPORTS / 'rag_evaluation_results.csv'}")
    print(comparison.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
