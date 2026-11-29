# GeoMobility Insights
## Geospatial & Urban Mobility Analytics Dashboard

Python-only college data science project. It analyzes the geographic distribution of recorded car-sharing availability and peak-hour attributes for Montreal. It is not a traffic speed, trip demand, congestion or accident dashboard.

### Dataset
`data/montreal_carshare.csv` is an export of `plotly.express.data.carshare()` (Plotly 6.5.2). No artificial rows were added. Source documentation: https://plotly.com/python-api-reference/generated/plotly.express.data.html#plotly.express.data.carshare . Plotly describes each row as availability of car-sharing services near the centroid of a Montreal zone over a month-long period. No dates, actual zone boundary polygons, trip counts or street network are supplied. Dataset license/provenance beyond the Plotly distribution is not independently established; retain attribution and check terms before public redistribution. For academic use, cite Plotly's dataset documentation.

| Field | Meaning |
|---|---|
| centroid_lat | Latitude in decimal degrees |
| centroid_lon | Longitude in decimal degrees |
| car_hours | Recorded availability measure in car-hours |
| peak_hour | Recorded peak-hour category (0 to 23) |

Actual inspection: 249 rows, 4 numeric columns, 0 missing cells, 0 full duplicates, 249 distinct coordinate pairs, all 24 peak-hour categories, latitude 45.448903–45.610879, longitude -73.738946–-73.512460. Car-hours range 33.25–3274. There is no timestamp; do not call this time-series data.

