#!/usr/bin/env bash
cd "$(dirname "$0")"
python3 -m pip install -r requirements.txt && python3 build_dashboard.py
(xdg-open fishfusion_dashboard.html || open fishfusion_dashboard.html) 2>/dev/null
