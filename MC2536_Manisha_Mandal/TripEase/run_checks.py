"""Small local smoke check: imports modules and validates the placeholder dataset schema."""
from config import settings
from core.data import load_dataset, REQUIRED_COLUMNS

df=load_dataset(settings.dataset_path)
missing=[c for c in REQUIRED_COLUMNS if c not in df.columns]
assert not missing, missing
assert len(df)>0
print(f'OK: {len(df)} placeholder rows; schema valid.')
