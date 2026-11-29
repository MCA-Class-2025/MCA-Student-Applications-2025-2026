"""SmartCity Insights: local Streamlit business intelligence dashboard."""
import pandas as pd
import streamlit as st
import plotly.express as px
from src.data_loader import DEFAULT_PATH, load_data, CATEGORICAL, NUMERIC
from src.preprocessing import prepare, DAYS
from src.analysis import metrics, filter_data, quality, outliers, MEASURES, LABELS, export_csv
from src.visualizations import charts, style
from src.insights import insights

st.set_page_config(page_title='SmartCity Insights',page_icon='🚦',layout='wide',initial_sidebar_state='collapsed')

# Polished widescreen BI presentation styling
st.markdown("""<style>
:root { --bg:#050d18; --panel:#0a1b2b; --teal:#33f0d0; --cyan:#27c9ff; }
html,body,[data-testid='stAppViewContainer'],.stApp { background:#050d18 !important; }
.stApp { background:radial-gradient(ellipse 65% 48% at 0% 5%,rgba(20,105,126,.35),transparent 72%),radial-gradient(ellipse 60% 55% at 100% 8%,rgba(0,185,140,.22),transparent 68%),radial-gradient(ellipse 80% 55% at 50% 100%,rgba(13,76,120,.22),transparent 65%),linear-gradient(145deg,#050d18,#071829 52%,#041c22) !important; color:#e6f7ff; }
[data-testid='stHeader'] { background:transparent !important; }
[data-testid='stMainBlockContainer'] { padding:.35rem .55rem .25rem !important; max-width:100% !important; }
[data-testid='stVerticalBlock'] { gap:.26rem !important; }
[data-testid='stHorizontalBlock'] { gap:.38rem !important; }
.block-container h1 { font-size:1.45rem !important; margin:0 !important; padding:0 !important; }
.block-container h2,.block-container h3 { font-size:.9rem !important; margin:.1rem 0 !important; }
[data-testid='stCaptionContainer'] { font-size:.66rem !important; color:#83abc3 !important; }
[data-testid='stMetric'] { background:linear-gradient(145deg,rgba(15,47,69,.95),rgba(8,28,44,.95)) !important; border:1px solid rgba(46,206,222,.35) !important; border-radius:11px !important; padding:6px 9px !important; box-shadow:0 0 16px rgba(13,178,203,.09),inset 0 0 16px rgba(25,210,195,.035) !important; }
[data-testid='stMetricLabel'] { font-size:.64rem !important; color:#8cb5c9 !important; }
[data-testid='stMetricValue'] { font-size:1.15rem !important; color:#ecfbff !important; }
[data-testid='stPlotlyChart'] { border:1px solid rgba(39,175,205,.23) !important; border-radius:10px !important; background:linear-gradient(160deg,rgba(11,35,54,.8),rgba(6,20,34,.75)) !important; padding:1px !important; box-shadow:0 0 12px rgba(0,195,210,.05) !important; }
[data-testid='stSidebar'] { background:linear-gradient(180deg,#071524,#092537) !important; border-right:1px solid rgba(39,195,217,.25); }
[data-testid='stSelectbox'],[data-testid='stMultiSelect'],[data-testid='stDateInput'],[data-testid='stSlider'] { background:rgba(9,31,48,.9) !important; border-radius:8px !important; }
[data-testid='stExpander'] { border:1px solid rgba(34,121,151,.35) !important; border-radius:9px !important; background:rgba(7,24,39,.6) !important; }
[data-testid='stMarkdownContainer'] p { margin-bottom:.15rem !important; }
hr { border-color:rgba(40,135,160,.28) !important; }
.dashboard-brand { display:flex; align-items:center; gap:8px; padding:2px 0 4px; }
.dashboard-brand .orb { width:20px;height:20px;border-radius:50%;background:radial-gradient(circle at 30% 25%,#d4fff8,#39e5d0 40%,#008a9e 75%);box-shadow:0 0 14px #28d8ce; }
.dashboard-brand .name { color:#eaf9ff;font-size:22px;font-weight:800;letter-spacing:.4px; }
.dashboard-brand .accent { color:#37e2c9; }
.dashboard-brand .meta { margin-left:auto;font-size:9px;letter-spacing:1.4px;color:#77a7bf; }
</style>""",unsafe_allow_html=True)

@st.cache_data(show_spinner='Reading and validating traffic observations...')
def cached_data(path, modification_ns):
    raw=load_data(path)
    clean,report=prepare(raw)
    return raw,clean,report

@st.cache_data(show_spinner=False, max_entries=12)
def cached_metrics(frame, threshold):
    return metrics(frame,threshold)

try:
    raw,df,report=cached_data(str(DEFAULT_PATH),DEFAULT_PATH.stat().st_mtime_ns)