### Windows setup
1. Extract ZIP. Open the `GeoMobility_Analytics` folder (containing app.py) in VS Code.
2. Open the terminal (PowerShell). Python 3.11 or 3.12 recommended.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
If using Python 3.11 use `py -3.11`. If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process Bypass` and retry, or use `.venv\Scripts\python.exe -m pip install -r requirements.txt` followed by `.venv\Scripts\python.exe -m streamlit run app.py`. Visit http://localhost:8501. The CSV is already in the correct folder. Stop with Ctrl+C. No external tiles, map APIs, AI or ML. Internet is needed for dependency installation only; browser/offline execution still requires local manual testing.

### Source files
- `app.py`: Streamlit UI, global filters, KPI display, section navigation, CSV download.
- `src/data_loader.py`: validate CSV schema and load data.
- `src/preprocessing.py`: keep raw data separate, validate numerical values, create spatial/time category features, fixed quantile threshold, Haversine distance.
- `src/analysis.py`: filters, aggregations, descriptive statistics support, IQR, Pearson, descriptive Moran's I.
- `src/visualizations.py`: 21 chart functions through a chart catalog, with explanatory captions.
- `src/insights.py`: dynamic descriptive business insights.
- `tests/test_data_processing.py`: eight automated tests.
- `.streamlit/config.toml`: native light theme and offline-friendly settings; no custom HTML/CSS/JS.

### Preprocessing and analysis decisions
- Source row number is a derived label, not an official zone ID. Keep raw file separate. Numeric conversion failures and impossible ranges become missing values. Valid coordinates are within global geographic ranges; (0,0) is excluded for Montreal. Exact duplicates are excluded only from analytical copy; repeated coordinates are flagged, not automatically removed. No imputation. Zero car-hours or midnight hour are valid.
- Peak periods are clock bins (00–05, 06–11, 12–17, 18–23). Not actual rush-hour labels. Peak hour is circular, so raw hour is omitted from Pearson.
- Reference point is the full dataset median latitude and median longitude, not official city centre. Haversine computes straight-line great-circle distance, not driving distance. Grid cells use 0.02 degrees, not equal-area or administrative boundaries. Quadrants use the same fixed reference coordinate. These definitions remain stable under filters.
- High availability is car-hours >= full-data Q3 (about 1414.92). This is relative availability, not congestion, demand, risk, or capacity deficit. Denominator is valid availability records.
- KPI totals sum zone-level recorded availability and may overlap; they are not unique vehicles or citywide unique vehicle-hours.
- Pearson uses valid pairs; correlation is not causation. IQR = Q3-Q1, flag outside Q1-1.5 IQR and Q3+1.5 IQR. Keep unusual observations. Moran's I uses directed binary nearest-neighbour weights (up to 5 neighbours) in filtered data; no significance test. Spatial observations may not be independent.
- Charts use all eligible selected records; no plotting sample. The data-quality source audit intentionally remains unfiltered while filtered summaries respond to controls. Empty selections show a safe message.

### Dashboard sections and visuals
| Section | Charts / functions |
|---|---|
| Executive Overview | 12 dynamic KPIs, coordinate map, highlights |
| Spatial Intelligence | Coordinate point map, spatial density heatmap, density contours, gridded thematic map, bubble plot, grid summary |
| Availability Performance | Bar, histogram, box, violin, ECDF, donut, treemap, waterfall |
| Peak-Hour Patterns | Polar clock, Pareto, 100% stacked bars, Sankey cross-tabulation |
| Statistical Relationships | Scatter, correlation matrix, scatter matrix, parallel coordinates, summary, IQR, Moran's I |
| Data Quality & EDA | Raw audit, preview, filtered summary, selectable frequency tables |
| Business Insights | Highest recorded availability, group means, peak-hour mode, threshold share, correlation, Moran's I |
| Data Explorer | Column selection, sorting, CSV export |

21 charts are provided; some are related chart families rather than independent methods. Even treating scatter variants, heatmap variants and bar variants as the same families, the chart catalog includes at least 15 approaches (scatter, heatmap, contour, bar, histogram, box, violin, ECDF, donut, treemap, polar, Pareto, scatter matrix, parallel coordinates, waterfall, Sankey). No basemap or real boundary polygons are supplied.

### Testing
```powershell
python -m unittest discover -s tests -v
```
Eight tests passed in the development environment with actual dataset, including serialization of 21 figures, invalid values, empty and single-row selections, filtering and export. Python syntax compiled. Streamlit was unavailable in that environment; UI and Windows execution are not verified. Manual checklist: launch, visit every section, apply multiple filters, verify KPIs and counts, reset, trigger empty result, export, open CSV, repeat with network disconnected. No 204k-row benchmark; this dataset has 249 records.

### Viva questions
1. What is geospatial data? Data associated with geographic locations.
2. Why is this geospatial? Each zone record has latitude and longitude.
3. What is latitude? Angular position north or south of the equator.
4. What is longitude? Angular position east or west of the prime meridian.
5. What is a centroid? A representative centre of a geographic area, not necessarily an exact car location.
6. What is car-hours? Here it is the supplied availability measure, not a count of unique cars or trips.
7. What is a spatial grid? Analytical cells that group nearby coordinates.
8. Why Haversine distance? To approximate great-circle distance between coordinates on Earth.
9. What is a hotspot? Here a location or cell with relatively high observed availability, not congestion.
10. What is a density heatmap? A chart showing concentrations of observations across coordinate bins.
11. What is Moran's I? A measure of how similar nearby numerical values are, here descriptive only.
12. Why avoid Pearson on raw peak hour? The clock wraps around at midnight; 23 and 0 are adjacent hours.
13. What is IQR? Q3 minus Q1; it helps flag possible outliers.
14. What are global filters? Controls selecting the same subset for all analytical views.
15. Why no machine learning? Accurate spatial analysis and visualization meet the project's goal without prediction.

### Presentation speech
Good morning, respected teachers. My project is GeoMobility Insights, a Python-based geospatial analytics dashboard. I used a Montreal car-sharing dataset with 249 geographic zone records. I first inspected the dataset, validated coordinates and numerical values, and created analytical grid cells, distance and peak-period features. The dashboard displays 12 KPIs, 21 interactive charts, spatial maps, statistical relationships and automatically generated insights. I used Pandas and NumPy for analysis, Plotly for visualization and Streamlit for the interface. The system helps understand where recorded availability is concentrated and compare geographic groups. It does not measure congestion or actual traffic demand. Thank you.


## 16:9 Dashboard redesign

The Streamlit interface has been redesigned as a compact dark BI dashboard with global filters, KPI cards, and 10 different interactive Plotly charts in a 4-column layout. The dashboard is intended for a widescreen 16:9 display; use browser zoom around 80–90% if needed to fit the full chart grid on a 1280×720 screen. All charts react to the Quadrant, Peak Period, Availability Class, and Car-hours range filters.
