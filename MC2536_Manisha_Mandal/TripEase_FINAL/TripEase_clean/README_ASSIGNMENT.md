# TripEase Assignment Pipeline (Parts A–K)

This folder of scripts supports the dataset/API fusion, quality checks, Python EDA, insights and RAG comparison sections of the assignment. It uses the project's real attraction dataset rather than the small placeholder dataset.

## What is already present in this ZIP

- Original dataset: `data/Top Indian Places to Visit.csv` — 325 attraction records, 16 source columns before the index column is removed, and 214 distinct cities.
- Existing Geoapify-enriched dataset: `data/fused_dataset_geoapify.csv` — 325 rows with coordinates/extra enrichment fields; 324 rows have both latitude and longitude.
- Existing normalized app dataset: `data/final_dataset.csv` — 325 rows in the schema used by the Streamlit app.
- Existing application RAG: `rag/` — LangGraph flow, Gemini provider and Chroma retrieval (Gemini API key required for embeddings/generation).

**Important distinction:** the existing Geoapify files are not OpenWeatherMap API data. The new `data/api_data.csv` is created only after you run the collector using your own OpenWeatherMap key. Do not report Geoapify enrichment as weather data.

## 1. Install dependencies

From the project root, activate your existing `.venv` or create one, then run:

```powershell
python -m pip install -r requirements.txt
```

## 2. Configure API keys

Copy the example file and edit it locally:

```powershell
Copy-Item .env.example .env
```

Add your own keys to `.env`. For the assignment's weather collection, only `OPENWEATHER_API_KEY` is required. For Gemini RAG answers and Chroma embeddings, add `GEMINI_API_KEY` as well. Never upload `.env` or include it in your submission ZIP.

## 3. Collect weather for the 214 cities

Run a small test first:

```powershell
python -m assignment.collect_weather --limit 5
```

Check `data/api_data.csv` and `reports/weather_collection_log.csv`. Then collect the remaining cities:

```powershell
python -m assignment.collect_weather
```

The script resumes: cities already collected successfully are skipped. Failed cities are recorded in the collection log and can be retried by running the command again. Coordinates are taken from the existing Geoapify-enriched dataset; a city with no local coordinates is looked up through OpenWeatherMap's geocoding endpoint.

The collector uses the OpenWeatherMap **Current Weather** endpoint. It records a time-stamped snapshot (temperature, feels-like temperature, minimum/maximum temperature, humidity, pressure, conditions, wind, cloudiness, rain/snow, visibility, coordinates and observation time). It is not a multi-day forecast. See `reports/weather_data_dictionary.csv` for column descriptions and units. The collector saves the first real JSON response (with no API key in the saved body) to `reports/openweather_sample_response.json`. API plan limits and city-coordinate coverage can affect the number of successful rows; use the collection log for the actual number returned.

## 4. Clean and fuse using City

```powershell
python -m assignment.prepare_fusion
```

This creates:

- `data/cleaned_original_dataset.csv`
- `data/fused_weather_dataset.csv` (only once `data/api_data.csv` exists)
- `reports/fusion_validation.json`
- `reports/fusion_validation.csv`

The join is a **left join** from attractions to weather. `City` is repeated in the attraction dataset because a city can have several attractions. The API table is reduced to one weather observation per city, so this is a many-to-one join. The validation file records matches, unmatched rows/cities, duplicate API keys, lost/added rows and the final dimensions.

## 5. Run the complete assignment analysis

After weather collection, run:

```powershell
python run_assignment.py
```

Or let the runner collect weather too (requires the key):

```powershell
python run_assignment.py --collect-weather
```

For a local retrieval-only RAG test without Gemini generation:

```powershell
python run_assignment.py --no-llm
```

The runner creates or refreshes:

### Reports (`reports/`)

- `column_quality_profile.csv` — dimensions, types, missing counts/percentages and unique values.
- `dataset_quality_summary.json` — duplicate rows, identifiers, city counts and null totals.
- `numeric_validation.csv` — numeric range checks.
- `consistency_checks.csv` — whitespace, case variants, possible spelling/encoding issues.
- `numeric_outliers_iqr.csv` — IQR fences and candidate outlier counts. An outlier is not automatically an error.
- `existing_fusion_conflicts.csv` — differences between original ratings/fees and existing Geoapify enrichment fields where comparable.
- `fusion_validation.json` and `.csv` — weather join validation after API collection.
- `dataset_comparison.csv` — side-by-side dimensions, city counts, missing cells and duplicates for available/pending datasets.
- `weather_data_dictionary.csv` — field descriptions and units for the flattened API CSV.
- `openweather_sample_response.json` — one real, key-free JSON response saved automatically after the first successful API call.
- `original_numeric_descriptive_stats.csv`, correlation and category count tables.
- `insights.md` and `insights.csv` — evidence-based findings.
- `rag_evaluation_results.csv`, `rag_retrieval_evidence.csv`, `rag_before_after_comparison.csv` and `rag_evaluation_metadata.json`.

### Visualizations (`visualizations/`)

The Python EDA generates entrance-fee distribution and boxplot, two relationship plots, a correlation heatmap and a fusion coverage plot. Once weather data exists, it also generates weather-versus-rating and weather/attraction correlation plots. All graphs are produced with Python Matplotlib/Seaborn; Power BI is not used.

### RAG comparison

`assignment.run_rag_evaluation` tests five original-data questions and five API-dependent questions against `rag_original` and `rag_enhanced`. It uses Gemini embeddings + ChromaDB when the Gemini key and dependencies are configured; otherwise it falls back to local TF-IDF retrieval. Gemini generation is optional. Responses are marked **Manual review required** rather than being falsely labeled correct; review each response against `expected_answer` and `retrieved_sources`, then update the `correctness` column to `Correct` or `Incorrect` for the final report.

The weather-dependent questions are marked unavailable for the original-data system because that dataset does not contain live weather fields. Before weather collection, enhanced weather questions are also marked unavailable; they become evaluable after the API collection and fusion steps.

## 6. Run the Streamlit application

The `.env.example` now points the app to `data/final_dataset.csv`, which has the columns expected by the app. Once configured:

```powershell
streamlit run app.py
```

## 7. What not to claim in the report

- Do not state that 214 weather records were successfully collected until `data/api_data.csv` shows the actual count.
- Do not call the current-weather snapshot a forecast.
- Do not treat repeated `City` values in the attraction table as duplicate attraction rows.
- Do not automatically delete IQR outliers; check whether the value is valid (for example, a high entrance fee may be genuine).
- Do not claim RAG answers are correct until the response is compared with evidence and marked after review.
- A city-level weather row is shared across that city's attractions; it is not weather measured at each individual attraction.

## Core Python modules

```text
assignment/
  common.py
  collect_weather.py
  prepare_fusion.py
  data_quality.py
  eda.py
  insights.py
  run_rag_evaluation.py
run_assignment.py
reports/
visualizations/
```
