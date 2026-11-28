"""Read the actual Metro dataset; keep literal None distinct from missing cells."""
from pathlib import Path
import pandas as pd

REQUIRED = ['holiday','temp','rain_1h','snow_1h','clouds_all','weather_main',
            'weather_description','date_time','traffic_volume']
NUMERIC = ['temp','rain_1h','snow_1h','clouds_all','traffic_volume']
CATEGORICAL = ['holiday','weather_main','weather_description']
DEFAULT_PATH = Path(__file__).resolve().parents[1] / 'data' / 'Metro_Interstate_Traffic_Volume.csv'


def load_data(path=DEFAULT_PATH):
    raw = pd.read_csv(path, keep_default_na=False, na_values=['','NaN','nan','NULL'])
    missing = sorted(set(REQUIRED) - set(raw.columns))
    if missing:
        raise ValueError(f'Incorrect dataset schema. Missing columns: {missing}')
    if raw.empty:
        raise ValueError('The CSV contains no records.')
    return raw
