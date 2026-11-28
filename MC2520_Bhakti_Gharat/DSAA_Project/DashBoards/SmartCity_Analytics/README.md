# SmartCity Insights — Traffic Volume & Mobility Analytics Dashboard

A Python-only local Streamlit mini project for exploratory data analysis, descriptive statistics and business intelligence. All analytics use the included original CSV. No external APIs, maps, paid services, model training, HTML, CSS or JavaScript code are required. Plotly and Streamlit handle rendering internally; TOML is only native Streamlit configuration.

## Dataset mismatch and scope

The requested `smart_city_traffic_mobility.csv` (47 fields, ~204k rows) was not attached. The actual file is `Metro_Interstate_Traffic_Volume.csv` (18,929 records, 9 fields). This version intentionally uses that exact file. It does not support the alternate schema. No zone, road/intersection ID, coordinates, speed, measured congestion, accident, emissions, signal timing, road condition or IoT fields exist. Therefore those KPIs and chart sections are omitted, rather than invented. Traffic demand is not the same as congestion. Original file provenance, sensor coverage and timezone are not provided with the upload; units follow the conventional Metro Interstate Traffic Volume field definitions (Kelvin, hourly precipitation in mm, cloud percent, vehicle volume). Do not claim a specific location, direction or causal relationship without metadata.

## Setup on Windows (PowerShell)

