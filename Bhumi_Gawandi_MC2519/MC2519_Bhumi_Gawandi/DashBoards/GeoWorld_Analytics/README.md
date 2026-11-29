# GeoWorld Insights – Geospatial Analytics Dashboard

A Python/Streamlit dashboard based on the historical Gapminder dataset distributed with Plotly Express. 1,704 records, 142 countries, 5 continents, 1952–2007 (five-year intervals). ISO alpha codes identify country boundaries; latitude/longitude is not required for choropleth mapping.

## Run on Windows (VS Code terminal)

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Dashboard

Six KPI cards, year/continent/country/metric filters, top/bottom ranking, eight charts (choropleth, horizontal bar, donut, line, sunburst, box, bubble scatter and correlation heatmap), explanatory notes, descriptive statistics and filtered CSV download. The trend chart uses the full historical period; snapshot charts use the selected year. Population is summed across countries; life expectancy and GDP per capita means are unweighted. Historical dataset, not live data.

Dataset documentation: https://jennybc.github.io/gapminder/articles/gapminder.html
