# NoticeSenseAI

NoticeSenseAI is an MCA project by Rajasee Kumbhar at SNDT Women’s University. The Streamlit app answers questions about uploaded college circulars and searches a reviewed corpus enriched with historical campus-date API data. The FastAPI gateway exposes the same Q&A, the fused CSV and the reviewed comparison.

## Professor’s review guide

**Rajasee Kumbhar · MC2533**

**Browse by topic:** [LLM](LLM/) · [DASHBOARD](DASHBOARD/) · [EDA](EDA/) · [FUSION](FUSION/) · [SCREENSHOTS](SCREENSHOTS/)

| What to check | Where to start |
|---|---|
| Phase 1 · Parts A–E | [Phase 1 report](report/phase_1_report.pdf) |
| Phase 2 · Parts F–K | [Phase 2 report](report/phase_2_report.pdf) |
| Full submission | [Final technical report](report/project_report.pdf) · [Parts A–K checklist](report/assignment_compliance.md) |
| Data fusion | [Original CSV](data/original_dataset.csv) · [API CSV](data/api_dataset.csv) · [Fused CSV](data/fused_dataset.csv) · [Validation](report/data_quality/fusion_validation.json) |
| EDA | [Executed notebook](notebooks/fusion_eda.ipynb) · [Fusion chart](SCREENSHOTS/12_eda_fusion_aqi_by_category.png) |
| LLM and RAG | [Comparison](report/llm_before_after_summary.csv) · [20 reviewed responses](report/llm_evaluation_results.csv) |
| Application evidence | [Original Q&A](SCREENSHOTS/14_original_llm.png) · [API request](SCREENSHOTS/15_api_request_response.png) · [Fused Q&A](SCREENSHOTS/16_enhanced_llm.png) |

## Run on Windows

Use the prepared Python 3.12 virtual environment from the project root. Start each server in its own PowerShell window.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

```powershell
.\.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Open [Streamlit](http://localhost:8501) and [FastAPI Swagger](http://127.0.0.1:8000/docs). For a fresh checkout, install Python 3.12 and create the environment first.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Set `GROQ_API_KEY` in the local `.env` for Q&A. The default Groq model is `openai/gpt-oss-20b`. The MiniLM model needs a first-run download if it is absent from the model cache. Authenticate to FastAPI with the `X-API-Key` header using `NOTICESENSE_API_KEY` from `.env`.

## Demonstration

1. Upload `data/notices/list-of-documents-for-mca-admission.pdf` and choose **Query Uploaded PDF Notice(s)**. Ask for the MCA admission demand draft amount.
2. Choose **Search Fused Notice Knowledge Base** and ask *For notice NOT_SNDT_003, what were the Open-Meteo maximum temperature and maximum wind speed on the Pune entrance-test date?* The source is the API record for 21 July 2025.
3. Open **Dataset Fusion & Validation** for the three CSVs and data quality, **EDA & Visualizations** for six fused figures and five findings, and **LLM Evaluation Benchmark** for the paired review.

### Verification snapshot

| Item | Current result |
|---|---:|
| Original notices | 35 × 31 |
| Requested API campus-dates | 19 × 26 |
| Fused notices | 35 × 56 |
| Structurally matched / unmatched notices | 19 / 16 |
| Notices with weather and modeled air quality | 17 |
| Duplicate raw API keys / rows lost / rows multiplied | 0 / 0 / 0 |
| Fused missing cells | 765 / 1,960 (39.03%) |
| Matched 10-question benchmark | Original-only 4 correct, 1 partial, 5 appropriate abstentions. Fused 10 correct. |

The benchmark uses the same 35 notices, model, prompt and retrieval settings for both systems. It shows the benefit of API fields on these five API questions. The original-only index withheld all five unavailable answers and one otherwise relevant answer included an invented API ID. The historical uploaded-PDF assistant is a separate original-app demonstration.

## Regenerate the evidence

Run from the repository root. The source review keeps the existing 35 PDFs and stable IDs. The standard API run replays archived responses. Use `--live` when a corrected key needs recollection.

```powershell
.\.venv\Scripts\python.exe src/collect_official_notices.py
.\.venv\Scripts\python.exe src/api_collection.py
.\.venv\Scripts\python.exe src/data_fusion.py
.\.venv\Scripts\python.exe src/llm_rag.py
.\.venv\Scripts\python.exe src/generate_visualizations.py
.\.venv\Scripts\python.exe src/create_notebook.py
.\.venv\Scripts\python.exe src/execute_notebook.py
.\.venv\Scripts\python.exe report/generate_pdf_report.py
```

Running `src/llm_evaluation.py` creates a fresh paired Groq transcript. Inspect the responses against the source PDFs and raw API records, replace the rows in `report/llm_answer_review.csv` with the reviewed transcript digests, and run `src/llm_evaluation.py --summarize`. Rating notes are tied to a particular transcript.

- [Phase 1 report](report/phase_1_report.pdf), [Phase 2 report](report/phase_2_report.pdf), and [final technical report](report/project_report.pdf).
- [Parts A–K compliance](report/assignment_compliance.md), [benchmark responses](report/llm_evaluation_results.csv), [review](report/llm_answer_review.csv), and [comparison](report/llm_before_after_summary.csv).
- [Source review](data/notice_source_review.csv), [manifest](data/official_notice_manifest.csv), [fusion and quality evidence](report/data_quality/), [EDA notebook](notebooks/fusion_eda.ipynb), and [screenshots](SCREENSHOTS/).
- [Successful API request and response](report/api_request_response.json). External API references include [Nominatim](https://nominatim.org/release-docs/latest/api/Search/), [its usage policy](https://operations.osmfoundation.org/policies/nominatim/), [Open-Meteo historical weather](https://open-meteo.com/en/docs/historical-weather-api), [Open-Meteo air quality](https://open-meteo.com/en/docs/air-quality-api), and [Hipo Universities](https://github.com/Hipo/university-domains-list-api).

The data join uses `(Campus, Analysis_Date)` and keeps date roles separate. Some date, campus and fee fields remain blank where the PDFs do not establish them. The Churchgate geocode lookup returned no result, so those rows have no environmental enrichment. Hipo lacked VJTI entries and may contain domain aliases. Weather and AQ are gridded historical model estimates. The unsuccessful REST Countries experiment is excluded from the fused dataset. OpenStreetMap data © OpenStreetMap contributors.

Local development secrets, environments, indexes and backups are excluded from the submission. `src/generate_datasets.py` is historical synthetic example code with a disabled CLI. The older root practical PDF is historical and is excluded from the submission. The course submission dates are administrative records. GitHub publication requires a separately approved action.
