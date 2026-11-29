GeoTime SPATIAL dashboard (Python + Plotly)
RUN: double-click RUN_DASHBOARD.bat (or: pip install -r requirements.txt ; python build_dashboard.py)
OUTPUT: geotime_spatial_dashboard.html (self-contained, opens offline in any browser)

DATA (first available is used):
 1. Dataset/USGS_Earthquake_Cleaned.csv (created by GENERATE_HISTORICAL_DATA.bat, USGS 2021-2025, needs internet)
 2. Live USGS feed, last 30 days (needs internet)
 3. Synthetic DEMO data with an orange warning banner

CHARTS (9, all different): Geo map, Density contour, 3D scatter, Sunburst, Treemap, Bar, Violin, 2D histogram, Sankey
Exploratory only - not a prediction or hazard tool. Timestamps are UTC.
