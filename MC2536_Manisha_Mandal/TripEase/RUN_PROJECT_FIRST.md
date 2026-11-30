# TripEase – run this first (Windows / VS Code)

## 1. Open the project
Extract `TripEase_assignment_ready.zip`, then open the `TripEase_clean` folder in VS Code.

## 2. Create and activate a virtual environment (recommended)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 3. Configure keys privately
```powershell
Copy-Item .env.example .env
```
Open `.env` and replace `your_openweathermap_api_key` with your own OpenWeatherMap key. Add `GEMINI_API_KEY` only if you want Gemini-generated RAG answers. Never share `.env` or commit it to Git.

## 4. Collect weather data (required for the API part)
Test with five cities first:
```powershell
python -m assignment.collect_weather --limit 5
```
If `data/api_data.csv` is created correctly, collect the remaining cities:
```powershell
python -m assignment.collect_weather
```
The script resumes from cities already collected. It uses OpenWeatherMap Current Weather API; it is a current snapshot, not a forecast. Review `reports/weather_collection_log.csv` for failed or missing cities. The actual API row count depends on your key, API limits and successful responses; do not assume all 214 cities succeeded.

## 5. Generate fusion, quality reports, charts and RAG evaluation
```powershell
python run_assignment.py --no-llm
```
For Gemini-assisted answers (requires a working `GEMINI_API_KEY`):
```powershell
python run_assignment.py
```
The run creates/refreshes files in `reports/` and `visualizations/`. Review the evaluation CSV manually; retrieval-only or generated answers are not automatically proof of correctness. Mark each question's correctness only after checking its evidence.

## 6. Run the existing TripEase web app
```powershell
streamlit run app.py
```

## Important submission checks
- `data/Top Indian Places to Visit.csv` is the original dataset.
- `data/fused_dataset_geoapify.csv` is an existing Geoapify-enriched file, not OpenWeatherMap data.
- `data/api_data.csv` and `data/fused_weather_dataset.csv` are generated only after you run the weather collector and fusion step.
- Keep screenshots of the API test, collection summary, generated charts and running app for your assignment evidence.
- `reports/assignment_summary.md` is a report draft based on the available data. Refresh it after collecting weather and rerunning the pipeline. Fill in any manual-review/correctness fields before submission.
