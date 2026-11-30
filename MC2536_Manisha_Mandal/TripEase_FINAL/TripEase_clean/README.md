# TripEase

TripEase is a Streamlit + Python college capstone that combines a user-supplied travel dataset with five live API adapters, performs Pandas/NumPy data fusion and analytics, generates a destination-specific itinerary, and exposes a grounded Gemini + LangGraph + ChromaDB travel assistant.

## 1. Architecture

```text
Streamlit UI
   ↓
Trip inputs
   ↓
API adapters (OpenWeatherMap / OpenTripMap / Geoapify / Frankfurter / Ticketmaster)
   ↓
Pandas cleaning + multi-key record matching + fusion
   ↓
Recommendation scoring + itinerary + budget + analytics
   ↓
ChromaDB retrieval over the fused records
   ↓
LangGraph conversation flow + Gemini 2.5 Flash
   ↓
Action application → dashboard state update
```

There is no SQL/database layer and no FastAPI/React layer. The working data layer is in-memory Pandas DataFrames. ChromaDB is used only as an in-memory retrieval index for the current fused dataset.

## 2. API signup / keys

### Google AI Studio / Gemini
1. Open the official Gemini API key page: https://ai.google.dev/gemini-api/docs/api-key
2. Create an API key in Google AI Studio.
3. Put it in `.env` as `GEMINI_API_KEY=...`.
4. The app uses `gemini-2.5-flash` by default and `models/gemini-embedding-001` for RAG embeddings.

### OpenWeatherMap
1. Sign up: https://home.openweathermap.org/users/sign_up
2. Verify your email.
3. Find the key under the API keys area.
4. Put it in `.env` as `OPENWEATHER_API_KEY=...`.

### OpenTripMap
OpenTripMap's current developer resources are exposed through its developer portal/domain ecosystem. Start at:
- https://dev.opentripmap.org/
- https://opentripmap.com/en/

Create/access the developer account and obtain an API key. Put it in `.env` as `OPENTRIPMAP_API_KEY=...`.

**Important:** OpenTripMap's public web presence has changed over time. If its developer portal is unavailable, the adapter remains isolated and the rest of the app can still run from the supplied dataset and other configured APIs.

### Geoapify
1. Register through Geoapify MyProjects: https://myprojects.geoapify.com/
2. Create a project.
3. Open **API Keys** and copy the generated key.
4. Put it in `.env` as `GEOAPIFY_API_KEY=...`.
5. The same adapter uses Geoapify Geocoding, Places and Routing endpoints.

### Ticketmaster Discovery API
1. Register at the Ticketmaster Developer Portal: https://developer.ticketmaster.com/
2. After registration, the default application provides a Consumer Key.
3. Ticketmaster documents that the Consumer Key is used as the Discovery API key.
4. Put it in `.env` as `TICKETMASTER_API_KEY=...`.

### Frankfurter
Frankfurter is the exception: its public API requires **no API key and no account**. The app calls `https://api.frankfurter.dev/v2`. Documentation: https://frankfurter.dev/

## 3. Environment setup

Copy `.env.example` to `.env` and fill in the keys:

```bash
cp .env.example .env
```

Expected variable names:

```text
GEMINI_API_KEY
GEMINI_MODEL
GEMINI_EMBEDDING_MODEL
OPENWEATHER_API_KEY
OPENTRIPMAP_API_KEY
GEOAPIFY_API_KEY
TICKETMASTER_API_KEY
TRIPEASE_DATASET_PATH
REQUEST_TIMEOUT
```

Never commit `.env`.

## 4. Dataset: placeholder schema and replacement

The bundled file is:

`data/placeholder_travel_dataset.csv`

It is synthetic and intentionally small. Its schema is:

| Column | Purpose |
|---|---|
| `destination_id` | Stable destination/location key |
| `destination` | Destination name |
| `country` | Country |
| `currency` | ISO currency used by source data |
| `lat`, `lon` | Coordinates |
| `item_type` | `attraction`, `hotel`, `restaurant`, etc. |
| `item_id` | Stable item/entity key |
| `name` | Human-readable item name |
| `category` | High-level category |
| `subcategory` | More specific category |
| `rating` | Numeric 0–5 rating |
| `price_per_person` | Numeric price estimate |
| `price_unit` | `per_person`, `per_night`, `free`, etc. |
| `avg_duration_hours` | Typical visit duration |
| `tags` | Comma-separated preference keywords |
| `address` | Human-readable location |
| `source` | Original data source |

### Replace it with your real data
1. Create an Excel or CSV file using the same columns.
2. Put the file anywhere you like.
3. Change only this line in `.env`:

```text
TRIPEASE_DATASET_PATH=data/my_real_dataset.xlsx
```

No Python code needs to change. CSV and Excel are supported.

The fusion layer performs cleaning, numeric coercion, duplicate removal and multi-key matching. Matching priority is:

1. `item_id`
2. `destination + normalized name + item_type`
3. normalized `name + item_type`

When an entity is present in both the supplied dataset and an API response, the user dataset is given field priority while API/source provenance is preserved.

## 5. Fresh-machine installation

Install Python 3.11+ first. Then from the project directory:

### Windows PowerShell
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

## 6. Successful first run

You should see the **TripEase** home dashboard with:
- dataset row count,
- API credential status,
- the five API adapters,
- a navigation sidebar.

Without API keys, the app can still launch and inspect the synthetic dataset. For a full live-data run, configure the required API keys.

Then:
1. Open **Enter Trip Details**.
2. Enter a destination, dates, travelers, budget, interests and priorities.
3. Click **Generate Trip Plan**.
4. TripEase geocodes the destination, calls configured APIs, converts responses into a common schema, cleans and fuses records, and generates a dynamic plan.
5. Open **Data Science & Analytics** to inspect real summary statistics, distributions, correlations and weather trends.
6. Open **Budget** to export the fused dataset as CSV or Excel.
7. Open **AI Travel Assistant** and ask for a grounded itinerary change.

## 7. Export for later ML work

The project intentionally does **not** train an ML model. The fused dataset is the ML hand-off artifact.

Use:
- **Budget → Export fused dataset (CSV)**
- **Budget → Export fused dataset (Excel)**
- **Data Science & Analytics → Download cleaned fused CSV**

The exported file contains the cleaned, deduplicated fused records and source provenance. You can use that file later in a separate ML notebook/project.

## 8. Notes on the five API roles

- OpenWeatherMap → forecast rows and daily weather analytics.
- OpenTripMap → attraction/POI discovery and interest-based filtering.
- Geoapify Places → hotels/restaurants/nearby places; its geocoding and routing endpoints support destination resolution and route display.
- Frankfurter → live exchange-rate conversion service; no API key is required.
- Ticketmaster Discovery → events within the trip date window and destination area.

## 9. Project structure

```text
TripEase/
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── data/
│   └── placeholder_travel_dataset.csv
├── services/
│   ├── http.py
│   ├── openweather.py
│   ├── opentripmap.py
│   ├── geoapify.py
│   ├── frankfurter.py
│   └── ticketmaster.py
├── core/
│   ├── data.py
│   ├── planner.py
│   ├── analytics.py
│   └── actions.py
└── rag/
    ├── provider.py
    ├── vector_store.py
    └── agent.py
```

## 10. Important implementation boundary

TripEase is intentionally a capstone rather than a production SaaS. It does not include authentication, a persistent database, background jobs, payment processing, ML training, or deployment configuration. The code is modular enough for Streamlit Community Cloud later, but deployment is intentionally outside this phase.
