import pandas as pd
import numpy as np

def summary_stats(df: pd.DataFrame):
    out={}
    for typ in ['hotel','attraction','restaurant','event']:
        x=df[df.item_type.eq(typ)]
        if x.empty: continue
        out[typ]={'count':int(len(x)),'mean_price':float(x.price_per_person.mean()),'median_price':float(x.price_per_person.median()),'mean_rating':float(x.rating.mean()),'std_price':float(x.price_per_person.std(ddof=0))}
    return out

def category_distribution(df):
    return df.groupby(['item_type','category'], dropna=False).size().reset_index(name='count').sort_values('count', ascending=False)

def correlation_analysis(df, preferences, budget):
    x=df.copy()
    interest_terms=[s.strip().lower() for s in preferences]
    x['interest_match']=x.apply(lambda r: int(any(t and t in (str(r.tags)+' '+str(r.category)+' '+str(r.subcategory)).lower() for t in interest_terms)), axis=1)
    x['within_budget_signal']=(x.price_per_person <= max(float(budget),0)).astype(int)
    cols=['price_per_person','rating','interest_match','within_budget_signal']
    corr=x[cols].corr(numeric_only=True)
    return corr

def weather_trend(weather_df):
    if weather_df is None or weather_df.empty: return pd.DataFrame()
    x=weather_df.copy(); x['date']=pd.to_datetime(x['date'])
    return x.groupby('date',as_index=False).agg(temperature_c=('temperature_c','mean'),rain_mm=('rain_mm','sum'),humidity_pct=('humidity_pct','mean'))
