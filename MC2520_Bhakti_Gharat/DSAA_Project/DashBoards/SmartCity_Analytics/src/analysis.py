"""Statistical calculations. No sampling for summaries or KPIs."""
import pandas as pd
import numpy as np

MEASURES = ['traffic_volume','temp_c','rain_1h','snow_1h','clouds_all']
LABELS = {'traffic_volume':'Traffic volume','temp_c':'Temperature (°C)', 'rain_1h':'Hourly rainfall (mm)', 'snow_1h':'Hourly snowfall (mm)', 'clouds_all':'Cloud cover (%)', 'timestamp':'Timestamp','date':'Date','hour':'Hour of day','day_of_week':'Day of week','day_type':'Day type','peak_period':'Time window','weather_main':'Weather condition','weather_description':'Weather description','holiday_status':'Holiday status','volume_band':'Volume band','month':'Month','year':'Year','count':'Records','average':'Average traffic volume','total':'Vehicle observations','n':'Observations'}


def hourly_volume(df):
    """One volume per exact timestamp; exclude timestamps with conflicting values."""
    valid = df.dropna(subset=['timestamp','traffic_volume'])
    if 'conflicting_timestamp_volume' in valid:
        valid = valid.loc[~valid.conflicting_timestamp_volume]
    g = valid.groupby('timestamp',sort=True).traffic_volume.agg(['first','nunique'])
    h = g.loc[g['nunique'].eq(1),['first']].rename(columns={'first':'traffic_volume'}).reset_index()
    ts = h.timestamp.dt
    h['hour'] = ts.hour
    h['date'] = ts.normalize()
    h['day_of_week'] = ts.day_name()
    h['day_type'] = np.where(ts.dayofweek.ge(5),'Weekend','Weekday')
    h['month'] = ts.month
    h['year'] = ts.year
    h['peak_period'] = np.select([h.hour.between(7,9),h.hour.between(16,18)],['Morning peak window','Evening peak window'],default='Other hours')
    return h


def filter_data(df, categories=None, date_range=None, hour_range=None):
    mask = pd.Series(True,index=df.index)
    for col, values in (categories or {}).items():
        if values:
            mask &= df[col].isin(values)
    if date_range is not None:
        start,end = map(pd.Timestamp,date_range)
        mask &= df.timestamp.ge(start.normalize()) & df.timestamp.lt(end.normalize()+pd.Timedelta(days=1))
    if hour_range is not None:
        mask &= df.hour.between(*hour_range).fillna(False)
    return df.loc[mask].copy()


def metrics(df, threshold):
    h = hourly_volume(df)
    v = h.traffic_volume
    return {'Source records':len(df),'Distinct valid timestamps':df.timestamp.nunique(),
            'Hourly vehicle observations':v.sum(min_count=1),'Average hourly volume':v.mean(),
            'Median hourly volume':v.median(),'Maximum hourly volume':v.max(),
            'High-volume hours (%)':v.ge(threshold).mean()*100 if len(v) and pd.notna(threshold) else np.nan,
            'Weather categories':df.weather_main.replace('Unknown',pd.NA).nunique(),
            'Average temperature (°C)':df.temp_c.mean(),'Average rainfall (mm)':df.rain_1h.mean(),
            'Average cloud cover (%)':df.clouds_all.mean(), 'Observed dates':h.date.nunique()}


def correlation(df):
    # Record-level associations; repeated timestamps can weight results.
    cols=[c for c in MEASURES if df[c].count()>=3 and df[c].nunique()>1]
    return df[cols].corr(min_periods=3)


def outliers(df):
    rows=[]
    for c in MEASURES:
        x=df[c].dropna(); q1,q3=x.quantile([.25,.75]); iqr=q3-q1
        lo,hi=q1-1.5*iqr,q3+1.5*iqr
        n=int(((x<lo)|(x>hi)).sum()) if len(x) else 0
        rows.append({'Variable':LABELS[c],'Valid n':len(x),'Q1':q1,'Q3':q3,'IQR':iqr,'Lower fence':lo,'Upper fence':hi,'Flagged':n,'Note':'Zero IQR; interpret cautiously' if iqr==0 else ''})
    return pd.DataFrame(rows)


def quality(raw):
    return pd.DataFrame({'Type':raw.dtypes.astype(str),'Missing':raw.isna().sum(),'Distinct nonmissing':raw.nunique()})


def sample(df, limit=2500):
    return df.sample(n=min(len(df),limit),random_state=42) if len(df)>limit else df


def export_csv(df):
    return df.to_csv(index=False).encode('utf-8')