1. Install Python 3.11 or 3.12 (64-bit recommended). Tick Add Python to PATH during installation if using `python` rather than the `py` launcher.
2. Extract the ZIP. Open the extracted `SmartCity_Analytics` folder in VS Code, then Terminal > New Terminal. The terminal must be in the folder containing `app.py`.
3. Run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m streamlit run app.py
```

If Python 3.11 is installed instead, replace `-3.12` with `-3.11`. If activation is blocked, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and retry, or skip activation and use `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.\.venv\Scripts\python.exe -m streamlit run app.py`. In Command Prompt use `.venv\Scripts\activate.bat`.

Open http://localhost:8501 if the browser does not open. Internet is needed once to install dependencies, not for the dashboard afterwards. Keep `.streamlit/config.toml` in the project root; run from that directory for the theme. Stop using Ctrl+C. The CSV is included in `data/`; do not rename it to the unrelated requested file.

## Folder responsibilities

- `app.py`: navigation, global filters, KPI cards, sections, chart display, EDA, download.
- `src/data_loader.py`: CSV loading and schema validation; distinguishes literal None from missing.
- `src/preprocessing.py`: safe conversion, quality audit, time features, high-volume threshold.
- `src/analysis.py`: filtered subsets, distinct-hour aggregation, KPIs, descriptive helpers, correlation, IQR, export.
- `src/visualizations.py`: 22 main chart implementations and captions.
- `src/insights.py`: calculated rankings, comparisons and associations.
- `tests/test_data_processing.py`: tests against real attached data, including chart serialization.
- `.streamlit/config.toml`: native light theme and local server settings.
- `requirements.txt`: runtime dependencies; no ML because the objective is analytics.
- `test_results.txt`: actual test log from development environment.

## Data audit and preprocessing

Original: 18,929 × 9, five numeric fields and four raw text fields including timestamp. Date span 2012-10-02 09:00 to 2015-10-11 05:00. There are 18,908 literal `None` holiday entries, 0 true missing cells with the chosen parser, one fully duplicate row beyond its first copy, 2,551 repeated timestamp occurrences beyond first, 16,378 distinct timestamps, zero conflicting volume timestamps, and ten invalid zero-Kelvin temperatures. Snowfall is constant zero. Standardize weather description case and map literal None to No named holiday; this does not prove the entire date was not a holiday. Unknown true missing categories remain Unknown. Convert invalid numeric fields to missing, never fill them with zero. Keep raw rows separately; flag duplicates, preserve rows. Invalid dates remain in raw/clean datasets but are excluded from time analyses. Derive year, month, date, hour, weekday and weekend. Illustrative peak windows are 07–09 and 16–18 inclusive; they are not observed rush-hour labels. The fixed baseline high-volume cut is the 75th percentile of full-data distinct non-conflicting timestamp volumes; for this file it equals 5,000. This threshold stays fixed under filters, allowing comparable percentages. No congestion classification is inferred.

Repeated timestamps all have the same traffic volume in the attached file. Hourly volume sums and averages collapse by timestamp, excluding any globally conflicting volumes. Weather comparisons, distributions of weather variables, and record-level correlations preserve all matching records (including duplicate rows) and can give repeated timestamps extra weight. Filtering a weather category first means a timestamp qualifies if at least one matching record exists; category totals must not be added as disjoint hours. No missing hours are imputed and daily/monthly trend charts use mean observed hourly volume rather than assuming complete coverage.

## Dashboard sections

Executive overview; Traffic performance; Time and demand; Weather and environment; Statistical analysis; Data quality & EDA; Key insights; Data explorer. The sidebar contains all applicable time, holiday, weather and derived volume-band filters. Empty multiselect means all; filters combine with AND across fields, OR within a field. Date/hour restrictions are optional; without them invalid timestamps remain available in the data explorer. Reset clears filter widgets. KPIs use the full filtered dataset, not chart samples. Explorer sorting and column selection affect preview and download only; export includes all matching selected rows, not just 1,000 displayed.

## KPI definitions

Source records = row count; distinct valid timestamps = nunique(timestamp); hourly vehicle observations = sum of distinct timestamp volumes (not unique vehicles); average/median/max hourly volume = statistics over the same distinct timestamp set; high-volume hours (%) = valid distinct volumes >= fixed threshold / valid distinct volumes × 100; weather categories = non-Unknown unique weather_main; average temperature = valid record-level Celsius mean; average rainfall/cloud cover = valid record-level mean; observed dates = unique dates in usable hourly series. All calculated dynamically.

## Chart catalogue

| # | Method | Interpretation |
|---|---|---|
| 1 | Bar | Average hourly volume by day name |
| 2 | Line | Daily mean observed hourly volume |
| 3 | Histogram | Distribution of distinct-hour traffic volume |
| 4 | Donut | Share of high-volume observed hours |
| 5 | Horizontal bar | Weekday/weekend comparison |
| 6 | ECDF | Percent of observed hours at or below volume |
| 7 | Area | Hourly mean profile |
| 8 | Box | Distribution by illustrative peak window |
| 9 | Violin | Distribution density by weekday/weekend |
| 10 | Time heatmap | Mean traffic by weekday-hour |
| 11 | Polar | 24-hour demand clock |
| 12 | Pareto | Ranked hourly totals and cumulative percentage |
| 13 | Waterfall | Monthly mean-volume change bridge |
| 14 | Bar | Mean volume by weather records |
| 15 | Treemap | Weather main/description record hierarchy |
| 16 | Scatter | Temperature–volume pairs |
| 17 | Contour | Density of all valid temperature–volume pairs |
| 18 | Bubble | Weather profiles; bubble size record count |
| 19 | 100% stacked bar | High-volume record shares within weather categories |
| 20 | Correlation heatmap | Pearson correlations among variable numeric fields |
| 21 | Scatter matrix | Pairwise multivariable relationships |
| 22 | Parallel coordinates | Joint multivariable patterns |

Conservative count: 15 distinct primary approaches even excluding bar variants, bubble as a scatter variant, duplicate heatmaps, ECDF as a line variant, and Pareto as a combination chart: bar, line, histogram, donut, area, box, violin, heatmap, polar, waterfall, treemap, scatter, contour, scatter matrix, parallel coordinates. Charts omit unsuitable subsets automatically. EDA additionally offers selectable categorical frequencies and numeric distributions. Scatter uses up to 2,500 records; violin up to 5,000 distinct hours; scatter matrix and parallel coordinates up to 900 complete records; deterministic seed 42. No sample is used in KPIs, correlations or business findings. For weather data, record-level means and associations may reflect repeated hours and changing observation coverage. No inferential p-values or causal claims are produced.

## Statistical methods and business insights

Descriptive statistics include count, mean, median, sample standard deviation, range and quartiles. IQR = Q3 − Q1; values outside Q1−1.5×IQR and Q3+1.5×IQR are flagged but not deleted. Zero IQR is explicitly marked. Pearson r measures linear association (−1 to +1); variables need at least 3 valid values and variation, and correlations use pairwise complete observations. Constant snowfall is excluded. Time series and category averages use appropriate denominators. Key insights rank hours, day names, months and weather categories using at least 3 observations; compare day types and peak windows; report high-volume share; calculate selected correlations. These are descriptive, not causation or tests of statistical significance. Repeated time observations are not independent; ML is deliberately omitted.

## Validation

Development tests passed on Python 3.13.5, pandas 2.2.3, NumPy 2.3.5 and Plotly 6.5.2. Seven unittest tests covered original schema, timestamps and duplicate counts, invalid values, independent KPI calculation, combined filters and CSV round-trip, all 22 charts generated and serialized, and empty/small subsets. Source compiles. Streamlit was not installed in this environment and installation was unavailable; browser rendering, widget interactions and Windows launch have not been verified here. No 204k-row performance claim is made: the supplied file is 18,929 rows. The architecture caches loading and metrics, renders only the active section and uses aggregation/sampling, but a separate real 204k file would need testing and schema adaptation.

### Manual Windows demo test

- Launch; check the default executive KPI: 18,929 rows, 16,378 timestamps, 53,831,594 hourly vehicle observations, mean 3,286.8, high-volume share 25.0%.
- Open each page; confirm charts have readable titles and captions, and no errors.
- Choose Rain, then Weekend and 07–09. Confirm record count and KPIs change; check insights and data explorer use the same selections.
- Restrict dates; verify chosen bounds are inclusive and the header reports the observed range.
- Choose incompatible filters (e.g. named holiday + No named holiday) and check the empty message. Reset.
- Data explorer: choose two columns, sort, download CSV; verify its row count and headers.
- Data quality: verify raw audit and selected audit, and zero-Kelvin exclusion.
- Turn off internet after package installation, reopen localhost, and confirm charts render.

## Teacher demonstration

Open overview and explain record vs timestamp counts, high-volume definition, and why a vehicle observation is not a unique vehicle. Apply filters, show traffic trends/heatmap, explain weather scatter and correlation, demonstrate IQR and quality audit, show generated insights and download the selected data. Finish by explaining the missing congestion/safety/infrastructure fields and the reason ML was not forced into the project.


## Updated Power BI-inspired dashboard

The Executive Overview uses a futuristic dark navy/teal glow theme with a compact top filter toolbar (Day type, Peak period, Weather, Traffic volume class), four KPI cards, and ten distinct charts in a five-column layout. Other project sections and the original dataset are preserved.

Run with `streamlit run app.py`.