except (OSError,ValueError,pd.errors.ParserError) as exc:
    st.error(f'Unable to load the Metro dataset: {exc}')
    st.info(f'Place the original Metro CSV at {DEFAULT_PATH}. This implementation expects the nine Metro fields.')
    st.stop()

threshold=report['high_volume_threshold']
st.sidebar.title('SmartCity Insights')
st.sidebar.caption('TRAFFIC INTELLIGENCE  /  LOCAL BI')
sections=['Executive overview','Traffic performance','Time and demand','Weather and environment','Statistical analysis','Data quality & EDA','Key insights','Data explorer']
section=st.sidebar.radio('Dashboard section',sections,key='navigation')
st.sidebar.divider()
if st.sidebar.button('Reset all filters',use_container_width=True):
    for key in list(st.session_state):
        if key.startswith('flt_'):
            del st.session_state[key]
    st.rerun()
st.sidebar.subheader('Global filters')
selected={}
valid_dates=df.timestamp.dropna()
dates=None; hours=None
with st.sidebar.expander('Date and time',expanded=True):
    if len(valid_dates):
        bounds=(valid_dates.min().date(),valid_dates.max().date())
        enable=st.checkbox('Restrict date range',key='flt_enable_date')
        if enable:
            choice=st.date_input('Date range',value=bounds,min_value=bounds[0],max_value=bounds[1],key='flt_dates')
            if not isinstance(choice,(tuple,list)) or len(choice)!=2:
                st.info('Select both dates.'); st.stop()
            dates=tuple(choice)
    if st.checkbox('Restrict hours',key='flt_enable_hours'):
        hours=st.slider('Hour range (inclusive)',0,23,(0,23),key='flt_hours')
    for col in ['day_of_week','day_type','peak_period','year','month']:
        if section=='Executive overview' and col in ['day_type','peak_period']:
            continue
        opts=df[col].dropna().unique().tolist()
        opts=[x for x in DAYS+['Unknown'] if x in opts] if col=='day_of_week' else sorted(opts)
        selected[col]=st.multiselect(LABELS.get(col,col),opts,key='flt_'+col)
with st.sidebar.expander('Weather and holiday',expanded=False):
    for col in ['weather_main','weather_description','holiday_status','holiday','volume_band']:
        if section=='Executive overview' and col in ['weather_main','volume_band']:
            continue
        selected[col]=st.multiselect(LABELS.get(col,col.title()),sorted(df[col].dropna().unique().tolist()),key='flt_'+col)
# Executive dashboard quick filters (Power BI-like toolbar)
if section=='Executive overview':
    q1,q2,q3,q4=st.columns(4,gap='small')
    quick_filter_specs=[('day_type','Day type',q1),('peak_period','Peak period',q2),('weather_main','Weather',q3),('volume_band','Traffic volume class',q4)]
    for field,label,slot in quick_filter_specs:
        choices=sorted(df[field].dropna().astype(str).unique().tolist())
        picked=slot.selectbox(label,['All']+choices,key='overview_quick_'+field)
        if picked!='All':
            selected[field]=list(selected.get(field,[]))+[picked]
filtered=filter_data(df,selected,dates,hours)
active=[f'{LABELS.get(k,k)}: {", ".join(map(str,v))}' for k,v in selected.items() if v]
if dates: active.append(f'Date: {dates[0]} to {dates[1]}')
if hours: active.append(f'Hours: {hours[0]:02d}–{hours[1]:02d}')

actual=filtered.timestamp.dropna()
if section!='Executive overview':
    st.title('SmartCity Insights')
    st.caption('TRAFFIC VOLUME & MOBILITY ANALYTICS | Metro interstate observations')
    st.markdown('Explore observed traffic demand, time patterns, weather associations and data quality.')
    a,b=st.columns([2,3]); a.caption(f'Observed range: {actual.min():%d %b %Y} – {actual.max():%d %b %Y}' if len(actual) else 'Observed range: unavailable')
    b.caption(f'{len(filtered):,} of {len(df):,} source records | {len(active)} active filter groups')
    with st.expander('Active filters and measurement definitions'):
        st.write('; '.join(active) if active else 'All source records; no filters applied.')
        st.write('Traffic totals and time charts use one non-conflicting volume per distinct valid timestamp after filtering. Weather and record-level statistics retain all selected source records, so repeated hours may receive more weight. Missing fields are excluded only from calculations requiring those fields.')
        st.write(f'High volume: at least the full-data 75th percentile ({threshold:,.1f}). This is not a congestion measurement. Peak windows are illustrative clock definitions: 07–09 and 16–18 inclusive, not validated rush-hour labels.')
if filtered.empty:
    st.warning('No records match the current filters. Change selections or reset the filters.')
    st.stop()


