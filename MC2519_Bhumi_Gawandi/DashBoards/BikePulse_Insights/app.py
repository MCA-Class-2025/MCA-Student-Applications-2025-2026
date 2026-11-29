from pathlib import Path
import io, zipfile, urllib.request
import pandas as pd
import plotly.express as px
import streamlit as st
st.set_page_config(page_title='BikePulse Insights',layout='wide')
st.markdown('''<style>.stApp{background:#eef3f7;color:#172b4d} [data-testid="stMetric"]{background:white;border-radius:10px;padding:14px;border-left:4px solid #0d9488} </style><div style="background:linear-gradient(100deg,#065f46,#0891b2);padding:24px;border-radius:12px;color:white"><h1 style="color:white;margin:0">BikePulse Insights</h1>Bike sharing demand · Time-series analytics · Weather and seasonality</div>''',unsafe_allow_html=True)
@st.cache_data
def load():
    p=Path(__file__).parent/'data'/'hour.csv'
    if not p.exists():
        with urllib.request.urlopen('https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip',timeout=90) as r: raw=r.read()
        with zipfile.ZipFile(io.BytesIO(raw)) as z: p.parent.mkdir(exist_ok=True); p.write_bytes(z.read('hour.csv'))
    d=pd.read_csv(p)
    d['date']=pd.to_datetime(d.dteday)
    d['timestamp']=d.date+pd.to_timedelta(d.hr,unit='h')
    d['season_name']=d.season.map({1:'Winter',2:'Spring',3:'Summer',4:'Fall'})
    d['weather']=d.weathersit.map({1:'Clear / partly cloudy',2:'Mist / cloudy',3:'Light precipitation',4:'Severe precipitation'})
    d['weekday_name']=d.date.dt.day_name()
    return d.sort_values('timestamp')
try: raw=load()
except Exception as e:
    st.error(f'Dataset could not load: {e}. Download the UCI ZIP and extract hour.csv into data/.'); st.stop()
a,b,c,d=st.columns(4)
period=a.date_input('Date range',(raw.date.min().date(),raw.date.max().date()),min_value=raw.date.min().date(),max_value=raw.date.max().date())
if len(period)!=2: st.stop()
start,end=period
seasons=b.multiselect('Season',list(raw.season_name.unique()),default=list(raw.season_name.unique()))
weather=c.multiselect('Weather',list(raw.weather.unique()),default=list(raw.weather.unique()))
window=d.selectbox('Rolling average (days)',[7,14,30])
x=raw[raw.date.between(pd.Timestamp(start),pd.Timestamp(end)) & raw.season_name.isin(seasons)&raw.weather.isin(weather)].copy()
if x.empty: st.warning('No observations match the filters.'); st.stop()
daily=x.groupby('date').cnt.sum().rename('Rentals').to_frame().asfreq('D'); daily['Rolling average']=daily.Rentals.rolling(window,min_periods=1).mean()
peak=x.groupby('hr').cnt.mean().idxmax()
for col,(label,value) in zip(st.columns(6),[('Total rentals',f'{x.cnt.sum():,}'),('Mean hourly demand',f'{x.cnt.mean():.1f}'),('Peak recorded hour',f'{x.cnt.max():,}'),('Registered share',f'{100*x.registered.sum()/x.cnt.sum():.1f}%'),('Peak average hour',f'{peak:02d}:00'),('Observed days',x.date.nunique())]): col.metric(label,value)
def show(col,fig,note):
    fig.update_layout(template='plotly_white',height=390,margin=dict(l=35,r=25,t=60,b=40),font=dict(color='#172b4d'))
    col.plotly_chart(fig,use_container_width=True); col.info(note)
st.subheader('Demand trends')
show(st,px.line(daily,y=['Rentals','Rolling average'],title='1 · Daily rentals and rolling average'),f'Highest observed daily total: {daily.Rentals.max():,.0f} on {daily.Rentals.idxmax():%d %b %Y}. Missing dates remain gaps; filtered daily totals may represent partial days.')
a,b=st.columns(2)
m=x.groupby(x.date.dt.to_period('M'))[['casual','registered']].sum(); m.index=m.index.astype(str)
show(a,px.bar(m,title='2 · Monthly rentals by user type',color_discrete_sequence=['#f59e0b','#0891b2']),f'Highest observed monthly total: {m.sum(axis=1).idxmax()}, with {m.sum(axis=1).max():,} rentals.')
s=x[['casual','registered']].sum().rename_axis('User type').reset_index(name='Rentals')
show(b,px.pie(s,names='User type',values='Rentals',hole=.48,title='3 · User composition'),f'Registered users account for {100*x.registered.sum()/x.cnt.sum():.1f}% of recorded rentals.')
st.subheader('Seasonality and distribution')
a,b=st.columns(2)
heat=x.pivot_table(index='weekday_name',columns='hr',values='cnt',aggfunc='mean').reindex(['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'])
show(a,px.imshow(heat,aspect='auto',color_continuous_scale='Viridis',labels=dict(x='Hour',y='Weekday',color='Mean rentals'),title='4 · Weekday-hour demand heatmap'),f'Across selected observations, {peak:02d}:00 has the highest average hourly demand. Blank cells indicate absent observations.')
show(b,px.box(x,x='season_name',y='cnt',color='season_name',title='5 · Seasonal rental distribution'),f'Overall hourly median: {x.cnt.median():.0f}; IQR: {x.cnt.quantile(.75)-x.cnt.quantile(.25):.0f}. Boxes show seasonal medians and variability.')
a,b=st.columns(2)
show(a,px.scatter(x,x='temp',y='cnt',color='season_name',opacity=.45,title='6 · Normalized temperature vs rentals'),f'Pearson correlation: {x.temp.corr(x.cnt):.3f}. Association does not establish causation.')
show(b,px.histogram(x,x='cnt',nbins=35,title='7 · Hourly demand frequency',color_discrete_sequence=['#0d9488']),f'Mean: {x.cnt.mean():.1f}; median: {x.cnt.median():.1f}; standard deviation: {x.cnt.std():.1f} rentals per observed hour.')
st.subheader('Weather and cumulative demand')
a,b=st.columns(2)
co=x[['temp','atemp','hum','windspeed','cnt']].corr()
show(a,px.imshow(co,text_auto='.2f',zmin=-1,zmax=1,color_continuous_scale='RdBu_r',title='8 · Weather correlation matrix'),'Pearson coefficients measure linear association; missing coefficients indicate insufficient variation or observations.')
show(b,px.area(daily.Rentals.dropna().cumsum(),title='9 · Cumulative observed rentals',color_discrete_sequence=['#0891b2']),f'Total recorded rentals in selection: {x.cnt.sum():,}. The cumulative series counts observed rentals only.')
show(st,px.violin(x,x='weather',y='cnt',color='weather',box=True,title='10 · Demand by weather condition'),f'Highest mean hourly demand among selected weather categories: {x.groupby("weather").cnt.mean().idxmax()}. Weather groups may differ in sample size.')
with st.expander('Descriptive statistics and data quality'):
    st.write(x[['cnt','casual','registered','temp','hum','windspeed']].describe().T)
    st.write({'Source rows':len(raw),'Missing source cells':int(raw.isna().sum().sum()),'Duplicate timestamps':int(raw.timestamp.duplicated().sum()),'Selected rows':len(x)})
    st.dataframe(x.head(100),use_container_width=True)
st.download_button('Download filtered dataset',x.to_csv(index=False),'bike_filtered.csv','text/csv')
st.caption('Source: UCI Bike Sharing Dataset, Hadi Fanaee-T. Historical observations, 2011–2012. Not live data.')
