# IngredientCheck AI — EDA Dashboard

This folder contains a Streamlit dashboard assembled from the six EDA charts supplied for the project.

## Files
- `eda_dashboard.py` — dashboard page
- `assets/` — six chart images used by the dashboard

## Run locally
From the project root:

```bash
python -m pip install streamlit
streamlit run Dashboard/eda_dashboard.py
```

## Dataset scope
The supplied charts compare `Phase1_Fused` and `Packaged_Foods_India`. They describe the combined two-group dataset, not only the five-API Phase 1 dataset.

The dashboard uses the provided PNG charts. To make the dashboard dynamically recalculate when the CSV changes, connect it to the source CSV and regenerate the charts.