def show_kpis():
    vals=cached_metrics(filtered,threshold)
    for i in range(0,len(vals),4):
        cols=st.columns(4)
        for col,(name,value) in zip(cols,list(vals.items())[i:i+4]):
            text='N/A' if pd.isna(value) else (f'{value:,.1f}%' if '(%)' in name and 'hours' in name else f'{value:,.1f}' if 'Average' in name or 'Median' in name else f'{value:,.0f}')
            if name=='Average rainfall (mm)' and pd.notna(value): text=f'{value:,.2f}'
            col.metric(name,text,border=True)


def show_charts(page,limit=None,compact=False,chart_list=None):
    count=0
    selected_charts = chart_list if chart_list is not None else charts(filtered,page,threshold)
    for fig,note in selected_charts:
        if limit is not None and count>=limit: break
        if compact:
            fig.update_layout(height=158,margin=dict(l=8,r=6,t=24,b=14),font=dict(size=8),legend=dict(orientation='h',y=-0.15,font=dict(size=7)),title=dict(font=dict(size=10)))
            fig.update_xaxes(title_text=None,automargin=False,tickfont=dict(size=7),gridcolor='#244456',zerolinecolor='#244456',showgrid=False)
            fig.update_yaxes(title_text=None,automargin=False,tickfont=dict(size=7),gridcolor='#244456',zerolinecolor='#244456',showgrid=True)
        if compact:
            if count%5==0: slots=st.columns(5,gap='small')
            target=slots[count%5]
        else:
            if count%2==0: slots=st.columns(2,gap='medium')
            target=slots[count%2]
        with target:
            with st.container(border=True):
                st.plotly_chart(fig,use_container_width=True,theme=None,config={'displaylogo':False,'responsive':True},key=f'{section}_{page}_{count}')
                if not compact: st.caption(note)
        count+=1
    if not count: st.info('Insufficient valid observations or variation for charts on this page.')

if section=='Executive overview':
    # Single-screen Power BI-style executive dashboard: one header, one KPI strip, 2 chart rows.
    st.markdown("<div class='dashboard-brand'><span class='orb'></span><span class='name'>SmartCity <span class='accent'>INSIGHTS</span></span><span class='meta'>METRO TRAFFIC INTELLIGENCE · LIVE ANALYTICS</span></div>",unsafe_allow_html=True)
    k=cached_metrics(filtered,threshold)
    key_metrics=[('Source records',k['Source records']),('Hourly vehicle observations',k['Hourly vehicle observations']),('Average hourly volume',k['Average hourly volume']),('High-volume hours',k['High-volume hours (%)'])]
    kcols=st.columns(4,gap='small')
    for col,(label,value) in zip(kcols,key_metrics):
        if pd.isna(value): display='N/A'
        elif label=='High-volume hours': display=f'{value:.1f}%'
        elif label=='Average hourly volume': display=f'{value:,.1f}'
        else: display=f'{value:,.0f}'
        col.metric(label,display,border=True)
    st.markdown("<div style='font-size:10px;color:#74a9c0;letter-spacing:1px;margin:0 0 2px'>10-CHART OVERVIEW · FILTERS IN THE SIDEBAR</div>",unsafe_allow_html=True)
    # Build a cross-domain compact set of ten distinct charts for the overview screen.
    overview_figures = []
    for domain in ['Traffic performance','Time and demand','Weather and environment','Statistical analysis']:
        overview_figures.extend(list(charts(filtered,domain,threshold)))
    show_charts('Executive overview',limit=10,compact=True,chart_list=overview_figures)
    st.caption('Dataset scope: no measured congestion, speed, accident, coordinates, emission, fuel, road-ID or sensor fields exist. Those metrics are intentionally omitted.')
elif section in ['Traffic performance','Time and demand','Weather and environment']:
    st.header(section); show_kpis(); st.divider(); show_charts(section)
elif section=='Statistical analysis':
    st.header('Statistical analysis')
    st.caption('Record-level descriptive statistics; repeated timestamps may weight results. No hypothesis tests or causal claims.')
    st.dataframe(filtered[MEASURES].describe().T,use_container_width=True)
    st.subheader('IQR outlier detection'); st.dataframe(outliers(filtered),use_container_width=True,hide_index=True)
    st.caption('IQR flags observations outside Q1 − 1.5×IQR and Q3 + 1.5×IQR. Flags are not automatic deletion rules.')
    st.divider(); show_charts(section)
