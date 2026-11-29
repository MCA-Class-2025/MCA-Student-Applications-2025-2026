@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
python geotime_pipeline.py
python build_dashboard.py
start "" "%~dp0geotime_temporal_dashboard.html"
pause
