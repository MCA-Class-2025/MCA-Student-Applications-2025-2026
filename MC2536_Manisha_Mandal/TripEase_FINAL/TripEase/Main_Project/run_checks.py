"""Local smoke checks for the bundled TripEase dataset and core data logic."""
from config import settings
from core.data import load_dataset, REQUIRED_COLUMNS

df = load_dataset(settings.dataset_path)
missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
assert not missing, f"Missing required columns: {missing}"
assert len(df) > 0, "Dataset is empty"
assert df["item_type"].str.lower().equals(df["item_type"]), "item_type labels must be normalized"
assert not ((df["lat"].fillna(0) == 0) & (df["lon"].fillna(0) == 0)).all(), "No usable coordinates found"
print(f"OK: {len(df)} records loaded; required schema and normalized item types verified.")
print(f"Records with missing coordinates: {int((df['lat'].isna() | df['lon'].isna()).sum())}")