elif section=='Data quality & EDA':
    st.header('Data quality and exploratory analysis')
    r=raw.loc[filtered.index]; _,local=prepare(r)
    cols=st.columns(3)
    for c,(label,value) in zip(cols,[('Selected source records',len(r)),('Original columns',r.shape[1]),('True missing cells',r.isna().sum().sum())]): c.metric(label,f'{value:,}',border=True)
    cols=st.columns(3)
    for c,(label,value) in zip(cols,[('Exact duplicate excess',r.duplicated().sum()),('Numeric fields',len(r.select_dtypes(include='number').columns)),('Text fields (incl. timestamp)',len(r.select_dtypes(exclude='number').columns))]): c.metric(label,f'{value:,}',border=True)
    st.caption('All quality tables below are for selected raw records, unless explicitly marked as full-source audit. Literal None is not missing.')
    st.subheader('Original data preview'); st.dataframe(r.head(100),use_container_width=True)
    st.subheader('Schema, missing cells and unique counts'); st.dataframe(quality(r),use_container_width=True)
    st.subheader('Numerical ranges and descriptive statistics'); st.dataframe(filtered[MEASURES].describe().T,use_container_width=True)
    st.subheader('Categorical frequencies')
    c=st.selectbox('Explore category',CATEGORICAL)
    f=filtered[c].value_counts(dropna=False).rename('Records').to_frame(); f['Percent']=f.Records/f.Records.sum()*100
    st.dataframe(f,use_container_width=True)
    frequency=f.rename_axis('Category').reset_index()
    fig=style(px.bar(frequency,x='Category',y='Records',hover_data=['Percent']), 'Selected category frequency')
    st.plotly_chart(fig,use_container_width=True,theme=None,key='eda_frequency')
    st.caption('Frequency bar chart: selected category record counts and percentages; look for common or rare categories.')
    measure=st.selectbox('Explore numerical distribution',MEASURES,format_func=lambda c:LABELS[c])
    valid=filtered[measure].dropna()
    if valid.empty:
        st.info('No valid values for the selected measure.')
    elif valid.nunique()<2:
        st.info(f'Constant value: {valid.iloc[0]}; a distribution chart would not add information.')
    else:
        # Pre-bin all observations, keeping the client payload small.
        import numpy as np
        counts,edges=np.histogram(valid,bins=35)
        bins=pd.DataFrame({LABELS[measure]:(edges[:-1]+edges[1:])/2,'Records':counts})
        fig=style(px.bar(bins,x=LABELS[measure],y='Records'), 'Selected numerical distribution (35 bins)')
        fig.update_traces(width=float(edges[1]-edges[0]))
        st.plotly_chart(fig,use_container_width=True,theme=None,key='eda_histogram')
        st.caption('Histogram: all valid selected records are binned to show distribution, spread and unusual values.')
    st.subheader('Missing and invalid values')
    st.write(f"Literal no-holiday entries: {local['literal_no_holiday']:,}; invalid nonmissing timestamps: {local['invalid_timestamps']:,}; missing or invalid timestamps: {local['missing_or_invalid_timestamps']:,}.")
    st.dataframe(pd.DataFrame.from_dict(local['invalid_numeric'],orient='index',columns=['Invalid numeric values']),use_container_width=True)
    st.write(f"Repeated timestamp excess: {local['repeated_timestamp_excess']:,}; timestamps with conflicting volume in selected rows: {local['conflicting_volume_timestamps']:,}. Globally conflicting timestamps remain excluded from hourly volume summaries.")
    st.dataframe(pd.DataFrame.from_dict(local['standardized_category_rows'],orient='index',columns=['Standardized rows']),use_container_width=True)
    st.subheader('IQR outlier review'); st.dataframe(outliers(filtered),use_container_width=True,hide_index=True)
    with st.expander('Full-source audit (not filtered)'):
        st.json(report)
        st.write('Original CSV is unchanged; source rows remain present. No record ID exists to check duplicate identifiers separately.')
    st.subheader('Distribution and correlation exploration'); show_charts('Statistical analysis')
elif section=='Key insights':
    st.header('Key Traffic Intelligence & Business Insights')
    st.caption('All findings are computed from the selected dataset. Category rankings require at least three observations; associations are not causal.')
    for i,statement in enumerate(insights(filtered,threshold),1):
        with st.container(border=True): st.markdown(f'**{i:02d}** · {statement}')
elif section=='Data explorer':
    st.header('Filtered data explorer')
    columns=st.multiselect('Columns to preview and export',filtered.columns.tolist(),default=['timestamp','traffic_volume','weather_main','temp_c','day_type','volume_band'])
    if not columns:
        st.info('Choose at least one column to preview or download.'); st.stop()
    sort=st.selectbox('Sort by',columns); ascending=st.checkbox('Ascending',value=True)
    shown=filtered[columns].sort_values(sort,ascending=ascending,na_position='last')
    st.caption(f'{len(shown):,} selected records; preview shows up to 1,000. Download contains all matching records and selected columns.')
    st.dataframe(shown.head(1000),use_container_width=True,hide_index=True)
    st.download_button('Download filtered CSV',export_csv(shown),'smartcity_filtered.csv','text/csv',type='primary')
