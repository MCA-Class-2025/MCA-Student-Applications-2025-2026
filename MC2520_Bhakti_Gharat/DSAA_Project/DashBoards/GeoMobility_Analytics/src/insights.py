import pandas as pd
from .analysis import grid_summary, kpis, moran_knn

def insights(df):
    if df.empty:
        return ['No matching records.']
    result=[]; v=df.dropna(subset=['car_hours']); m=v[v.valid_location]
    if len(m):
        r=m.loc[m.car_hours.idxmax()]
        result.append(f'Highest recorded availability: {r.car_hours:,.2f} car-hours at ({r.centroid_lat:.5f}, {r.centroid_lon:.5f}).')
    for col,label in [('quadrant','reference-centred quadrant'),('peak_period','peak-hour period')]:
        g=v.groupby(col,observed=True).car_hours.agg(['mean','count']).query('count >= 3')
        if len(g):
            a=g.loc[g["mean"].idxmax()]; result.append(f'{g["mean"].idxmax()} had the highest mean among {label} groups with at least 3 records: {a["mean"]:,.2f} ({int(a["count"])} records).')
    g=grid_summary(df).query('zones >= 3').dropna(subset=['mean_car_hours'])
    if len(g):
        r=g.loc[g.mean_car_hours.idxmax()]; result.append(f'Grid cell {r.grid_cell} had the highest mean among cells with at least 3 zone records: {r.mean_car_hours:,.2f}.')
    p=df.peak_hour.value_counts()
    if len(p): result.append(f'Most frequent recorded peak hour: {int(p.index[0]):02d}:00 ({p.iloc[0]} zone records; ties may exist).')
    r=v[['distance_km','car_hours']].dropna()
    if len(r)>=3 and r.nunique().min()>1:
        result.append(f'Distance from the reference and car-hours had Pearson r = {r.corr().iloc[0,1]:.3f}; association does not establish causation.')
    k=kpis(df)
    if pd.notna(k['High availability share (%)']): result.append(f'{k["High availability share (%)"]:.2f}% of valid availability records meet the fixed full-data upper-quartile threshold.')
    i,neighbors,n=moran_knn(df)
    if pd.notna(i): result.append(f'Descriptive spatial Moran’s I = {i:.3f} using {neighbors} nearest neighbours among {n} records. Positive values suggest similar nearby values; no significance test was performed.')
    return result or ['Insufficient valid observations for insights.']
