"""Plotly charts with offline rendering and a consistent business palette."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from .analysis import LABELS, hourly_volume, correlation, sample
from .preprocessing import DAYS

BLUE='#36B8F0'; TEAL='#30D5C1'; PURPLE='#9B8CFF'; ORANGE='#FFB45C'; RED='#FF6F82'; GREEN='#43D39A'
COLORS=[BLUE,TEAL,PURPLE,ORANGE,'#8AA4BA','#49A9B7','#D47AA5',GREEN,'#B39CFF','#E0A36D','#9AAFC4']
BANDS={'High volume':RED,'Below high-volume threshold':GREEN,'Unknown':'#64748B'}


def style(fig,title):
    fig.update_layout(title=dict(text=title,font=dict(size=15,color='#DCEFF8')),template='plotly_dark',
                      paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font=dict(color='#B9D3E1',size=10),
                      colorway=COLORS,margin=dict(l=36,r=24,t=52,b=55),height=340,
                      legend=dict(orientation='h',y=-.18,font=dict(size=9)),hoverlabel=dict(namelength=-1),
                      xaxis=dict(gridcolor='#203F52',zerolinecolor='#203F52'),
                      yaxis=dict(gridcolor='#203F52',zerolinecolor='#203F52'))
    return fig


def charts(df, section, threshold):
    """Yield (figure, interpretation). Empty/constant subsets omit unsuitable charts."""
    h=hourly_volume(df)
    v=df.dropna(subset=['traffic_volume'])
    def emit(fig,title,note):
        return style(fig,title),note
    def xp(func,data,**kwargs):
        return func(data,labels=LABELS,color_discrete_sequence=COLORS,**kwargs)
    if section=='Traffic performance' and len(h):
        g=h.groupby('day_of_week').traffic_volume.mean().reindex(DAYS).dropna().rename('average').reset_index()
        yield emit(xp(px.bar,g,x='day_of_week',y='average'), '01 · Average traffic by weekday', 'Bar chart: compares mean volume per distinct observed hour across weekdays; look for the busiest day.')
        g=h.groupby('date').traffic_volume.mean().rename('average').reset_index()
        yield emit(xp(px.line,g,x='date',y='average',markers=len(g)<40), '02 · Daily traffic trend', 'Line chart: daily mean hourly volume, not daily totals; gaps may reflect unobserved dates. Look for changes over time.')
        yield emit(xp(px.histogram,h,x='traffic_volume',nbins=40), '03 · Traffic volume distribution', 'Histogram: frequency of distinct timestamp volumes; look for common values, spread and multiple peaks.')
        if pd.notna(threshold):
            b=pd.DataFrame({'volume_band':np.where(h.traffic_volume.ge(threshold),'High volume','Below high-volume threshold')}).value_counts().rename('count').reset_index()
            yield emit(xp(px.pie,b,names='volume_band',values='count',hole=.60,color='volume_band',color_discrete_map=BANDS), '04 · High-volume share', 'Donut chart: proportion of valid observed hours above or equal to the full-data 75th percentile. High volume is not measured congestion.')
        g=h.groupby('day_type').traffic_volume.mean().rename('average').reset_index()
        yield emit(xp(px.bar,g,x='average',y='day_type',orientation='h'), '05 · Weekday versus weekend', 'Horizontal bar: compares hourly averages rather than totals, which can reflect unequal observation coverage.')
        # Exact empirical cumulative distribution using distinct timestamps.
        x=h.traffic_volume.value_counts().sort_index(); cum=x.cumsum()/x.sum()*100
        fig=go.Figure(go.Scatter(x=x.index,y=cum,mode='lines',line_shape='hv',line=dict(color=PURPLE)))
        fig.update_xaxes(title='Traffic volume'); fig.update_yaxes(title='Cumulative observed hours (%)',range=[0,100])
        yield emit(fig,'06 · Empirical cumulative distribution','ECDF: percentage of observed hours at or below each traffic volume; useful for percentile-based planning.')
    if section=='Time and demand' and len(h):
        g=h.groupby('hour').traffic_volume.mean().rename('average').reset_index()
        yield emit(xp(px.area,g,x='hour',y='average'), '07 · Hourly demand profile','Area chart: average volume by clock hour; inspect morning and evening demand peaks.')
        if h.traffic_volume.nunique()>1:
            yield emit(xp(px.box,h,x='peak_period',y='traffic_volume',color='peak_period',points=False),'08 · Volume by peak window','Box plot: compares median, quartiles and spread across explicitly defined clock windows; whiskers follow Plotly defaults.')
            yield emit(xp(px.violin,sample(h,5000),x='day_type',y='traffic_volume',color='day_type',box=True,points=False),'09 · Weekday/weekend density','Violin plot: distribution shape by day type; deterministic random sample of up to 5,000 distinct hours for rendering only.')
        z=h.pivot_table(index='day_of_week',columns='hour',values='traffic_volume',aggfunc='mean').reindex(DAYS).reindex(columns=range(24))
        fig=go.Figure(go.Heatmap(z=z.values,x=list(z.columns),y=list(z.index),colorscale='Blues',colorbar=dict(title='Mean volume'),hoverongaps=False))
        fig.update_xaxes(title='Hour of day'); fig.update_yaxes(title='Day of week',autorange='reversed')
        yield emit(fig,'10 · Weekly traffic intensity','Time heatmap: mean volume for each weekday-hour combination. Blank cells are unobserved, not zero.')
        if h.hour.nunique()>=3:
            p=h.groupby(['hour','day_type']).traffic_volume.mean().unstack()
            fig=go.Figure()
            for c in p:
                series=p[c].dropna(); fig.add_trace(go.Scatterpolar(r=series.values,theta=series.index*15,name=c,mode='lines+markers'))
            fig.update_layout(polar=dict(angularaxis=dict(rotation=90,direction='clockwise',tickmode='array',tickvals=list(range(0,360,45)),ticktext=['00','03','06','09','12','15','18','21']),radialaxis=dict(title='Mean volume')))
            yield emit(fig,'11 · 24-hour demand clock','Polar chart: compares weekday and weekend hourly demand around a 24-hour clock; inspect time-of-day differences.')
        g=h.groupby('hour').traffic_volume.sum().sort_values(ascending=False); pct=g.cumsum()/g.sum()*100 if g.sum()>0 else None
        if pct is not None:
            fig=make_subplots(specs=[[{'secondary_y':True}]])
            fig.add_trace(go.Bar(x=g.index.astype(str),y=g.values,name='Vehicle observations',marker_color=BLUE),secondary_y=False)
            fig.add_trace(go.Scatter(x=g.index.astype(str),y=pct.values,name='Cumulative %',mode='lines+markers',line=dict(color=ORANGE)),secondary_y=True)
            fig.update_xaxes(title='Ranked hour of day',type='category'); fig.update_yaxes(title='Vehicle observations',secondary_y=False); fig.update_yaxes(title='Cumulative %',range=[0,105],secondary_y=True)
            yield emit(fig,'12 · Pareto of observed traffic by hour','Pareto chart: hourly totals ranked descending, with cumulative total divided by the sum of all selected observed hourly volumes. Coverage affects totals.')
        m=h.groupby(['year','month']).traffic_volume.mean(); m.index=[f'{y}-{mo:02}' for y,mo in m.index]
        if len(m)>=2:
            changes=m.diff().iloc[1:]; fig=go.Figure(go.Waterfall(x=[m.index[0],*changes.index,'Last mean'],y=[m.iloc[0],*changes.values,0],measure=['absolute']+['relative']*len(changes)+['total'],increasing=dict(marker_color=BLUE),decreasing=dict(marker_color=ORANGE),totals=dict(marker_color=TEAL)))
            fig.update_xaxes(title='Observed month'); fig.update_yaxes(title='Average hourly volume')
            yield emit(fig,'13 · Monthly change bridge','Waterfall chart: first observed monthly mean plus changes between consecutive observed months equals last mean; missing months are skipped.')
    if section=='Weather and environment' and len(v):
        g=v.groupby('weather_main').traffic_volume.agg(average='mean',n='count').reset_index().sort_values('average',ascending=False)
        yield emit(xp(px.bar,g,x='weather_main',y='average',hover_data=['n']), '14 · Average traffic by weather','Bar chart: record-level weather group means, with sample counts in hover; multiple weather reports may share a timestamp. No causal inference.')
        g=v.groupby(['weather_main','weather_description']).size().rename('count').reset_index()
        yield emit(xp(px.treemap,g,path=['weather_main','weather_description'],values='count'), '15 · Weather report hierarchy','Treemap: area reflects number of records by weather and description, not traffic totals or unique hours.')
        q=v.dropna(subset=['temp_c'])
        if len(q)>=3 and q.temp_c.nunique()>1 and q.traffic_volume.nunique()>1:
            yield emit(xp(px.scatter,sample(q),x='temp_c',y='traffic_volume',color='weather_main',opacity=.45), '16 · Temperature versus traffic','Scatter plot: individual record pairs; random sample up to 2,500 with seed 42. Look for association, not causation.')
            # All valid pairs contribute to a pre-aggregated two-dimensional histogram.
            counts,xe,ye=np.histogram2d(q.temp_c,q.traffic_volume,bins=25)
            fig=go.Figure(go.Contour(x=(xe[:-1]+xe[1:])/2,y=(ye[:-1]+ye[1:])/2,z=counts.T,colorscale='Teal',colorbar=dict(title='Records')))
            fig.update_xaxes(title='Temperature (°C)'); fig.update_yaxes(title='Traffic volume')
            yield emit(fig,'17 · Temperature–traffic density contours','Contour chart: bins all valid record pairs; contour levels show concentration of observations rather than a causal effect.')
        g=v.groupby('weather_main').agg(temp_c=('temp_c','mean'),average=('traffic_volume','mean'),n=('traffic_volume','count'),clouds_all=('clouds_all','mean')).dropna().reset_index()
        if len(g):
            yield emit(xp(px.scatter,g,x='temp_c',y='average',size='n',color='weather_main',hover_data=['clouds_all'],size_max=46),'18 · Weather profile bubbles','Bubble chart: mean temperature and mean traffic volume by weather; size indicates valid traffic record count.')
        if pd.notna(threshold):
            g=pd.crosstab(v.weather_main,v.volume_band,normalize='index').mul(100).reset_index().melt(id_vars='weather_main',var_name='volume_band',value_name='share')
            fig=xp(px.bar,g,x='weather_main',y='share',color='volume_band',color_discrete_map=BANDS,barmode='stack'); fig.update_yaxes(title='Share of valid volume records (%)',range=[0,100])
            yield emit(fig,'19 · Volume-band composition by weather','100% stacked bar: within-weather percentages of valid volume records, using the fixed high-volume threshold; not congestion or accident risk.')
    if section=='Statistical analysis':
        c=correlation(df)
        if len(c)>=2:
            names=[LABELS[k] for k in c.columns]; fig=go.Figure(go.Heatmap(z=c.values,x=names,y=names,zmin=-1,zmax=1,zmid=0,colorscale='RdBu',text=np.round(c.values,2),texttemplate='%{text}',colorbar=dict(title='Pearson r')))
            yield emit(fig,'20 · Numerical correlation matrix','Correlation heatmap: pairwise complete record-level Pearson correlations, excluding constant variables. Repeated timestamps can weight associations.')
            cols=[k for k in ['traffic_volume','temp_c','rain_1h','clouds_all'] if k in c]
            complete=df[cols].dropna()
            if len(cols)>=2 and len(complete)>=3:
                fig=xp(px.scatter_matrix,sample(complete,900),dimensions=cols,opacity=.35); fig.update_traces(diagonal_visible=False,showupperhalf=False)
                yield emit(fig,'21 · Multivariable scatter matrix','Scatter matrix: pairwise views of up to 900 complete records (seed 42); useful for clusters and non-linear patterns.')

                p=sample(complete,900)
                fig=go.Figure(go.Parcoords(line=dict(color=p.traffic_volume,colorscale='Blues',showscale=True,colorbar=dict(title='Volume')),dimensions=[dict(label=LABELS[k],values=p[k]) for k in cols]))
                yield emit(fig,'22 · Parallel coordinates','Parallel coordinates: each line is a sampled complete record (up to 900, seed 42); compare simultaneous values across multiple axes.')
