import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from src.data_loader import load_data, DATA_PATH
from src.preprocessing import prepare, PERIODS
from src.analysis import filter_data, kpis

st.set_page_config(page_title="GeoMobility | Urban Mobility BI", page_icon="🌐", layout="wide")

# Compact dashboard styling: tuned for a single widescreen view.
st.markdown("""
<style>
:root { --bg:#07121f; --panel:#101f30; --border:rgba(100,190,220,.18); --cyan:#4de0cf; --blue:#64a9ff; --muted:#91a9bd; }
html, body, [data-testid="stAppViewContainer"], .stApp { 
 background: radial-gradient(ellipse at 15% 0%, rgba(19,100,140,.30), transparent 38%),
 radial-gradient(ellipse at 88% 95%, rgba(0,140,120,.22), transparent 38%),
 linear-gradient(130deg,#050b14 0%,#0a1b2b 52%,#06111d 100%) !important;
 color:#e7f2fb !important; }
[data-testid="stAppViewContainer"] { min-height:100vh !important; }
[data-testid="stHeader"] { background:transparent !important; }
.block-container { padding: .55rem .9rem .2rem !important; max-width: 1900px !important; }
[data-testid="stVerticalBlock"] { gap:.38rem !important; }
.dashboard-title { font-size:1.5rem; font-weight:800; letter-spacing:.025em; color:#f0f8ff; margin:0; }
.dashboard-sub { font-size:.68rem; color:#8ba7bb; letter-spacing:.14em; text-transform:uppercase; margin-top:0; }
.kpi { background:linear-gradient(145deg,rgba(20,49,70,.96),rgba(9,24,39,.98)); border:1px solid rgba(66,177,205,.30); border-radius:12px; padding:8px 12px; min-height:64px; box-shadow:0 5px 20px rgba(0,0,0,.20); }
.kpi-label { font-size:.66rem; letter-spacing:.1em; text-transform:uppercase; color:#8eaabe; }
.kpi-value { font-size:1.28rem; line-height:1.3; font-weight:750; color:#e9f8ff; }
.kpi-accent { color:#4de0cf; }
.panel { background:rgba(12,27,42,.84); border:1px solid var(--border); border-radius:9px; padding:3px 6px 0; }
[data-testid="stSelectbox"] label, [data-testid="stSlider"] label { font-size:.62rem !important; color:#9cb5c9 !important; }
[data-testid="stSelectbox"] div[data-baseweb="select"] { background:#10283a !important; border:1px solid #24516a !important; border-radius:8px !important; }
[data-testid="stSelectbox"] div[data-baseweb="select"] * { color:#dceefa !important; }
[data-testid="stSelectbox"] div[data-baseweb="select"] svg { fill:#4de0cf !important; }
[data-testid="stSlider"] [data-baseweb="slider"] { padding-top:.1rem !important; }
[data-testid="stSlider"] [data-testid="stTickBar"] { display:none !important; }
[data-testid="stHorizontalBlock"] { gap:.55rem !important; }
[data-testid="stPlotlyChart"] { background:transparent !important; }
[data-testid="stPlotlyChart"] svg { background:transparent !important; }
[data-testid="stMarkdownContainer"] p { margin-bottom:.15rem !important; }
[data-testid="stPlotlyChart"] { margin:0 !important; }
[data-testid="stCaptionContainer"] p { color:#829eb4 !important; font-size:.58rem !important; }
[data-testid="stPlotlyChart"] iframe { border-radius:10px; }
[data-testid="stMetric"] { background:transparent; }
footer { visibility:hidden; }
/* reduce Streamlit's vertical spacing for widescreen presentation */
section.main > div { padding-top:0 !important; }
@media(max-width:1100px){ .kpi-value{font-size:1rem;} .block-container{padding:.4rem !important;} }
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def get_data():
    raw=load_data(DATA_PATH)
    clean, quality, meta=prepare(raw)
    return raw, clean, quality, meta


try:
    raw, clean, quality, meta = get_data()
except Exception as exc:
    st.error(f"Could not load dataset: {exc}")
    st.stop()

# Dashboard header
h1, h2 = st.columns([3.6,1.2])
with h1:
    st.markdown('<div class="dashboard-title">🌐 GeoMobility <span style="color:#27d9c5">INSIGHTS</span></div><div class="dashboard-sub">MONTRÉAL · GEOSPATIAL CAR-SHARE ANALYTICS</div>', unsafe_allow_html=True)
with h2:
    st.markdown('<div style="text-align:right;color:#7f9eb4;font-size:.65rem;padding-top:7px">LIVE FILTERED VIEW · DATASET SNAPSHOT</div>', unsafe_allow_html=True)

# Small global filters, always visible at top of dashboard
f1,f2,f3,f4 = st.columns([1,1,1,1.15])
with f1:
    quadrant = st.selectbox('REFERENCE QUADRANT', ['All'] + sorted(clean.quadrant.dropna().unique().tolist()), key='q_filter')
with f2:
    period = st.selectbox('PEAK PERIOD', ['All'] + list(PERIODS), key='p_filter')
with f3:
    band = st.selectbox('AVAILABILITY CLASS', ['All','High availability','Below threshold'], key='b_filter')
with f4:
    max_hours = float(clean.car_hours.max()) if clean.car_hours.notna().any() else 0
    selected_range = st.slider('CAR-HOURS RANGE',0.0,max_hours,(0.0,max_hours),key='hour_range')

cats={}; ranges={'car_hours':selected_range}
if quadrant!='All': cats['quadrant']=[quadrant]
if period!='All': cats['peak_period']=[period]
if band!='All': cats['availability_band']=[band]
filtered=filter_data(clean,cats,ranges)
if filtered.empty:
    st.warning('No data matches these filters. Widen the selections to restore the dashboard.')
    st.stop()

# KPI row responds to every filter
m=kpis(filtered)
def kpi(label,value,accent=False):
    css_class='kpi-accent' if accent else ''
    return f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value {css_class}">{value}</div></div>'
valid=filtered.dropna(subset=['car_hours'])
metrics=[
 ('ZONE RECORDS',f'{len(filtered):,}',True),
 ('TOTAL CAR-HOURS',f'{valid.car_hours.sum():,.0f}',False),
 ('AVG AVAILABILITY',f'{valid.car_hours.mean():,.1f}' if len(valid) else '—',False),
 ('MAPPED LOCATIONS',f'{filtered.valid_location.sum():,} ({filtered.valid_location.mean()*100:.1f}%)',False),
]
cols=st.columns(4)
for c,(label,value,accent) in zip(cols,metrics):
    c.markdown(kpi(label,value,accent),unsafe_allow_html=True)

# Plot style settings for all charts
def dark(fig,height=188):
    fig.update_layout(template='plotly_dark',height=height,margin=dict(l=8,r=8,t=30,b=22),
      paper_bgcolor='rgba(12,27,42,0)',plot_bgcolor='rgba(12,27,42,0)',font=dict(color='#c4d9e8',size=9),
      title=dict(font=dict(size=11,color='#e0f5ff'),x=.02,xanchor='left'),legend=dict(font=dict(size=7)),
      colorway=['#27d9c5','#3d9cff','#8b7bff','#ffb454','#e56bba'])
    fig.update_xaxes(gridcolor='#183349',zerolinecolor='#183349',title_font_size=9,tickfont_size=8)
    fig.update_yaxes(gridcolor='#183349',zerolinecolor='#183349',title_font_size=9,tickfont_size=8)
    return fig

def card(fig):
    st.plotly_chart(fig,use_container_width=True,config={'displaylogo':False,'modeBarButtonsToRemove':['lasso2d','select2d'],'responsive':True})

# Build exactly ten distinct chart types from the currently filtered data.
loc=filtered[filtered.valid_location]
charts=[]
# 1. Coordinate scatter map
if len(loc):
    f=px.scatter(loc,x='centroid_lon',y='centroid_lat',color='car_hours',size='car_hours',size_max=12,
      hover_data=['peak_hour','quadrant','grid_cell'],color_continuous_scale='Tealgrn',title='01 · Geographic Availability')
    f.update_yaxes(scaleanchor='x',scaleratio=1/max(np.cos(np.radians(loc.centroid_lat.median())),.01))
else:
    f=go.Figure().add_annotation(text='No mapped rows in this filter',x=.5,y=.5,showarrow=False)
charts.append(dark(f))
# 2. Horizontal bar
q=valid.groupby('quadrant',observed=True).car_hours.mean().sort_values()
f=px.bar(q,x=q.values,y=q.index,orientation='h',title='02 · Mean Car-Hours by Quadrant',labels={'x':'Mean car-hours','y':'Quadrant'},color=q.values,color_continuous_scale='Teal')
charts.append(dark(f))
# 3. Histogram
f=px.histogram(valid,x='car_hours',nbins=18,title='03 · Availability Distribution',labels={'car_hours':'Car-hours','count':'Zone count'},color_discrete_sequence=['#3d9cff'])
charts.append(dark(f))
# 4. Donut share
counts=valid.availability_band.value_counts().reset_index(); counts.columns=['availability_band','records']
f=px.pie(counts,names='availability_band',values='records',hole=.62,title='04 · Availability Mix',color_discrete_sequence=['#27d9c5','#40556c'])
f.update_traces(textposition='inside',textfont_size=8)
charts.append(dark(f))
# 5. Box plot
f=px.box(valid,x='peak_period',y='car_hours',color='peak_period',title='05 · Availability Spread by Peak Period',points='outliers',labels={'peak_period':'Peak period','car_hours':'Car-hours'})
charts.append(dark(f))
# 6. Correlation heatmap
corr=filtered[['car_hours','distance_km','centroid_lat','centroid_lon']].corr(min_periods=3)
f=px.imshow(corr,zmin=-1,zmax=1,text_auto='.2f',color_continuous_scale='RdBu_r',title='06 · Correlation Matrix',labels={'color':'Pearson r'})
charts.append(dark(f))
# 7. Polar hour chart
ph=filtered.peak_hour.value_counts().reindex(range(24),fill_value=0)
f=go.Figure(go.Barpolar(r=ph.values,theta=ph.index*15,width=14,marker_color='#27d9c5'))
f.update_layout(title='07 · Peak Hour Clock',polar=dict(angularaxis=dict(direction='clockwise',rotation=90,tickmode='array',tickvals=list(range(0,360,90)),ticktext=['00','06','12','18']),radialaxis=dict(gridcolor='#183349')))
charts.append(dark(f))
# 8. Treemap
tr=valid.groupby(['quadrant','peak_period'],observed=True).car_hours.sum().reset_index()
f=px.treemap(tr,path=['quadrant','peak_period'],values='car_hours',color='car_hours',color_continuous_scale='Teal',title='08 · Availability Treemap')
charts.append(dark(f))
# 9. Scatter relationship
f=px.scatter(valid,x='distance_km',y='car_hours',color='peak_period',hover_data=['quadrant','peak_hour'],title='09 · Distance vs Availability',labels={'distance_km':'Distance (km)','car_hours':'Car-hours'})
charts.append(dark(f))
# 10. Area chart (categorical peak-hour aggregates, not a time series)
by_hour=valid.groupby('peak_hour',observed=True).car_hours.sum().reindex(range(24),fill_value=0).reset_index()
f=px.area(by_hour,x='peak_hour',y='car_hours',title='10 · Car-Hours by Recorded Peak Hour',labels={'peak_hour':'Peak-hour category','car_hours':'Sum of car-hours'},color_discrete_sequence=['#27d9c5'])
f.update_traces(line=dict(width=2),fill='tozeroy')
charts.append(dark(f))

# 5-column x 2-row chart matrix for a compact widescreen presentation.
for row_start in range(0,len(charts),5):
    row=st.columns(5,gap='small')
    for c,fig in zip(row,charts[row_start:row_start+5]):
        with c:
            with st.container(border=True): card(fig)
st.caption('FILTERED VIEW • Charts update with selected filters. Car-hours indicate recorded availability—not trips or traffic volume. Peak hour is a zone attribute, not a dated time series.')
