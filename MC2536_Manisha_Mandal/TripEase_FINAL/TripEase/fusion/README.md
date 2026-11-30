# TripEase Data Fusion

- `Original_Datasets/`: original bundled CSV inputs preserved as received.
- `Cleaned_Datasets/`: reproducibly cleaned attraction and places tables.
- `Fused_Datasets/`: existing enriched/fused tables and normalized application dataset.

Run `python -m assignment.prepare_project_data` from `Main_Project` to regenerate the cleaned and normalized outputs. This process uses only bundled data; it does not claim fresh live API collection. Missing/out-of-range coordinates are retained as null.
