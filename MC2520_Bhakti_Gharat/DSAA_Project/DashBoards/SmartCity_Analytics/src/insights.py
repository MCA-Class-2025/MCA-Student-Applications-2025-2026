"""Generate observational, filter-aware findings."""
import pandas as pd
from .analysis import hourly_volume, correlation


def insights(df, threshold):
    h=hourly_volume(df); result=[]
    def rank(frame, group, label, low=False, minimum=3):
        g=frame.groupby(group).traffic_volume.agg(['mean','count'])
        g=g[g['count']>=minimum]
        if not g.empty:
            k=g['mean'].idxmin() if low else g['mean'].idxmax()
            result.append(f'{label}: {k} ({g.loc[k,"mean"]:,.1f} average volume; n={g.loc[k,"count"]:,}).')
    rank(h,'hour','Busiest observed hour (24-hour clock)')
    rank(h,'day_of_week','Highest average-volume weekday name')
    rank(h,'month','Highest average-volume month number')
    rank(df[df.weather_main.ne('Unknown')],'weather_main','Lowest observed weather-category average (record-level)',True)
    rank(df[df.weather_main.ne('Unknown')],'weather_main','Highest observed weather-category average (record-level)')
    for group in ['day_type','peak_period']:
        g=h.groupby(group).traffic_volume.agg(['mean','count'])
        if len(g)>1:
            result.append(f'{group.replace("_"," ").title()}: '+ '; '.join(f'{k}: {r["mean"]:,.1f} (n={int(r["count"])})' for k,r in g.iterrows())+'.')
    if len(h) and pd.notna(threshold):
        result.append(f'{h.traffic_volume.ge(threshold).mean()*100:.1f}% of valid observed hours meet the fixed high-volume threshold ({threshold:,.1f}); this is not measured congestion.')
    if len(h):
        daily=h.groupby('date').traffic_volume.agg(['mean','count']); eligible=daily[daily['count']>=3]
        if len(eligible):
            k=eligible['mean'].idxmax(); result.append(f'Highest daily average among dates with at least 3 observations: {k.date()} ({eligible.loc[k,"mean"]:,.1f}; observed hours={int(eligible.loc[k,"count"])}).')
    corr=correlation(df)
    for c,label in [('temp_c','temperature'),('rain_1h','rainfall'),('clouds_all','cloud coverage')]:
        if 'traffic_volume' in corr and c in corr and pd.notna(corr.loc[c,'traffic_volume']):
            r=corr.loc[c,'traffic_volume']; result.append(f'Traffic volume and {label}: record-level Pearson r = {r:+.3f}; association only, not causation.')
    return result or ['Insufficient observations for the selected filters.']
