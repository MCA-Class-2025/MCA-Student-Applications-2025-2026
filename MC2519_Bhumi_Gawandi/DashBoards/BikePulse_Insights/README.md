# BikePulse Insights
Time-series dashboard using the UCI Bike Sharing dataset (2011–2012).
Source: https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset

Run on Python 3.11 using `python -m pip install -r requirements.txt` and `python -m streamlit run app.py`.
The first launch downloads the official ZIP automatically. If unavailable, manually extract hour.csv into data/ from https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip .
Ten charts, six KPIs, date/season/weather filters, rolling average, descriptive statistics and CSV export. Filtered totals refer to observed records, not necessarily complete days. No synthetic data is used.
