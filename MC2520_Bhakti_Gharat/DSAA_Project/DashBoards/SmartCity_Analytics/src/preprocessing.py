"""Preserve source rows; mark invalid fields and derive time features."""
import numpy as np
import pandas as pd
from .data_loader import NUMERIC, CATEGORICAL

DAYS = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']


def prepare(raw):
    df = raw.copy()
    report = {'source_rows':len(raw), 'source_columns':raw.shape[1],
              'exact_duplicate_rows':int(raw.duplicated().sum()),
              'literal_no_holiday':int(raw.holiday.eq('None').sum()),
              'true_missing_cells':int(raw.isna().sum().sum())}
    df['exact_duplicate'] = raw.duplicated()
    invalid = {}
    for col in NUMERIC:
        x = pd.to_numeric(df[col], errors='coerce')
        bad = (x.isna() & df[col].notna()) | (x.notna() & ~np.isfinite(x))
        bad |= x.le(0) if col == 'temp' else x.lt(0)
        if col == 'clouds_all':
            bad |= x.gt(100)
        if col == 'traffic_volume':
            bad |= x.mod(1).ne(0) & x.notna()
        invalid[col] = int(bad.sum())
        df[col] = x.mask(bad)
    report['invalid_numeric'] = invalid
    df['timestamp'] = pd.to_datetime(df.date_time, format='%Y-%m-%d %H:%M:%S', errors='coerce')
    report['invalid_timestamps'] = int((df.timestamp.isna() & df.date_time.notna()).sum())
    report['missing_or_invalid_timestamps'] = int(df.timestamp.isna().sum())
    report['repeated_timestamp_excess'] = int(df.timestamp.dropna().duplicated().sum())
    conflicts = df.groupby('timestamp').traffic_volume.nunique().gt(1)
    report['conflicting_volume_timestamps'] = int(conflicts.sum())
    df['conflicting_timestamp_volume'] = df.timestamp.isin(conflicts[conflicts].index)
    variants = {}
    for col in CATEGORICAL:
        original = df[col].astype('string')
        cleaned = original.str.strip().replace('', pd.NA)
        if col == 'weather_description':
            cleaned = cleaned.str.lower()
        elif col == 'weather_main':
            cleaned = cleaned.str.title()
        else:
            cleaned = cleaned.mask(cleaned.str.lower().eq('none').fillna(False),'No named holiday')
        variants[col] = int((original.notna() & cleaned.notna() & original.ne(cleaned).fillna(False)).sum())
        df[col] = cleaned.fillna('Unknown')
    report['standardized_category_rows'] = variants
    ts = df.timestamp.dt
    df['year'] = ts.year.astype('Int64')
    df['month'] = ts.month.astype('Int64')
    df['date'] = ts.normalize()
    df['hour'] = ts.hour.astype('Int64')
    df['day_of_week'] = ts.day_name().fillna('Unknown')
    df['day_type'] = np.select([ts.dayofweek.ge(5),ts.dayofweek.lt(5)], ['Weekend','Weekday'], default='Unknown')
    morning = df.hour.between(7,9).fillna(False).to_numpy(dtype=bool)
    evening = df.hour.between(16,18).fillna(False).to_numpy(dtype=bool)
    df['peak_period'] = np.select([morning,evening,df.hour.notna()], ['Morning peak window','Evening peak window','Other hours'],default='Unknown')
    df['holiday_status'] = np.select([df.holiday.eq('No named holiday').to_numpy(dtype=bool),df.holiday.eq('Unknown').to_numpy(dtype=bool)], ['No named holiday','Unknown'],default='Named holiday record')
    df['temp_c'] = df.temp - 273.15
    # Only use non-conflicting distinct timestamp volumes for the baseline threshold.
    from .analysis import hourly_volume
    h = hourly_volume(df)
    threshold = h.traffic_volume.quantile(.75)
    df['volume_band'] = 'Unknown'
    if pd.notna(threshold):
        df.loc[df.traffic_volume.notna() & df.traffic_volume.lt(threshold),'volume_band'] = 'Below high-volume threshold'
        df.loc[df.traffic_volume.ge(threshold),'volume_band'] = 'High volume'
    report['high_volume_threshold'] = float(threshold)
    return df, report
