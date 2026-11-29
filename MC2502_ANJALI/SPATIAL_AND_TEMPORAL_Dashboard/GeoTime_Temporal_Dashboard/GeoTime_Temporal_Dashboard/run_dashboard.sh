#!/usr/bin/env bash
cd "$(dirname "$0")"
python3 -m pip install -r requirements.txt && python3 build_dashboard.py
(xdg-open geotime_temporal_dashboard.html || open geotime_temporal_dashboard.html) 2>/dev/null
