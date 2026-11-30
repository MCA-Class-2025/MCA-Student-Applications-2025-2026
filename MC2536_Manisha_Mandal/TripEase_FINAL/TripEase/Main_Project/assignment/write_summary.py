from __future__ import annotations

import json
import pandas as pd

from assignment.common import (
    API_FILE, FINAL_FILE, GEO_FUSED_FILE, ORIGINAL_FILE, REPORTS,
    WEATHER_FUSED_FILE, ensure_dirs, normalize_key, read_csv_safely,
)

DATASET_SOURCE = "https://github.com/koushik006/Places-to-visit-in-India/blob/main/Top%20Indian%20Places%20to%20Visit.csv"
WEATHER_DOCS = "https://openweathermap.org/api/current"


def nfmt(value) -> str:
    return f"{int(value):,}"


def main() -> int:
    ensure_dirs()
    original = read_csv_safely(ORIGINAL_FILE)
    original = original.loc[:, ~original.columns.astype(str).str.match(r"^Unnamed:")].copy()
    rating = pd.to_numeric(original.get("Google review rating"), errors="coerce")
    fee = pd.to_numeric(original.get("Entrance Fee in INR"), errors="coerce")
    duration = pd.to_numeric(original.get("time needed to visit in hrs"), errors="coerce")
    types = original["Type"].value_counts() if "Type" in original else pd.Series(dtype=int)
    best = original["Best Time to visit"].value_counts() if "Best Time to visit" in original else pd.Series(dtype=int)
    orig_city = original["City"].nunique() if "City" in original else 0
    normalized_city_count = original["City"].map(normalize_key).nunique() if "City" in original else 0
    geo = read_csv_safely(GEO_FUSED_FILE) if GEO_FUSED_FILE.exists() else pd.DataFrame()
    geo = geo.loc[:, ~geo.columns.astype(str).str.match(r"^Unnamed:")].copy() if not geo.empty else geo
    weather = read_csv_safely(API_FILE) if API_FILE.exists() else pd.DataFrame()
    weather_fused = read_csv_safely(WEATHER_FUSED_FILE) if WEATHER_FUSED_FILE.exists() else pd.DataFrame()
    profile_path = REPORTS / "column_quality_profile.csv"
    profile = pd.read_csv(profile_path) if profile_path.exists() else pd.DataFrame()
    original_profile = profile[profile.dataset.eq("original")] if not profile.empty else pd.DataFrame()
    missing_weekly = int(original["Weekly Off"].isna().sum()) if "Weekly Off" in original else 0
    total_cells = int(original.shape[0] * original.shape[1])
    max_missing_col = original.isna().sum().idxmax()
    max_missing_count = int(original[max_missing_col].isna().sum())
    q1, q3 = fee.quantile([.25, .75]) if fee.notna().any() else (0, 0)
    fee_upper = q3 + 1.5 * (q3-q1)
    fee_outliers = int((fee > fee_upper).sum()) if fee.notna().any() else 0
    fee_max = float(fee.max()) if fee.notna().any() else 0
    geo_coord_count = int(geo[["lat", "lon"]].notna().all(axis=1).sum()) if {"lat", "lon"}.issubset(geo.columns) else 0
    api_n = len(weather)
    api_unique = weather["City"].nunique() if "City" in weather else 0
    weather_match = int(weather_fused.get("weather_api_matched", pd.Series(dtype=bool)).fillna(False).astype(bool).sum()) if not weather_fused.empty else 0

    numeric_stats = original[[c for c in ["time needed to visit in hrs", "Google review rating", "Entrance Fee in INR", "Number of google review in lakhs"] if c in original]].apply(pd.to_numeric, errors="coerce").describe().round(3)
    stats_table = numeric_stats.to_markdown()

    corr_summary = ""
    if len(numeric_stats.columns) > 1:
        corr = original[[c for c in ["time needed to visit in hrs", "Google review rating", "Entrance Fee in INR", "Number of google review in lakhs"] if c in original]].apply(pd.to_numeric, errors="coerce").corr()
        pairs = []
        for left, right in [("Entrance Fee in INR", "Google review rating"), ("time needed to visit in hrs", "Google review rating"), ("Number of google review in lakhs", "Google review rating")]:
            if left in corr and right in corr:
                pairs.append(f"- {left} vs {right}: Pearson r = {corr.loc[left, right]:.3f}")
        corr_summary = "\n".join(pairs)

    if not weather.empty:
        api_status = f"{api_n} weather rows for {api_unique} distinct cities have been saved in `data/api_data.csv`. This is the number actually present in the file, not a guaranteed 214-city completion."
    else:
        api_status = "Not collected in this packaged run. `data/api_data.csv` is not included because a private OpenWeatherMap API key was not supplied. Run the weather collector using your own key; record the count shown by the generated CSV and collection log."

    findings = []
    if (REPORTS / "insights.md").exists():
        findings = [line for line in (REPORTS / "insights.md").read_text(encoding="utf-8").splitlines() if line.startswith("**Evidence:**") or line.startswith("## ") or line.startswith("**Interpretation:**")]
    findings_text = "\n".join(findings)

    report = f"""# TripEase Assignment – Project Results and Completion Notes

> This file is an evidence-based project report draft generated from the datasets currently in the ZIP. Sections that depend on a private API key are explicitly marked pending and must be refreshed after running the collection script.

## Part A – Original dataset and existing LLM/RAG

**Dataset:** `Top Indian Places to Visit.csv` (source file in `data/`). It contains {len(original)} attraction records, {orig_city} distinct raw City labels and {original['State'].nunique() if 'State' in original else 'N/A'} states. After case/punctuation normalization, there are {normalized_city_count} distinct city keys because `Dalhousie` and `dalhousie` are separate raw spellings for the same normalized key. The uploaded CSV has one extra index column; after dropping this non-analytical `Unnamed: 0` column, there are {original.shape[1]} meaningful attributes. They include Zone, State, City, Name, Type, Establishment Year, visit duration, Google review rating, entrance fee in INR, airport availability, weekly closure day, significance, DSLR permission, Google review count and best time to visit.

**Source note:** A matching public copy with the same filename and schema is available at [this GitHub repository]({DATASET_SOURCE}). This establishes a public matching copy, but does not prove that the repository is the original upstream publisher. Preserve the original source citation from the place where the dataset was downloaded, if available.

**Existing LLM:** Gemini (`gemini-2.5-flash` is the project default) is used as the response generator. The existing `rag/` package connects a LangGraph retrieve/respond flow to Gemini and a Chroma vector store. Its purpose is to answer travel-planning questions from retrieved TripEase records and support constrained itinerary actions, rather than inventing unsupported attractions or prices. The existing app also uses the `data/final_dataset.csv` normalized app schema.

**Examples of original-dataset questions:** How many attractions are listed? Which cities and states are covered? Which attraction has the highest Google review rating? What is the average entrance fee? Which attraction type appears most frequently? What is the best time to visit a selected attraction?

## Part B – API information and collection

**API:** OpenWeatherMap Current Weather API. Provider: OpenWeather. Purpose: enrich destination records with current weather conditions. API style: REST over HTTPS; request method: GET. Endpoint: `https://api.openweathermap.org/data/2.5/weather`. Required inputs: latitude (`lat`), longitude (`lon`) and API key (`appid`). This project requests `units=metric`, so temperatures are saved in Celsius and wind speed in metres per second. Authentication is supplied as the `appid` query parameter. The official response documentation describes temperature, feels-like temperature, min/max temperature, pressure, humidity, weather condition, visibility, wind, clouds, rain/snow and observation timestamp ([official documentation]({WEATHER_DOCS})).

**Collection workflow:** the script obtains one representative coordinate pair per city from the existing Geoapify-enriched `final_dataset.csv`, calls the current-weather endpoint once per normalized city key (up to {normalized_city_count} city requests for this source file), flattens the relevant JSON fields and saves the responses as `data/api_data.csv`. A resumable log is written to `reports/weather_collection_log.csv`.

**Current API data status:** {api_status}

The packaged script does not contain an API key and does not fake or pre-fill API results. After collection, include the actual record count and a redacted response screenshot in the final submission. Do not show the `appid` value in screenshots.

## Part C – Dataset fusion

**Common key:** `City`. The attraction dataset has multiple attractions per city; it has {orig_city} distinct raw City labels but {normalized_city_count} normalized city keys because of one case-only variant. The weather API collector stores one current observation per normalized city. Therefore the appropriate relationship is many-to-one and the script enforces one API row per normalized city key. **Join method:** left join from the original attraction table to the weather table so all original attraction rows remain present.

| Dataset | Records | Meaningful attributes | Unique cities | Exact duplicate rows |
|---|---:|---:|---:|---:|
| Original attraction dataset | {len(original)} | {original.shape[1]} | {orig_city} | {int(original.duplicated().sum())} |
| Existing Geoapify-enriched dataset | {len(geo) if not geo.empty else 'N/A'} | {geo.shape[1] if not geo.empty else 'N/A'} | {geo['City'].nunique() if 'City' in geo else 'N/A'} | {int(geo.duplicated().sum()) if not geo.empty else 'N/A'} |
| OpenWeatherMap API data | {api_n if API_FILE.exists() else 'Pending'} | {weather.shape[1] if not weather.empty else 'Pending'} | {api_unique if API_FILE.exists() else 'Pending'} | {int(weather.duplicated().sum()) if not weather.empty else 'Pending'} |
| Weather-fused dataset | {len(weather_fused) if not weather_fused.empty else 'Pending'} | {weather_fused.shape[1] if not weather_fused.empty else 'Pending'} | {weather_fused['City'].nunique() if 'City' in weather_fused else 'Pending'} | {int(weather_fused.duplicated().sum()) if not weather_fused.empty else 'Pending'} |

""" + (f"Weather matched {weather_match} attraction records in the latest `fused_weather_dataset.csv`. See `reports/fusion_validation.json` for matched/unmatched cities, duplicate API city keys, lost rows and added rows.\n" if not weather_fused.empty else "The weather fusion validation counts will be filled by `assignment.prepare_fusion` once API data has been collected. Do not describe the existing Geoapify fusion as the OpenWeatherMap fusion.\n") + f"""
## Part D – Data quality

- The original dataset contains {int(original.isna().sum().sum())} missing cells out of {total_cells} meaningful cells ({original.isna().sum().sum()/total_cells*100:.2f}%).
- The column with the most missing data is **{max_missing_col}**: {max_missing_count} missing values ({max_missing_count/len(original)*100:.2f}%). `Weekly Off` is the main missingness issue ({missing_weekly}/{len(original)} rows, {missing_weekly/len(original)*100:.2f}%). Treat missing closure days as unknown; do not infer that the attraction is open every day.
- Exact duplicate attraction rows in the original file: {int(original.duplicated().sum())}. A repeated City is expected because each row is an attraction, not a city-level record.
- Entrance fee maximum: ₹{fee_max:,.0f}; IQR upper fence: ₹{fee_upper:,.2f}; values above this fence: {fee_outliers}. IQR outliers should be reviewed, not automatically deleted, because high-priced attractions can be genuine.
- The `reports/` folder also contains numeric range validation, possible spelling/encoding checks, per-column missing-value percentages, IQR outlier details and conflicts between original values and existing Geoapify enrichment fields.

## Part E – Exploratory Data Analysis

Numeric descriptive statistics for the original attraction dataset:

{stats_table}

Bivariate Pearson correlations:

{corr_summary}

The EDA script creates: entrance-fee distribution, entrance-fee boxplot, entrance fee vs rating, visit duration vs rating, numeric correlation heatmap and a Geoapify fusion-coverage chart. After weather collection it also creates temperature vs rating and a weather/attraction correlation heatmap. All plots are generated in Python (Matplotlib/Seaborn); no Power BI is used. The statistics are exported under `reports/`.

## Part F – Before vs after fusion

The existing Geoapify-enriched file adds or enriches geographic and classification attributes such as latitude, longitude, interest/category, a second rating/price source and address. It has {geo_coord_count}/{len(geo) if not geo.empty else 0} rows with both coordinates ({geo_coord_count/len(geo)*100:.1f}% where the file exists). These fields support mapping and location-aware travel planning.

The new weather-based fusion adds city-level temperature, feels-like temperature, min/max temperature, humidity, pressure, condition description, wind, cloudiness, rain/snow, visibility and observation time. These weather attributes become available only after the API collector runs. A city-level weather snapshot is shared by every attraction row in that city; it is not an observation made at the individual attraction.

## Part G – Data insights (Finding → Evidence → Interpretation)

See `reports/insights.md` for the generated evidence-backed findings. Current source-data insights include:

{findings_text}

Weather-specific insights are added by rerunning `assignment.insights` after weather collection.

## Part H – Enhanced RAG workflow

1. Load the original dataset and the weather-fused CSV.
2. Convert every row into a text document containing field names and values; preserve attraction name/city as source metadata.
3. Retrieve relevant rows for a user query. The assignment evaluation uses Gemini embeddings + ChromaDB when configured, with local TF-IDF fallback so retrieval can be checked without cloud access.
4. Pass retrieved rows to Gemini (`gemini-2.5-flash`) when `GEMINI_API_KEY` is set. The prompt requires answers to stay within retrieved evidence and admit when a field is absent.
5. Save responses, expected-answer reference values, retrieved source labels and measured response times to `reports/rag_evaluation_results.csv`.

The existing Streamlit app's RAG flow is in `rag/agent.py`, `rag/provider.py` and `rag/vector_store.py` (LangGraph + Gemini + ChromaDB). The assignment comparison runner uses separate `rag_original` and `rag_enhanced` indexes so the two systems can be compared.

## Part I – RAG evaluation questions

`reports/rag_test_questions.csv` defines five original-data questions and five API-dependent questions. `reports/rag_evaluation_results.csv` contains the response/evidence/expected-answer fields for both RAG systems. If weather data has not been collected, API-dependent rows are explicitly marked unavailable. Review the `correctness` field manually before submitting; the script does not automatically claim a generated answer is correct.

## Part J – Before/after comparison

`reports/rag_before_after_comparison.csv` summarises the number of tests, response time and manual-review/unavailable counts. Response times from a run with `--no-llm` measure local retrieval/evidence formatting only, not Gemini generation. Once Gemini is enabled, the script records the local time for retrieval and answer generation. A final correctness/hallucination comparison requires manual review of the generated response against the expected answer and retrieved source rows.

## Part K – Deliverables included

- Original, Geoapify-enriched and normalized app datasets in `data/`.
- OpenWeatherMap collector and resumable collection log support in `assignment/collect_weather.py`.
- Cleaning and City-key fusion in `assignment/prepare_fusion.py`.
- Data quality checks in `assignment/data_quality.py`.
- Python EDA and charts in `assignment/eda.py` and `visualizations/`.
- Evidence-based findings in `assignment/insights.py` and `reports/insights.md`.
- Comparative RAG test runner in `assignment/run_rag_evaluation.py`.
- Combined runner `run_assignment.py` and setup instructions in `README_ASSIGNMENT.md`.

## Before final submission

1. Add your own OpenWeatherMap key to `.env` and collect the API data.
2. Run `python run_assignment.py` again to refresh fusion, quality checks, EDA, insights and RAG evaluation.
3. Capture one redacted API request/response screenshot and screenshots of the generated graphs.
4. Mark each RAG response `Correct` or `Incorrect` only after reviewing the evidence, and update your conclusion in Part J.
5. Keep `.env` out of your final ZIP.
"""
    (REPORTS / "assignment_summary.md").write_text(report, encoding="utf-8")
    print(f"Wrote {REPORTS / 'assignment_summary.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
