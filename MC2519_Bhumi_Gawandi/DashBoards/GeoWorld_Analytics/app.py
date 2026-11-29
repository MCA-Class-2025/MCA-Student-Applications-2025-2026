from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title='GeoWorld Insights', page_icon='🌍', layout='wide')
st.markdown('''<style>
.stApp {background:#edf2f6;color:#15283a}
.block-container {padding-top:1.4rem;max-width:1600px}
[data-testid="stMetric"] {background:white;border-radius:10px;padding:16px;border-left:4px solid #0d9488;box-shadow:0 2px 8px #0000000d}
[data-testid="stMetricValue"] {color:#12334a}
.hero {background:linear-gradient(100deg,#064e3b,#0284b5);color:white;padding:22px 26px;border-radius:12px;margin-bottom:20px}
.hero h1 {color:white;margin:0;font-size:30px}.hero p {margin:6px 0 0;color:#e0f2fe}
</style><div class="hero"><h1>🌍 GeoWorld Insights · Geospatial Dashboard</h1><p>Global development | Country-level geographical and statistical analytics | 1952–2007</p></div>''',unsafe_allow_html=True)
@st.cache_data
def load_data():
    return pd.read_csv(Path(__file__).parent/'gapminder.csv')
df=load_data()
labels={'lifeExp':'Life expectancy (years)','gdpPercap':'GDP per capita (USD)','pop':'Population'}
regions=sorted(df.continent.unique()); years=sorted(df.year.unique())
a,b,c,d=st.columns([1,2,2,1.5])
year=a.selectbox('Observation year',years,index=len(years)-1)
selected=b.multiselect('Continents',regions,default=regions)
metric_label=c.selectbox('Metric',list(labels.values()))
metric=next(k for k,v in labels.items() if v==metric_label)
rank=d.selectbox('Ranking',['Top 8','Bottom 8'])
options=sorted(df[df.continent.isin(selected)].country.unique())
countries=st.multiselect('Countries (empty = all selected continents)',options)
history=df[df.continent.isin(selected)]
if countries: history=history[history.country.isin(countries)]
snap=history[history.year==year].copy()
if snap.empty:
    st.warning('Choose at least one continent.');st.stop()
fmt=lambda x: f'{x:,.1f}' if metric!='pop' else f'{x:,.0f}'
hi=snap.loc[snap[metric].idxmax()];lo=snap.loc[snap[metric].idxmin()]
k=st.columns(6)
k[0].metric('Countries shown',snap.country.nunique())
k[1].metric('Continents',snap.continent.nunique())
k[2].metric('Average '+metric_label,fmt(snap[metric].mean()))
k[3].metric('Highest country',hi.country,fmt(hi[metric]),delta_color='off')
k[4].metric('Lowest country',lo.country,fmt(lo[metric]),delta_color='off')
k[5].metric('Population covered',f'{snap["pop"].sum()/1e6:,.1f} M')
colors=px.colors.qualitative.Safe

def show(fig, note, height=390):
    fig.update_layout(template='plotly_white',height=height,margin=dict(l=15,r=15,t=35,b=15),font=dict(family='Arial',size=12,color='#17324a'),paper_bgcolor='white',legend_title_text='')
    st.plotly_chart(fig,use_container_width=True)
    st.info(note)

st.subheader('Spatial overview')
a,b=st.columns([1.7,1])
with a:
    st.markdown('**1 · Interactive world map**')
    fig=px.choropleth(snap,locations='iso_alpha',color=metric,hover_name='country',hover_data=['continent','pop','lifeExp','gdpPercap'],color_continuous_scale='Viridis',labels=labels,projection='natural earth')
    show(fig,f'{hi.country} has the highest selected value ({fmt(hi[metric])}); {lo.country} has the lowest ({fmt(lo[metric])}). Blank countries are outside the selected data.')
