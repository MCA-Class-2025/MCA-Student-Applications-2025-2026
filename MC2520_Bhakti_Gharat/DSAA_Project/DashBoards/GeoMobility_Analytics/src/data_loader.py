from pathlib import Path
import pandas as pd

COLUMNS = ['centroid_lat', 'centroid_lon', 'car_hours', 'peak_hour']
DATA_PATH = Path(__file__).resolve().parents[1] / 'data' / 'montreal_carshare.csv'

def load_data(path=DATA_PATH):
    raw = pd.read_csv(path)
    missing = set(COLUMNS) - set(raw.columns)
    if missing:
        raise ValueError(f'Missing required columns: {sorted(missing)}')
    if raw.empty:
        raise ValueError('CSV contains no data rows.')
    return raw
