# TripEase – AI Travel Planner

**Student:** Manisha Mandal  
**Roll Number:** MC2536

TripEase is a Python and Streamlit travel-planning application. It combines a bundled Indian attractions dataset with optional third-party services for destination geocoding, places, weather forecasts, currency conversion, and events. It supports itinerary planning, recommendations, budget estimates, data fusion, and interactive analytics.

> **Data and API transparency:** The included CSV files are bundled project data and previously prepared enrichment outputs. They are not evidence of a fresh live API collection. Live services require the relevant API keys. Unknown or geographically implausible coordinates are left missing rather than guessed.

## Main features

- Streamlit travel-planning interface with trip inputs and itinerary generation.
- Attraction, hotel, restaurant, event, and activity enrichment when supported APIs are configured.
- Budget and interest-based recommendation logic.
- Currency conversion through Frankfurter.
- Weather, geocoding, points of interest, and event lookup integrations.
- Data fusion and data quality scripts.
- Data Science & Analytics section with dataset summaries, destination comparisons, distributions, weather charts, correlations, and quality checks.
- Optional RAG travel assistant components under `Main_Project/rag/`.

## Technologies

Python 3.11+, Streamlit, Pandas, NumPy, Plotly, Requests, python-dotenv, Matplotlib, Seaborn, scikit-learn, Jupyter, LangChain/Chroma (optional RAG components).

## Folder structure

```text
TripEase/
├── Dashboard/                 # Final PNG visualizations
├── Documents/                 # Final PDF report only
├── EDA/
│   ├── Data_Cleaning/         # Cleaning outputs and quality profiles
│   ├── Exploratory_Analysis/  # EDA scripts and generated analysis outputs
│   └── TripEase_EDA.ipynb     # Executable EDA notebook
├── fusion/
│   ├── Original_Datasets/     # Bundled source files (preserved)
│   ├── Cleaned_Datasets/      # Reproducibly cleaned source tables
│   └── Fused_Datasets/        # Existing enriched and normalized outputs
├── Main_Project/
│   ├── app.py
│   ├── assignment/            # Reproducible data and evaluation scripts
│   ├── core/                  # Data loading, planning, analytics
│   ├── services/              # External API service clients
│   ├── rag/                   # Optional retrieval assistant
│   ├── data/                  # Runtime data copy used by the app
│   ├── config.py
│   ├── requirements.txt
│   └── .env.example
└── README.md
```

## Installation (Windows PowerShell)

1. Extract the ZIP file.
2. Open PowerShell in `TripEase\Main_Project`.
3. Create a virtual environment:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` and enter the API keys you have. Leave unused keys blank.
6. Start the application:

   ```powershell
   streamlit run app.py
   ```

The bundled normalized dataset `data/final_dataset.csv` is the default. The application should still load without optional API keys; live enrichment features will be unavailable or return no live results.

## API configuration

| Service | Environment variable | Purpose |
|---|---|---|
| OpenWeatherMap | `OPENWEATHER_API_KEY` | Weather forecast |
| OpenTripMap | `OPENTRIPMAP_API_KEY` | Destination geoname and attractions |
| Geoapify | `GEOAPIFY_API_KEY` | Geocoding, places, and routing |
| Ticketmaster | `TICKETMASTER_API_KEY` | Events |
| Gemini (optional RAG) | `GEMINI_API_KEY` | Optional generative assistant |

Frankfurter currency rates are accessed through its public API and do not require an API key. Never commit `.env` or real credentials.

## Data preparation and fusion

From `Main_Project`:

```powershell
python -m assignment.prepare_project_data
```

This script reads only bundled source files, cleans text/numeric fields, removes duplicate or unnamed records, validates ratings/fees/durations, validates coordinates against broad India bounds, and writes cleaned/fused outputs. It does not fabricate API data. Missing or invalid coordinates remain null.

The application runtime copy is updated at `Main_Project/data/final_dataset.csv`. The canonical organized outputs are under `fusion/`.

## Run EDA

From the project root:

```powershell
jupyter notebook EDA/TripEase_EDA.ipynb
```

Run all notebook cells. The notebook locates the project root automatically and uses bundled datasets.

## Regenerate visualizations

From the project root:

```powershell
python EDA/Exploratory_Analysis/generate_visualizations.py
```

The script regenerates all PNG graphs in `Dashboard/` from the original bundled attraction dataset and enriched coordinate file.

## Basic verification

From `Main_Project`:

```powershell
python run_checks.py
python -m compileall -q .
```

Then run `streamlit run app.py` to verify the UI in an environment where the dependencies are installed.

## Important limitations

- Live API behavior cannot be confirmed without valid keys, network access, and provider availability.
- Ticketmaster events, weather forecasts, currency rates, and geocoding are time-dependent.
- Some source fields are missing. The cleaning workflow reports missing values rather than inventing replacements.
- The Geoapify-enriched table contains some missing or out-of-range coordinates. The app and final outputs preserve these as unknown.
- Travel costs and transport estimates are planning estimates, not guaranteed quotations.
- No genuine application screenshots were included in the supplied ZIP, so none are fabricated in the report.
