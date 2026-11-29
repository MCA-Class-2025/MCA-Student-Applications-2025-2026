import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from .analysis import grid_summary, correlation
from .preprocessing import PERIODS, GRID

BLUE='#2563EB'; TEAL='#0F766E'; PURPLE='#7C3AED'; ORANGE='#F59E0B'; NAVY='#14213D'
PALETTE=[BLUE,TEAL,PURPLE,ORANGE,'#64748B']
LABELS={'car_hours':'Recorded car-hours','centroid_lat':'Latitude (degrees)' ,'centroid_lon':'Longitude (degrees)' ,'distance_km':'Distance to reference (km)','peak_hour':'Recorded peak hour (0–23)','peak_period':'Peak-hour period','quadrant':'Reference quadrant','availability_band':'Availability band','grid_cell':'Grid cell','count':'Zone records','mean_car_hours':'Mean car-hours','zones':'Zone records','total_car_hours':'Total recorded car-hours'}

def style(fig,title):
    fig.update_layout(title=title,template='plotly_white',height=420,paper_bgcolor='#FFFFFF',plot_bgcolor='#FFFFFF',font=dict(color=NAVY,size=12),margin=dict(l=45,r=30,t=65,b=45),legend_title_text='')
    return fig

def empty(title):
    f=go.Figure(); f.add_annotation(text='Insufficient valid observations',showarrow=False,x=.5,y=.5,xref='paper',yref='paper'); return style(f,title)

