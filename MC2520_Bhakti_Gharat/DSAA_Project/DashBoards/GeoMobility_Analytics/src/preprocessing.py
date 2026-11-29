import numpy as np
import pandas as pd
from .data_loader import COLUMNS

PERIODS = ['Night (00–05)', 'Morning (06–11)', 'Afternoon (12–17)', 'Evening (18–23)']
GRID = 0.02  # degrees; analytical grid, not administrative zones

def haversine(lat, lon, lat0, lon0):
    a, b = np.radians(lat), np.radians(lat0)
    dlat = b - a
    dlon = np.radians(lon0 - lon)
    h = np.sin(dlat / 2)**2 + np.cos(a)*np.cos(b)*np.sin(dlon / 2)**2
    return 6371.0088 * 2 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))

def prepare(raw):
    df = raw.copy()
    df['source_row'] = np.arange(1, len(df)+1)
    df['exact_duplicate'] = raw.duplicated()
    quality = []
    ranges = {'centroid_lat':(-90,90),'centroid_lon':(-180,180),'car_hours':(0,np.inf),'peak_hour':(0,23)}
    for c in COLUMNS:
        s = pd.to_numeric(raw[c], errors='coerce')
        lo, hi = ranges[c]
        bad = s.notna() & (~s.between(lo,hi) | ~np.isfinite(s))
        if c == 'peak_hour':
            bad |= s.notna() & (s % 1 != 0)
        quality.append({'column':c,'raw missing':int(raw[c].isna().sum()),'conversion failures':int((raw[c].notna() & s.isna()).sum()),'invalid range':int(bad.sum())})
        df[c] = s.mask(bad).astype(float)
    valid = df['centroid_lat'].notna() & df['centroid_lon'].notna()
    # (0,0) is geographically valid globally, but incompatible with Montreal.
    zero_pair = valid & df['centroid_lat'].eq(0) & df['centroid_lon'].eq(0)
    df.loc[zero_pair,['centroid_lat','centroid_lon']] = np.nan
    valid &= ~zero_pair
    df['valid_location'] = valid
    df['repeated_coordinates'] = valid & df.duplicated(['centroid_lat','centroid_lon'],keep=False)
    # Exclude only exact duplicate rows from analytical calculations; keep them in raw.
    clean = df.loc[~df['exact_duplicate']].copy()
    spatial = clean.loc[clean.valid_location]
    lat0, lon0 = spatial.centroid_lat.median(), spatial.centroid_lon.median()
    clean['distance_km'] = haversine(clean.centroid_lat,clean.centroid_lon,lat0,lon0)
    clean['grid_y'] = np.floor(clean.centroid_lat / GRID) * GRID
    clean['grid_x'] = np.floor(clean.centroid_lon / GRID) * GRID
    clean['grid_cell'] = pd.Series(pd.NA,index=clean.index,dtype='string')
    m = clean.valid_location
    clean.loc[m,'grid_cell'] = clean.loc[m].apply(lambda r:f"{r.grid_y:.2f}, {r.grid_x:.2f}",axis=1)
    clean['peak_period'] = pd.cut(clean.peak_hour,[-1,5,11,17,23],labels=PERIODS).astype('string')
    threshold = clean.car_hours.quantile(.75)
    clean['availability_band'] = pd.Series(pd.NA,index=clean.index,dtype='string')
    m = clean.car_hours.notna()
    clean.loc[m,'availability_band'] = np.where(clean.loc[m,'car_hours']>=threshold,'High availability','Below threshold')
    clean['quadrant'] = pd.Series(pd.NA,index=clean.index,dtype='string')
    m = clean.valid_location
    clean.loc[m,'quadrant'] = np.char.add(np.where(clean.loc[m,'centroid_lat']>=lat0,'North','South'),np.where(clean.loc[m,'centroid_lon']>=lon0,'-East','-West'))
    meta = {'threshold':threshold,'center_lat':lat0,'center_lon':lon0,'zero_pairs':int(zero_pair.sum()),'exact_duplicates':int(df.exact_duplicate.sum()),'repeated_coordinate_rows':int(df.repeated_coordinates.sum())}
    return clean, pd.DataFrame(quality), meta
