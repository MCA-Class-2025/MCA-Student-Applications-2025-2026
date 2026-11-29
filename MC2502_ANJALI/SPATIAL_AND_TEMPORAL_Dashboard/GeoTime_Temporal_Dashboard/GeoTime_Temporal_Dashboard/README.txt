GeoTime TEMPORAL dashboard (Python + Plotly)
RUN: double-click RUN_DASHBOARD.bat (or: pip install -r requirements.txt ; python build_dashboard.py)
OUTPUT: geotime_temporal_dashboard.html (self-contained, opens offline in any browser)

DATA (first available is used):
 1. Dataset/USGS_Earthquake_Cleaned.csv (created by GENERATE_HISTORICAL_DATA.bat, USGS 2021-2025, needs internet)
 2. Live USGS feed, last 30 days (needs internet)
 3. Synthetic DEMO data with an orange warning banner

CHARTS (9, all different): Line+range slider, Stacked area, Heatmap, Box, WebGL scatter, Polar bar, Waterfall, Histogram, Candlestick
Exploratory only - not a prediction or hazard tool. Timestamps are UTC.