with b:
    st.markdown('**2 · Country ranking**')
    ordered=(snap.nlargest(8,metric) if rank=='Top 8' else snap.nsmallest(8,metric)).sort_values(metric)
    show(px.bar(ordered,x=metric,y='country',orientation='h',color=metric,color_continuous_scale='Teal',labels={**labels,'country':'Country'}),f'The {rank.lower()} countries are ranked by {metric_label.lower()} for {year}.')
st.subheader('Regional patterns')
a,b,c=st.columns(3)
with a:
    st.markdown('**3 · Population share (donut)**')
    shares=snap.groupby('continent',as_index=False)['pop'].sum();top=shares.loc[shares['pop'].idxmax()]
    show(px.pie(shares,names='continent',values='pop',hole=.53,color_discrete_sequence=colors),f'{top.continent} accounts for {100*top["pop"]/shares["pop"].sum():.1f}% of the selected population.')
with b:
    st.markdown('**4 · Regional trend**')
    grouped=history.groupby(['year','continent'],as_index=False)[metric].agg('sum' if metric=='pop' else 'mean')
    show(px.line(grouped,x='year',y=metric,color='continent',markers=True,color_discrete_sequence=colors,labels=labels), 'Shows historical trends across all available years for selected countries. Population is summed; other metrics use unweighted country averages.')
with c:
    st.markdown('**5 · Geographical hierarchy**')
    show(px.sunburst(snap,path=['continent','country'],values='pop',color=metric,color_continuous_scale='Viridis',labels=labels),'Ring size represents population; color represents the selected metric. Parent colors are population-weighted. Click a segment to drill down.')
st.subheader('Statistical analysis')
a,b=st.columns(2)
with a:
    st.markdown('**6 · Regional distribution (box plot)**')
    show(px.box(snap,x='continent',y=metric,color='continent',points='outliers',color_discrete_sequence=colors,labels=labels),'Boxes show the median and middle 50% of country values. Points beyond whiskers flag possible outliers, not necessarily errors.')
with b:
    st.markdown('**7 · Income vs life expectancy (bubble)**')
    r=snap.gdpPercap.corr(snap.lifeExp)
    show(px.scatter(snap,x='gdpPercap',y='lifeExp',size='pop',color='continent',hover_name='country',log_x=True,size_max=48,color_discrete_sequence=colors,labels=labels),f'Pearson correlation: {r:.2f}. Bubble area represents population. Income uses a logarithmic axis; correlation does not imply causation.' if pd.notna(r) else 'Not enough variation for a correlation estimate.')
st.markdown('**8 · Correlation heatmap**')
corr=snap[list(labels)].rename(columns=labels).corr()
fig=go.Figure(go.Heatmap(z=corr.values,x=corr.columns,y=corr.index,zmin=-1,zmax=1,colorscale='RdBu',reversescale=True,hovertemplate='%{x} / %{y}: %{z:.2f}<extra></extra>'))
for i,row in enumerate(corr.values):
    for j,v in enumerate(row):
        fig.add_annotation(x=corr.columns[j],y=corr.index[i],text=f'{v:.2f}' if pd.notna(v) else 'N/A',showarrow=False,font=dict(color='white' if pd.notna(v) and abs(v)>.65 else '#15283a'))
show(fig,'Pearson coefficients range from −1 to +1. Values near zero suggest weak linear association; undefined correlations are marked N/A.',360)
with st.expander('Dataset and descriptive statistics'):
    st.write(f'{len(df):,} original records · {df.country.nunique()} countries · {df.isna().sum().sum()} missing cells · {df.duplicated().sum()} duplicate rows')
    st.dataframe(snap[list(labels)].describe(),use_container_width=True)
    st.dataframe(snap,use_container_width=True)
    st.download_button('Download filtered CSV',snap.to_csv(index=False),'filtered_gapminder.csv','text/csv')
st.caption('Source: Gapminder historical country-year data bundled with Plotly Express. Country-level boundaries use ISO codes. Not current estimates. Averages are unweighted unless otherwise specified.')
