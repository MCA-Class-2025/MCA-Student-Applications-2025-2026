# Atlas — Travel Destination Intelligence

A portfolio-ready travel intelligence application built around the Audiala Places curated attraction sample, five API enrichment providers, interactive analytics and a local retrieval-augmented AI copilot.

## Product experience

- **Dashboard:** eight dataset-specific analytical visualisations, interactive filters, KPI cards and interpretation notes.
- **Plan a trip:** country/place selectors, destination inspiration cards, attraction details and available weather/holiday context.
- **AI Copilot:** conversational travel assistant with country/place context and suggested prompts.
- **Destination explorer:** searchable attraction catalogue with downloadable results.
- **Data & API health:** field completeness, missing-value profile and enrichment coverage.
- **Appearance switch:** Light and Dark themes; the selected appearance is applied across the workspace.

## Project structure

```text
Travel_Destination_Intelligence_Pro/
├── Dashboard/app.py
├── LLM/rag_engine.py
├── Fusion/api_enrichment.py
├── EDA/run_eda.py
├── data/                 # copy your local data files here
├── reports/
├── tests/
├── requirements.txt
└── README.md
```

## 1. Prepare your existing data

Copy your existing `data` folder into this project root. At minimum, use one of:
- `data/travel_attractions_enriched.csv` (recommended)
- `data/travel_attractions_1500.csv`
- `data/travel_attractions_master.xlsx`

For the RAG assistant, also copy these if they exist:
- `data/faiss_attractions.index`
- `data/rag_documents.json`

Do not commit API cache, virtual environments or large temporary source files.

## 2. Install and run (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run Dashboard/app.py
```

## 3. Enable the local AI copilot

Install and start Ollama, then:

```powershell
ollama pull qwen2.5:3b
python -c "import sys; sys.path.insert(0, 'LLM'); from rag_engine import build_index; print(build_index())"
```

The first index build downloads `sentence-transformers/all-MiniLM-L6-v2`. The copilot uses retrieved attraction records and the local Qwen model. If Ollama is unavailable, the dashboard and non-AI pages remain usable.

## 4. Run EDA

```powershell
python EDA/run_eda.py
```

Outputs are saved under `reports/`.

## 5. Run API enrichment

The existing five-provider pipeline is retained. It writes the enriched CSV, workbook and API log under the root `data/` and `reports/` folders:

```powershell
python Fusion/api_enrichment.py --limit 50
python Fusion/api_enrichment.py --all
```

Use a small pilot first. Provider coverage varies by country and provider. API terms, fair-use limits and attribution requirements apply.

## Analytical interpretation

- This is a curated sample, not a census of all tourist attractions worldwide.
- PageRank, sitelinks and search-impression deciles are metadata signals, not visitor counts or direct popularity measurements.
- The weather enrichment contains forecast summaries and recent historical summaries, not a full daily multi-year climate series. The dashboard does not fabricate monthly seasonality from these fields.
- Exchange rates are reference rates; they are not guaranteed transaction rates.
- Public holiday coverage depends on Nager.Date country support.
- Spatial coordinates can be imprecise; geographic patterns should be interpreted as indicative.

## Resume description

**Atlas — Travel Destination Intelligence:** Built a multi-source travel analytics platform combining a curated global attractions dataset, five external APIs, interactive geospatial and metadata analytics, and a local FAISS + Sentence Transformers + Qwen RAG copilot. Implemented destination discovery, data-quality monitoring and context-aware trip planning in Streamlit.