def chart_catalog(df):
    """Yield figures one at a time, with method and interpretation."""
    if df.empty: return
    v=df.dropna(subset=['car_hours']); m=v[v.valid_location]; loc=df[df.valid_location]; p=df.dropna(subset=['peak_hour']); g=grid_summary(df)
    pv=v.dropna(subset=['peak_period']); d=v.dropna(subset=['distance_km']); q=v.dropna(subset=['quadrant']); band=v.dropna(subset=['availability_band']); c=correlation(df)
    kw=dict(labels=LABELS,color_discrete_sequence=PALETTE)
    def emit(section,method,title,fig,desc):
        return section,method,style(fig,title) if fig is not None else empty(title),desc
    # Coordinate axes are locally scaled so degrees approximate physical aspect ratio.
    def spatial(fig):
        if len(loc): fig.update_yaxes(scaleanchor='x',scaleratio=1/max(np.cos(np.radians(loc.centroid_lat.median())),.01))
        return fig
    f=px.scatter(m,x='centroid_lon',y='centroid_lat',color='car_hours',color_continuous_scale='Viridis',hover_data=['source_row','peak_hour'],**kw) if len(m) else None
    if f: f.update_traces(marker_size=10); spatial(f)
    yield emit('Spatial Intelligence','Coordinate point map','01 · Geographic availability map',f,'Latitude and longitude locate zone centroids; colour represents recorded car-hours. Look for nearby high or low values. No basemap or online tiles.')
    f=px.density_heatmap(loc,x='centroid_lon',y='centroid_lat',nbinsx=12,nbinsy=12,color_continuous_scale='Blues',labels=LABELS) if len(loc) else None
    if f: spatial(f)
    yield emit('Spatial Intelligence','Spatial density heatmap','02 · Density of observed zone centroids',f,'Counts observations in coordinate bins. Dense cells represent more observed zone centres, not population or demand.')
    f=px.density_contour(loc,x='centroid_lon',y='centroid_lat',labels=LABELS,color_discrete_sequence=PALETTE) if len(loc)>=3 and loc.centroid_lat.nunique()>1 and loc.centroid_lon.nunique()>1 else None
    if f: f.update_traces(contours_coloring='fill',colorscale='Teal'); spatial(f)
    yield emit('Spatial Intelligence','Density contour','03 · Spatial concentration contours',f,'Contour bands show binned concentrations of observed coordinates. Compare dense and sparse areas; these are not administrative boundaries.')
    f=None
    if len(g) and g.mean_car_hours.notna().any():
        z=g.pivot(index='grid_y',columns='grid_x',values='mean_car_hours'); ys=np.arange(round(z.index.min()/GRID),round(z.index.max()/GRID)+1)*GRID; xs=np.arange(round(z.columns.min()/GRID),round(z.columns.max()/GRID)+1)*GRID
        # Round floating grid boundaries before reindexing.
        z.index=z.index.round(8); z.columns=z.columns.round(8); z=z.reindex(index=ys.round(8),columns=xs.round(8))
        f=go.Figure(go.Heatmap(x=xs+GRID/2,y=ys+GRID/2,z=z.values,colorscale='Viridis',colorbar_title='Mean car-hours',hoverongaps=False)); f.update_xaxes(title='Longitude (degrees)' ); f.update_yaxes(title='Latitude (degrees)' ); spatial(f)
    yield emit('Spatial Intelligence','Gridded thematic map','04 · Mean availability by 0.02° grid cell',f,'Each coloured cell shows mean car-hours across observed zones in that cell. Blank cells have no usable observations; cells are not actual district boundaries.')
    f=px.scatter(g.dropna(subset=['mean_car_hours']),x='zones',y='mean_car_hours',size='zones',color='mean_car_hours',hover_name='grid_cell',color_continuous_scale='Viridis',**kw) if g.mean_car_hours.notna().any() else None
    yield emit('Spatial Intelligence','Bubble chart','05 · Grid coverage versus availability',f,'Compare zone counts (x and size) with mean availability (y and colour). Look for cells with high availability and sufficient observations.')
    agg=q.groupby('quadrant',as_index=False).car_hours.mean().sort_values('car_hours',ascending=False)
    yield emit('Availability Performance','Bar chart','06 · Mean car-hours by quadrant',px.bar(agg,x='quadrant',y='car_hours',**kw) if len(agg) else None,'Compare average availability in four quadrants relative to the fixed median-coordinate reference. These are analytical groups, not boroughs.')
    yield emit('Availability Performance','Histogram','07 · Distribution of recorded car-hours',px.histogram(v,x='car_hours',nbins=24,**kw) if len(v) else None,'Shows frequency in numeric intervals. Look for the typical range, skew and rare high values.')
    yield emit('Availability Performance','Box plot','08 · Availability by peak-hour period',px.box(pv,x='peak_period',y='car_hours',color='peak_period',category_orders={'peak_period':PERIODS},**kw) if len(pv) else None,'Compare medians, quartiles and possible outliers among four clock-hour bands.')
    yield emit('Availability Performance','Violin plot','09 · Availability density by quadrant',px.violin(q,x='quadrant',y='car_hours',color='quadrant',box=True,points=False,**kw) if len(q) else None,'Compare distribution shapes and spread across quadrants; density is smoothed and small groups require caution.')
    yield emit('Availability Performance','ECDF','10 · Cumulative availability distribution',px.ecdf(v,x='car_hours',**kw) if len(v) else None,'The cumulative proportion shows how many zones have car-hours at or below a value.')
    counts=band.availability_band.value_counts().rename_axis('availability_band').reset_index(name='count')
    yield emit('Availability Performance','Donut chart','11 · Share of high availability records',px.pie(counts,names='availability_band',values='count',hole=.65,color='availability_band',color_discrete_map={'High availability':TEAL,'Below threshold':'#94A3B8'}) if len(counts) else None,'Shows valid records above or equal to the full-data 75th percentile versus below it; not a shortage or congestion label.')
    t=q.dropna(subset=['peak_period']).groupby(['quadrant','peak_period'],as_index=False).car_hours.sum().query('car_hours > 0')
    yield emit('Availability Performance','Treemap','12 · Availability by quadrant and peak period',px.treemap(t,path=['quadrant','peak_period'],values='car_hours',color='quadrant',**kw) if len(t) else None,'Area shows contribution to the sum of recorded car-hours, split by quadrant and peak period.')
    h=p.peak_hour.value_counts().reindex(range(24),fill_value=0).rename_axis('peak_hour').reset_index(name='count')
    f=go.Figure(go.Barpolar(r=h['count'],theta=h.peak_hour*15,width=[15]*24,marker_color=BLUE,hovertext=[f'{i:02d}:00' for i in range(24)],hovertemplate='%{hovertext}: %{r} zones<extra></extra>')) if len(p) else None
    if f: f.update_layout(polar=dict(angularaxis=dict(direction='clockwise',rotation=90,tickmode='array',tickvals=list(range(0,360,45)),ticktext=[f'{i:02d}:00' for i in range(0,24,3)]),radialaxis=dict(ticksuffix=' zones')))
    yield emit('Peak-Hour Patterns','Polar chart','13 · Peak-hour frequency clock',f,'A circular clock shows the number of zones whose recorded peak occurs in each hour. It does not show hourly traffic volume or a chronological series.')
    h2=v.dropna(subset=['peak_hour']).groupby('peak_hour').car_hours.sum().sort_values(ascending=False)
    f=None
    if len(h2) and h2.sum()>0:
        hours=[f'{int(i):02d}:00' for i in h2.index]; f=make_subplots(specs=[[{'secondary_y':True}]]); f.add_trace(go.Bar(x=hours,y=h2.values,name='Car-hours',marker_color=BLUE),secondary_y=False); f.add_trace(go.Scatter(x=hours,y=h2.cumsum()/h2.sum()*100,name='Cumulative share',mode='lines+markers',line_color=ORANGE),secondary_y=True); f.update_yaxes(title_text='Recorded car-hours',secondary_y=False); f.update_yaxes(title_text='Cumulative %',range=[0,105],secondary_y=True); f.update_xaxes(title_text='Peak-hour category (ranked)',type='category')
    yield emit('Peak-Hour Patterns','Pareto chart','14 · Peak-hour categories ranked by car-hours',f,'Bars sum car-hours for zones with that peak hour; the line is cumulative sum divided by the total. This is not an hourly availability series.')
    cross=pd.crosstab(df.quadrant,df.peak_period,normalize='index').reindex(columns=PERIODS,fill_value=0)*100
    yield emit('Peak-Hour Patterns','100% stacked bar','15 · Peak periods by quadrant',px.bar(cross.reset_index().melt(id_vars='quadrant',var_name='peak_period',value_name='percentage'),x='quadrant',y='percentage',color='peak_period',barmode='stack',labels={'percentage':'Share of zone records (%)',**LABELS},color_discrete_sequence=PALETTE) if len(cross) else None,'Compare the proportion of valid peak-period records within each quadrant. Each bar sums to 100%.')
    yield emit('Statistical Relationships','Scatter plot','16 · Distance to reference versus car-hours',px.scatter(d,x='distance_km',y='car_hours',color='peak_period',opacity=.75,**kw) if len(d) and d.peak_period.notna().all() else (px.scatter(d,x='distance_km',y='car_hours',opacity=.75,**kw) if len(d) else None),'Explore association between distance from the median-coordinate reference and availability. The reference is not the city centre and correlation does not prove causation.')
    yield emit('Statistical Relationships','Correlation matrix','17 · Numerical Pearson correlations',px.imshow(c,zmin=-1,zmax=1,color_continuous_scale='RdBu_r',text_auto='.2f',aspect='auto',labels={'color':'Pearson r'}) if len(c)>=2 else None,'Displays linear associations using valid paired values. Raw peak hour is excluded because clock hours wrap around midnight.')
    s=m.dropna(subset=['distance_km']); dims=['car_hours','distance_km','centroid_lat','centroid_lon']
    f=px.scatter_matrix(s,dimensions=dims,**kw) if len(s)>=3 else None
    if f: f.update_traces(diagonal_visible=False,marker=dict(size=4,opacity=.55,color=PURPLE)); f.update_layout(height=580)
    yield emit('Statistical Relationships','Scatter matrix','18 · Multivariable geographic relationships',f,'Compare several numerical variables pairwise. Latitude, longitude and distance are geometrically related; this is exploratory.')
    f=px.parallel_coordinates(s,dimensions=dims,color='car_hours',color_continuous_scale='Viridis',labels=LABELS) if len(s)>=2 and s.car_hours.nunique()>1 else None
    yield emit('Statistical Relationships','Parallel coordinates','19 · Multivariate zone profiles',f,'Each line is a zone. Follow lines across coordinates, distance and availability to explore combinations of attributes.')

    # Category contributions, not a chronological change.
    w=q.groupby('quadrant').car_hours.sum().sort_index()
    f=None
    if len(w):
        f=go.Figure(go.Waterfall(x=list(w.index)+['Total'],y=list(w.values)+[0],measure=['relative']*len(w)+['total'],increasing=dict(marker_color=TEAL),totals=dict(marker_color=BLUE))); f.update_yaxes(title='Recorded car-hours'); f.update_xaxes(title='Reference quadrant')
    yield emit('Availability Performance','Waterfall chart','20 · Quadrant contributions to recorded car-hours',f,'Adds quadrant totals step by step to show how the mapped availability total is composed. This is an additive breakdown, not a time trend.')
    links=df.dropna(subset=['quadrant','peak_period']).groupby(['quadrant','peak_period']).size().reset_index(name='count')
    f=None
    if len(links):
        left=sorted(links.quadrant.unique()); right=[p for p in PERIODS if p in set(links.peak_period)]; nodes=left+right
        f=go.Figure(go.Sankey(node=dict(label=nodes,pad=18,thickness=18,color=[BLUE]*len(left)+[TEAL]*len(right)),link=dict(source=[left.index(x) for x in links.quadrant],target=[len(left)+right.index(x) for x in links.peak_period],value=links['count'].tolist())))
    yield emit('Peak-Hour Patterns','Sankey diagram','21 · Quadrant to peak-period composition',f,'Link width is the number of zone records for each quadrant and peak-hour group. These links represent a cross-tabulation, not vehicle movements.')
