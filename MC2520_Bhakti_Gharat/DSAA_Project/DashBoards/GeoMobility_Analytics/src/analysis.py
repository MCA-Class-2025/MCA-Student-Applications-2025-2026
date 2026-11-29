import numpy as np
import pandas as pd

def filter_data(df, categories=None, ranges=None):
    mask = pd.Series(True,index=df.index)
    for col, choices in (categories or {}).items():
        if choices:
            mask &= df[col].isin(choices)
    for col, bounds in (ranges or {}).items():
        mask &= df[col].between(*bounds)
    return df.loc[mask].copy()

def kpis(df):
    v = df.car_hours.dropna()
    p = df.peak_hour.dropna()
    bands = df.availability_band.dropna()
    return {'Zone records':len(df),'Unique mapped locations':len(df.loc[df.valid_location,['centroid_lat','centroid_lon']].drop_duplicates()),'Total recorded car-hours':v.sum(min_count=1),'Mean car-hours':v.mean(),'Median car-hours':v.median(),'Maximum car-hours':v.max(),'High availability share (%)':bands.eq('High availability').mean()*100,'Most common peak hour':p.mode().iloc[0] if len(p) else np.nan,'Occupied grid cells':df.grid_cell.nunique(),'Mean distance to reference (km)':df.distance_km.mean(),'Mapped records (%)':df.valid_location.mean()*100,'Peak-hour categories':p.nunique()}

def grid_summary(df):
    return df.dropna(subset=['grid_cell']).groupby(['grid_cell','grid_y','grid_x'],as_index=False).agg(zones=('source_row','size'),mean_car_hours=('car_hours','mean'),total_car_hours=('car_hours',lambda s:s.sum(min_count=1)))

def outliers(df):
    rows=[]
    for c in ['car_hours','distance_km']:
        s=df[c].dropna(); q1,q3=s.quantile([.25,.75]); iqr=q3-q1
        lo,hi=q1-1.5*iqr,q3+1.5*iqr
        rows.append({'variable':c,'Q1':q1,'Q3':q3,'IQR':iqr,'lower':lo,'upper':hi,'flagged':int(((s<lo)|(s>hi)).sum())})
    return pd.DataFrame(rows)

def correlation(df):
    # Hour is circular: do not use raw clock hour in Pearson correlation.
    d=df[['car_hours','distance_km','centroid_lat','centroid_lon']]
    cols=[c for c in d if d[c].count()>=3 and d[c].nunique()>1]
    return d[cols].corr(min_periods=3)

def moran_knn(df,k=5):
    """Descriptive Moran's I with binary directed k-nearest-neighbour weights.
    No p-value; selected data only. Chunking bounds intermediate memory."""
    d=df.dropna(subset=['centroid_lat','centroid_lon','car_hours'])
    n=len(d)
    if n<3 or d.car_hours.nunique()<2:
        return np.nan,0,n
    k=min(k,n-1)
    lat=np.radians(d.centroid_lat.to_numpy()); lon=np.radians(d.centroid_lon.to_numpy())
    xyz=np.column_stack([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)])
    z=d.car_hours.to_numpy()-d.car_hours.mean(); numerator=0.
    for start in range(0,n,256):
        stop=min(start+256,n)
        dist=2-2*xyz[start:stop]@xyz.T
        dist[np.arange(stop-start),np.arange(start,stop)]=np.inf
        neighbors=np.argpartition(dist,k-1,axis=1)[:,:k]
        numerator+=(z[start:stop,None]*z[neighbors]).sum()
    return float(numerator/(k*np.dot(z,z))),k,n
