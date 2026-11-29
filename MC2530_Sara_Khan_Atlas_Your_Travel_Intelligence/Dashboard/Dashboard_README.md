# Atlas — Travel Intelligence Dashboard

Atlas is the dashboard layer of the **Travel Destination Intelligence System**. It turns a curated attraction dataset and its available API-enrichment fields into destination analytics, travel-planning context, data-quality insights and a front end for a local RAG-based AI copilot.

> **Important:** Counts and comparisons describe the curated dataset loaded by the application. They are not a census of all attractions worldwide, visitor statistics or verified popularity rankings.

## Dashboard capabilities

### 1. Dashboard overview

The main dashboard includes shared filters for:
- Country
- Attraction category
- Quick search across attraction name, city, country and category

Six KPI cards summarise the currently filtered data:
- Attraction records
- Countries represented
- Country–city pairs
- Categories
- Records with coordinates
- Records with at least one selected enrichment field populated

### 2. Ten analytical visualisations

| No. | Visualisation | What it helps investigate |
|---:|---|---|
| 01 | Country → city → category treemap | Relative representation of country/city/category groups |
| 02 | Hierarchical sunburst | Country and attraction-category composition |
| 03 | Country × category heatmap | Category concentration across represented countries |
| 04 | Geographic scatter map | Spatial distribution of records with valid coordinates |
| 05 | City concentration bubble chart | City groups with more attraction records |
| 06 | Destination metadata scatter plot | Relationships between available Wikidata/search metadata signals |
| 07 | Metadata parallel-coordinates profile | Relative category-level metadata profiles after min–max scaling |
| 08 | Forecast climate scatter plot | Forecast maximum temperature against maximum rain probability |
| 09 | PageRank box plot | Distribution of Wikidata PageRank across leading categories |
| 10 | Sitelink violin plot | Distribution of Wikimedia sitelink counts across leading categories |

Every visualisation includes a plain-language “How to read this” explanation. Graphs 09 and 10 are placed side by side because they are compact distribution summaries; the other main dashboard visualisations use a larger layout.

#### Interpretation notes
- PageRank, sitelinks and search-impression deciles are metadata signals, not tourist arrivals or popularity scores.
- The climate chart uses available short-range forecast fields. It is not a long-term climate or seasonal-suitability model.
- Extreme PageRank values above the 99th percentile are excluded from the metadata scatter chart only when the outlier rule applies (at least 20 valid records). The source CSV/Excel data is not modified.
- Map clusters represent dataset records, not visitor density.

### 3. Plan a trip
Users can filter by country, city/place and attraction interest. Dataset-backed inspiration cards open a destination guide with:
- Attractions represented in the selected city
- Available Wikipedia/Wikidata descriptions and links
- Available weather and public-holiday enrichment
- General seasonal orientation based on latitude, clearly labelled as guidance rather than a climate recommendation
- A hand-off to the AI Copilot for an itinerary prompt

### 4. AI Copilot
The Copilot page provides country and place context, a planning-intent selector, suggested prompts and a chat interface. It calls `answer()` from `LLM/rag_engine.py`.

The local RAG environment must be configured for responses to work. The dashboard does not replace the LLM setup, Ollama runtime, Qwen model or FAISS index.

### 5. Destination explorer
Search attraction names, cities, countries, categories and Wikipedia summaries. The page displays available metadata and enrichment fields and allows the current result set to be downloaded as CSV.

### 6. Data & API health
The page reports:
- Rows and columns in the current view
- Total missing cells
- Field completeness
- Missing-value profile
- Enrichment-field coverage
- API processing log, when `reports/api_processing_log.csv` exists

Missing values can reflect provider coverage limits, unavailable source facts or failed requests; they do not prove that a real-world fact does not exist.

## Data loading

The app searches for the first available non-empty data source in this order:

1. `data/travel_attractions_enriched.csv`
2. `data/travel_attractions_1500.csv`
3. `data/travel_attractions_master.xlsx` (uses the `Attractions` sheet when available)

The dashboard standardises selected text and numeric fields in memory for display. It does not edit the source workbook or CSV.

## Integrated data providers

The project information page identifies these five providers:

- **Open-Meteo** — forecast and recent historical weather fields
- **Wikipedia REST** — attraction summaries and page links
- **Wikidata** — structured entity descriptions and properties
- **Frankfurter** — reference currency exchange rates
- **Nager.Date** — public holidays for supported countries

Provider coverage and returned fields may vary by country and record.

## Project structure

The dashboard expects the following project-root structure:

```text
Travel_Destination_Intelligence/
├── Dashboard/
│   ├── app.py
│   ├── README.md
│   └── screenshots/
├── LLM/
│   └── rag_engine.py
├── EDA/
├── Fusion/
├── data/
│   ├── travel_attractions_enriched.csv
│   ├── travel_attractions_1500.csv
│   └── travel_attractions_master.xlsx
├── reports/
│   └── api_processing_log.csv
└── requirements.txt
```

Only files that are actually present need to be included. The screenshot folder is for project documentation images.

## Installation and launch

Run these commands from the **project root**, not from inside the `Dashboard` folder.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run Dashboard/app.py
```

If the application is already running, stop it with `Ctrl+C` before restarting.

## Screenshot checklist

Save screenshots in `Dashboard/screenshots/`. Suggested filenames:

1. `01_dashboard_overview.png` — hero, filters and KPI cards
2. `02_treemap_sunburst.png` — visualisations 01–02
3. `03_heatmap_map.png` — visualisations 03–04
4. `04_city_metadata.png` — visualisations 05–06
5. `05_metadata_climate.png` — visualisations 07–08
6. `06_distribution_charts.png` — visualisations 09–10
7. `07_dark_theme.png` — dashboard in Dark theme
8. `08_trip_planner.png` — destination guide
9. `09_ai_copilot.png` — Copilot page with a working sample response
10. `10_data_health.png` — completeness and enrichment coverage

Capture the AI Copilot screenshot only after confirming that the local RAG engine is running correctly.

## Current interactions and final-stage enhancement

The current implementation includes:
- Shared country/category/search filters
- Metadata category selector
- Climate temperature and rain-probability range sliders
- Plotly hover details, zoom and pan controls
- Legend-based category isolation

Deeper cross-chart interactions are intentionally deferred until the final development stage. Possible enhancements include selecting a country on the map or treemap to filter other charts, selecting a heatmap cell to open a country/category view, and selecting a city bubble to open its destination guide.

## Known limitations

- The sample is curated and must not be described as a complete global attraction catalogue.
- Weather fields are snapshots/short-range summaries as stored in the enrichment file, not multi-year climate normals.
- Seasonal guidance is general and based on latitude; travellers should verify local conditions and opening information before booking.
- Some API fields may be missing because of provider coverage or request limitations.
- AI Copilot functionality depends on the local LLM and FAISS setup.

## Documentation

See `Atlas_Travel_Intelligence_Dashboard_Documentation.docx` for the detailed dashboard description, explanation of each chart, page-by-page functionality, limitations, screenshot checklist and suggested resume description.
