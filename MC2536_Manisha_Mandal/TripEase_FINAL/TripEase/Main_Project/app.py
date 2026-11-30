import os, json
from datetime import date, timedelta
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st


from config import settings
from core.data import load_dataset, fuse_dataset, export_dataframe
from core.planner import TripInputs, build_plan
from core.analytics import summary_stats, category_distribution, correlation_analysis, weather_trend
from core.actions import apply_action
from services import OpenWeatherService, OpenTripMapService, GeoapifyService, FrankfurterService, TicketmasterService
from rag import build_provider, FusedDatasetRAG, TravelAgent

st.set_page_config(page_title='TripEase', page_icon='✈️', layout='wide')

# ---------------------------------------------------------------------------
# Design system: purple → pink gradient theme, rounded cards, pill badges.
# Mirrors the TripEase reference mockups (gradient hero, score ring, donut
# budget chart, timeline itinerary) while staying inside what Streamlit can
# render natively (no native mobile chrome/bottom-nav is possible here).
# ---------------------------------------------------------------------------
PRIMARY = '#6C5CE7'
PRIMARY_DARK = '#5849c2'
ACCENT = '#FD79A8'
GOOD = '#00B894'
WARN = '#FDCB6E'
BAD = '#FF7675'
INK = '#2D3436'

st.markdown(f'''<style>
:root {{
  --primary:{PRIMARY}; --primary-dark:{PRIMARY_DARK}; --accent:{ACCENT};
  --good:{GOOD}; --warn:{WARN}; --bad:{BAD}; --ink:{INK};
}}
.block-container{{padding-top:1.1rem; padding-bottom:2.5rem; max-width:1400px}}

/* Hero header */
.te-hero{{
  background:linear-gradient(135deg,var(--primary) 0%,var(--accent) 100%);
  border-radius:22px; padding:1.6rem 1.9rem; color:white; margin-bottom:1.1rem;
  box-shadow:0 10px 30px rgba(108,92,231,.28);
}}
.te-hero h1{{margin:0; font-size:1.7rem; font-weight:800}}
.te-hero p{{margin:.25rem 0 0 0; opacity:.92; font-size:.95rem}}

/* Generic card */
.card{{
  padding:1.15rem 1.25rem; border:1px solid rgba(108,92,231,.12); border-radius:18px;
  background:white; margin-bottom:.85rem; box-shadow:0 2px 14px rgba(45,52,54,.05);
}}
[data-testid="stAppViewContainer"] .card{{background:var(--card-bg,white)}}
@media (prefers-color-scheme: dark){{
  .card{{background:rgba(255,255,255,.04); border-color:rgba(255,255,255,.08)}}
}}

.te-title{{font-weight:800; font-size:1.02rem; margin-bottom:.5rem; color:var(--primary)}}
.small{{font-size:.86rem; opacity:.72}}

/* Pill badges */
.pill{{display:inline-block; padding:.28rem .7rem; border-radius:999px; background:rgba(108,92,231,.12);
  color:var(--primary-dark); margin:0 .3rem .3rem 0; font-size:.82rem; font-weight:600}}
.pill.good{{background:rgba(0,184,148,.14); color:#00926f}}
.pill.warn{{background:rgba(253,203,110,.22); color:#a5720a}}
.pill.bad{{background:rgba(255,118,117,.16); color:#c23a38}}

/* Metric chip grid (Trip Overview style: Budget Used / Safety / Walking / Weather) */
.chip-row{{display:flex; gap:.7rem; flex-wrap:wrap; margin-bottom:.85rem}}
.chip{{flex:1; min-width:120px; background:white; border-radius:16px; padding:.85rem 1rem;
  border:1px solid rgba(108,92,231,.10); box-shadow:0 2px 10px rgba(45,52,54,.04); text-align:center}}
@media (prefers-color-scheme: dark){{.chip{{background:rgba(255,255,255,.04); border-color:rgba(255,255,255,.08)}}}}
.chip .v{{font-size:1.35rem; font-weight:800; color:var(--ink)}}
.chip .l{{font-size:.76rem; opacity:.65; margin-top:.15rem}}

/* Timeline itinerary (left rail like the reference Day-by-Day screen) */
.day{{border-left:4px solid var(--primary); padding:.15rem 0 .15rem 1.1rem; position:relative}}
.timeline-item{{position:relative; padding:.55rem 0 .55rem 1.3rem; border-left:3px solid rgba(108,92,231,.25); margin-left:.15rem}}
.timeline-item:last-child{{border-left-color:transparent}}
.timeline-item::before{{content:''; position:absolute; left:-7px; top:.65rem; width:11px; height:11px; border-radius:50%;
  background:var(--primary); box-shadow:0 0 0 4px rgba(108,92,231,.15)}}
.timeline-item .time{{font-size:.78rem; font-weight:700; color:var(--primary-dark)}}
.timeline-item .title{{font-weight:700; font-size:.98rem; margin-top:.1rem}}
.timeline-item .meta{{font-size:.82rem; opacity:.7}}

/* Buttons */
.stButton>button, .stFormSubmitButton>button, .stDownloadButton>button{{
  background:linear-gradient(135deg,var(--primary) 0%, var(--primary-dark) 100%); color:white; border:none;
  border-radius:12px; font-weight:700; padding:.55rem 1.1rem;
}}
.stButton>button:hover, .stFormSubmitButton>button:hover, .stDownloadButton>button:hover{{opacity:.92; color:white}}

/* Sidebar nav radio -> look like a nav list */
section[data-testid="stSidebar"] .stRadio > label{{font-weight:700}}
section[data-testid="stSidebar"] div[role="radiogroup"] label{{
  border-radius:10px; padding:.15rem .35rem;
}}
</style>''', unsafe_allow_html=True)

def gauge_chart(score, title='Trip Score', band_label='Excellent'):
    """Circular score gauge matching the reference Trip Overview ring."""
    color = GOOD if score>=80 else (WARN if score>=55 else BAD)
    fig = go.Figure(go.Indicator(
        mode='gauge+number', value=score,
        number={'suffix':'/100','font':{'size':30,'color':INK}},
        gauge={'axis':{'range':[0,100],'visible':False},
               'bar':{'color':color,'thickness':.28},
               'bgcolor':'rgba(108,92,231,.08)',
               'borderwidth':0,
               'shape':'angular'}))
    fig.update_layout(height=170, margin=dict(l=10,r=10,t=10,b=10),
                       paper_bgcolor='rgba(0,0,0,0)')
    return fig

def donut_chart(labels, values, colors=None):
    fig = go.Figure(go.Pie(labels=labels, values=values, hole=.62,
                            marker=dict(colors=colors) if colors else None,
                            textinfo='percent'))
    fig.update_layout(height=290, margin=dict(l=10,r=10,t=10,b=10),
                       showlegend=True, legend=dict(orientation='v'),
                       paper_bgcolor='rgba(0,0,0,0)')
    return fig

def chip(value, label):
    return f'<div class="chip"><div class="v">{value}</div><div class="l">{label}</div></div>'

@st.cache_data(show_spinner=False)
def cached_base_dataset(path): return load_dataset(path)

@st.cache_resource(show_spinner=False)
def api_clients():
    return {
        'weather':OpenWeatherService(settings.openweather_api_key,settings.request_timeout),
        'opentripmap':OpenTripMapService(settings.opentripmap_api_key,settings.request_timeout),
        'geoapify':GeoapifyService(settings.geoapify_api_key,settings.request_timeout),
        'frankfurter':FrankfurterService(settings.request_timeout),
        'ticketmaster':TicketmasterService(settings.ticketmaster_api_key,settings.request_timeout)
    }

def enrich_api(df, destination, country, currency, lat, lon):
    if df is None or df.empty: return pd.DataFrame()
    x=df.copy()
    for c,v in {'destination':destination,'country':country,'currency':currency,'lat':lat,'lon':lon}.items():
        if c not in x: x[c]=v
        x[c]=x[c].fillna(v)
        if c in ['destination','country','currency']: x[c]=x[c].replace('',v)
    return x

def destination_geo(base, destination, clients):
    # Geocoding failures should not prevent fallback to the bundled dataset.
    try:
        g=clients['geoapify'].geocode(destination)
        if g and pd.notna(g.get('lat')) and pd.notna(g.get('lon')):
            return float(g['lat']),float(g['lon']),g.get('country',''),g.get('country_code','').upper()
    except Exception as e:
        st.session_state.setdefault('api_errors', {})['Geoapify Geocoding']=str(e)
    try:
        g=clients['opentripmap'].geoname(destination)
        if g and pd.notna(g.get('lat')) and pd.notna(g.get('lon')):
            return float(g['lat']),float(g['lon']),g.get('country',''),g.get('country','')
    except Exception as e:
        st.session_state.setdefault('api_errors', {})['OpenTripMap Geocoding']=str(e)
    match=base[base.destination.str.lower().eq(destination.lower())]
    if not match.empty:
        r=match.iloc[0]
        if pd.notna(r.get('lat')) and pd.notna(r.get('lon')):
            return float(r.lat),float(r.lon),r.country,r.currency
    return None

def build_currency_code(country_or_currency):
    known={'India':'INR','United States':'USD','USA':'USD','United Kingdom':'GBP','UK':'GBP','France':'EUR','Germany':'EUR','Italy':'EUR','Spain':'EUR','Japan':'JPY','Singapore':'SGD','Australia':'AUD','Canada':'CAD'}
    return known.get(country_or_currency, country_or_currency if len(str(country_or_currency))==3 else 'EUR')

def fetch_trip_data(inputs, base, clients):
    geo=destination_geo(base,inputs.destination,clients)
    if not geo: raise ValueError('Destination could not be geocoded. Add Geoapify/OpenTripMap API credentials or use a destination represented in the placeholder dataset.')
    lat,lon,country,country_code=geo
    currency=inputs.currency or build_currency_code(country)
    frames=[]; weather=pd.DataFrame(); events=pd.DataFrame(); route=None
    try:
        weather=clients['weather'].forecast(lat,lon,inputs.start_date,inputs.end_date)
        if not weather.empty:
            weather=weather.assign(destination=inputs.destination,country=country,currency=currency,lat=lat,lon=lon,item_type='weather')
            weather['item_id']=weather['date'].astype(str).map(lambda d:'WEATHER-'+d); weather['name']='Daily weather'; weather['category']='weather'; weather['subcategory']='forecast'; weather['rating']=0.0; weather['price_per_person']=0.0; weather['price_unit']='free'; weather['avg_duration_hours']=0.0; weather['tags']=weather['weather']; weather['address']=''; weather['source']='OpenWeatherMap'; frames.append(weather)
    except Exception as e: st.session_state['api_errors']['OpenWeatherMap']=str(e)
    try:
        kind_map={'nature':'natural','historical':'historic','culture':'cultural','museum':'museums','architecture':'architecture','art':'art','wildlife':'natural','shopping':'shops','nightlife':'adult'}
        kinds=','.join(kind_map.get(x.lower(),x.lower()) for x in inputs.interests) if inputs.interests else 'interesting_places'
        poi=clients['opentripmap'].attractions(lat,lon,kinds=kinds)
        frames.append(enrich_api(poi,inputs.destination,country,currency,lat,lon))
    except Exception as e: st.session_state['api_errors']['OpenTripMap']=str(e)
    try:
        places=clients['geoapify'].places(lat,lon,'accommodation.hotel,catering.restaurant,commercial.shopping_mall,entertainment',limit=60)
        frames.append(enrich_api(places,inputs.destination,country,currency,lat,lon))
    except Exception as e: st.session_state['api_errors']['Geoapify Places']=str(e)
    try:
        events=clients['ticketmaster'].events(lat,lon,inputs.start_date,inputs.end_date)
        frames.append(enrich_api(events,inputs.destination,country,currency,lat,lon))
    except Exception as e: st.session_state['api_errors']['Ticketmaster']=str(e)
    return lat,lon,country,currency,frames,weather,events,route

def ensure_state():
    st.session_state.setdefault('plan',None); st.session_state.setdefault('fused',None); st.session_state.setdefault('weather',pd.DataFrame()); st.session_state.setdefault('events',pd.DataFrame()); st.session_state.setdefault('inputs',None); st.session_state.setdefault('api_errors',{}); st.session_state.setdefault('messages',[]); st.session_state.setdefault('compare_plans',[]); st.session_state.setdefault('fx_rate',1.0)

ensure_state()
base=cached_base_dataset(settings.dataset_path)
clients=api_clients()

NAV_ICONS={'Home':'🏠','Enter Trip Details':'📝','Personalized Dashboard':'📊','Day-by-Day Itinerary':'🗓️',
           'Map / Routes':'🗺️','Hotels':'🏨','Transport':'🚌','Restaurants / Activities':'🍽️','Budget':'💰',
           'Data Science & Analytics':'📈','Compare Plans':'⚖️','AI Travel Assistant':'🤖'}

with st.sidebar:
    st.markdown('<div style="font-weight:800;font-size:1.3rem;color:#6C5CE7">✈️ TripEase</div><div class="small">Plan smart. Travel easy.</div>',unsafe_allow_html=True)
    st.divider()
    nav_labels=list(NAV_ICONS.keys())
    page=st.radio('Navigate', nav_labels, format_func=lambda p: f'{NAV_ICONS[p]}  {p}', label_visibility='collapsed')
    st.divider(); st.caption(f'Dataset: `{settings.dataset_path}`'); st.caption(f'Rows loaded: {len(base):,}')
    configured=sum(bool(x) for x in [settings.openweather_api_key,settings.opentripmap_api_key,settings.geoapify_api_key,settings.ticketmaster_api_key,settings.gemini_api_key])
    st.metric('API credentials configured',f'{configured}/5')
    if st.button('Clear current trip'):
        for k in ['plan','fused','weather','events','inputs','messages']: st.session_state[k]=None if k in ['plan','fused','inputs'] else [] if k=='messages' else pd.DataFrame()
        st.rerun()

st.markdown('<div class="te-hero"><h1>✈️ TripEase</h1><p>AI travel intelligence — live APIs + your dataset, fused and scored into one trip plan.</p></div>',unsafe_allow_html=True)

if page=='Home':
    st.markdown(f'<div class="chip-row">{chip(f"{len(base):,}","Dataset rows")}{chip("5","API adapters")}{chip(settings.gemini_model.replace("gemini-",""),"LLM")}{chip(f"{configured}/5","APIs configured")}</div>',unsafe_allow_html=True)
    st.markdown('<div class="card"><div class="te-title">Pipeline</div>Trip inputs → geocoding → 5 API adapters → Pandas cleaning/fusion → recommendation scoring → itinerary + analytics → grounded LangGraph/RAG assistant.</div>',unsafe_allow_html=True)
    st.info('The bundled CSV is intentionally small and synthetic. It is a schema-matching stand-in, not a final destination database — see the README for real datasets to swap in.')
    st.write('### API status')
    status=pd.DataFrame({'API':['OpenWeatherMap','OpenTripMap','Geoapify Places','Frankfurter','Ticketmaster','Gemini'], 'Configured':[bool(settings.openweather_api_key),bool(settings.opentripmap_api_key),bool(settings.geoapify_api_key),True,bool(settings.ticketmaster_api_key),bool(settings.gemini_api_key)]})
    cols=st.columns(3)
    for idx,row in status.iterrows():
        badge='good' if row.Configured else 'bad'
        label='Ready' if row.Configured else 'Missing key'
        cols[idx%3].markdown(f'<div class="chip"><div class="v">{"✅" if row.Configured else "⚠️"}</div><div class="l">{row.API}</div><span class="pill {badge}">{label}</span></div>',unsafe_allow_html=True)

elif page=='Enter Trip Details':
    st.subheader('Enter Trip Details')
    with st.form('trip_form'):
        origin=st.text_input('Traveling from (origin city)',value='Pune')
        destination=st.text_input('Destination',value='Mumbai')
        today = date.today()
        max_trip_date = today + timedelta(days=3650)

        c1, c2 = st.columns(2)

        start = c1.date_input(
            'Start date',
            value=today + timedelta(days=1),
            min_value=today,
            max_value=max_trip_date,
            key='tripease_start_date'
        )

        end_default = min(
            max(start + timedelta(days=3), today + timedelta(days=4)),
            max_trip_date
        )

        end = c2.date_input(
            'End date',
            value=end_default,
            min_value=start,
            max_value=max_trip_date,
            key='tripease_end_date'
        )
        tc1,tc2=st.columns(2); female_travelers=tc1.number_input('Female',0,20,1); male_travelers=tc2.number_input('Male',0,20,1)
        c4,c5=st.columns(2); budget=c4.number_input('Total budget',0.0,10_000_000.0,50000.0,step=1000.0); currency=c5.text_input('Budget currency (ISO)',value='INR').upper()
        interests=st.multiselect('Interests',['nature','historical','culture','museum','food','shopping','nightlife','architecture','art','wildlife','family','photography'],default=['historical','food'])
        priorities=st.multiselect('Priorities',['budget','rating','variety','less busy'],default=['budget','rating'])
        submitted=st.form_submit_button('Generate Trip Plan',type='primary')
    if submitted:
        if end<start: st.error('End date must be on or after start date.')
        else:
            travelers=max(int(female_travelers)+int(male_travelers),1)
            planner_mod=__import__('core.planner',fromlist=['TripInputs','recommend_transport'])
            inputs=planner_mod.TripInputs(destination,start,end,travelers,float(budget),currency,interests,priorities,origin=origin,female_travelers=int(female_travelers),male_travelers=int(male_travelers))
            st.session_state['api_errors']={}
            with st.spinner('Fetching live data, fusing records and building your plan...'):
                try:
                    lat,lon,country,actual_currency,frames,weather,events,_=fetch_trip_data(inputs,base,clients)
                    if actual_currency and currency!=actual_currency and not base[base.destination.str.lower().eq(destination.lower())].empty: pass
                    fused=fuse_dataset(base,frames)
                    # Keep the current destination as the active analytical slice, while preserving all fused records for export/RAG.
                    fused['active_destination']=fused.destination.str.lower().eq(destination.lower())
                    st.session_state.update({'inputs':inputs,'fused':fused,'weather':weather,'events':events})
                    plan=build_plan(fused[fused.active_destination],inputs,weather,events)
                    # Frankfurter is used for the display/budget currency when the dataset currency differs.
                    destination_currency=next((str(x) for x in fused.loc[fused.active_destination,'currency'].dropna().tolist() if len(str(x))==3), currency)
                    try:
                        fx=clients['frankfurter'].rate(destination_currency,currency)
                    except Exception as e:
                        fx=1.0
                        st.session_state['api_errors']['Frankfurter']=str(e)
                    st.session_state['fx_rate']=fx
                    for k in plan['costs']:
                        plan['costs'][k]=float(plan['costs'][k])*fx
                    if plan.get('hotel'):
                        plan['hotel']['display_price']=float(plan['hotel'].get('price_per_person',0))*fx
                    plan['fx_rate']=fx; plan['source_currency']=destination_currency
                    plan['within_budget']=plan['costs']['total']<=inputs.budget
                    st.session_state['plan']=plan
                    st.session_state['transport_rec']=planner_mod.recommend_transport(origin,destination,travelers,settings.gemini_api_key,settings.gemini_model)
                    st.session_state['compare_plans'].append({'label':f'{destination} | {start} → {end}','plan':plan.copy()})
                    st.success(f'Plan generated for {destination}.')
                    st.rerun()
                except Exception as e: st.error(str(e))

elif page=='Personalized Dashboard':
    if not st.session_state.plan: st.warning('Generate a trip first.'); st.stop()
    p=st.session_state.plan; i=st.session_state.inputs; c=p['costs']
    days=len(p['itinerary'])
    all_ratings=[a.get('rating',None) for day in p['itinerary'] for a in day['activities']]
    all_ratings=[r for r in all_ratings if r] or ([p['hotel']['rating']] if p.get('hotel') else [4.0])
    avg_rating=sum(all_ratings)/len(all_ratings) if all_ratings else 4.0
    budget_used_pct=min(200,(c['total']/i.budget*100) if i.budget else 100)
    budget_score=max(0,100-max(0,budget_used_pct-100)*2) if budget_used_pct<=100 else max(0,100-(budget_used_pct-100)*2)
    trip_score=round(max(0,min(100, budget_score*0.4 + (avg_rating/5*100)*0.45 + (15 if p['within_budget'] else 5))))
    band='Excellent' if trip_score>=80 else ('Good' if trip_score>=60 else 'Needs review')

    st.markdown(f"<div class='card'><div class='te-title'>{i.origin+' → ' if i.origin else ''}{i.destination} · {days} Day{'s' if days!=1 else ''} / {max(0,days-1)} Night{'s' if days!=2 else ''}</div>{i.start_date} → {i.end_date} · {i.travelers} traveler(s) ({i.female_travelers}F / {i.male_travelers}M)</div>",unsafe_allow_html=True)

    g1,g2=st.columns([1,2])
    with g1:
        st.markdown(f"<div class='card' style='text-align:center'><div class='te-title'>Trip Score</div>",unsafe_allow_html=True)
        st.plotly_chart(gauge_chart(trip_score,band_label=band),use_container_width=True,config={'displayModeBar':False})
        st.markdown(f"<div class='pill {'good' if trip_score>=80 else ('warn' if trip_score>=60 else 'bad')}'>{band}</div></div>",unsafe_allow_html=True)
    with g2:
        st.markdown(f"<div class='chip-row'>{chip(f'{budget_used_pct:.0f}%','Budget used')}{chip(f'{avg_rating:.1f}★','Avg. rating')}{chip(days,'Days')}{chip(i.travelers,'Travelers')}</div>",unsafe_allow_html=True)
        st.markdown(f"<div class='card'><div class='te-title'>Quick summary</div>A {days}-day trip to <b>{i.destination}</b> for {i.travelers} traveler(s), estimated at <b>{c['total']:,.0f} {i.currency}</b> "
                     f"({'within' if p['within_budget'] else 'over'} your {i.budget:,.0f} {i.currency} budget). Preferences: {', '.join(i.interests) or 'general travel'} · Priorities: {', '.join(i.priorities) or 'balanced'}.</div>",unsafe_allow_html=True)
        if p.get('hotel'):
            st.markdown(f"<div class='card'>🏨 <b>Stay:</b> {p['hotel']['name']} — {p['hotel']['price_per_person']:,.0f} {i.currency}/night · rating {p['hotel']['rating']:.1f} <span class='pill'>{p['hotel'].get('subcategory','') or 'hotel'}</span></div>",unsafe_allow_html=True)

    st.write('### Weather')
    if not st.session_state.weather.empty:
        wcols=st.columns(min(5,len(st.session_state.weather)))
        for idx,(_,row) in enumerate(st.session_state.weather.iterrows()):
            if idx>=len(wcols): break
            emoji='🌧️' if row.get('rain_mm',0) and row['rain_mm']>0 else ('⛅' if 'cloud' in str(row.get('weather','')).lower() else '☀️')
            wcols[idx].markdown(f"<div class='chip'><div class='l'>{row['date']}</div><div class='v'>{emoji} {row['temperature_c']:.0f}°</div><div class='l'>{row.get('weather','')}</div></div>",unsafe_allow_html=True)
    else: st.info('No forecast rows returned. Check the OpenWeatherMap key and forecast horizon.')

elif page=='Day-by-Day Itinerary':
    if not st.session_state.plan: st.warning('Generate a trip first.'); st.stop()
    st.subheader('Day-by-Day Itinerary')
    itin=st.session_state.plan['itinerary']; cur=st.session_state.inputs.currency
    tabs=st.tabs([f"Day {d['day']}" for d in itin])
    for tab, day in zip(tabs, itin):
        with tab:
            st.markdown(f"<div class='card'><div class='te-title'>Day {day['day']} · {day['date']}</div>",unsafe_allow_html=True)
            if not day['activities']: st.write('No activities scheduled.')
            for a in day['activities']:
                st.markdown(f"""<div class='timeline-item'>
                    <div class='time'>{a['duration_hours']:.1f}h</div>
                    <div class='title'>{a['name']} <span class='pill'>{a['category']}</span></div>
                    <div class='meta'>{a['cost']:,.0f} {cur} · {a['why']}</div>
                </div>""",unsafe_allow_html=True)
            if day.get('restaurant'):
                r=day['restaurant']
                st.markdown(f"""<div class='timeline-item'>
                    <div class='time'>🍽️ Meal</div>
                    <div class='title'>{r['name']}</div>
                    <div class='meta'>{r['cost']:,.0f} {cur} · {r['why']}</div>
                </div>""",unsafe_allow_html=True)
            st.markdown('</div>',unsafe_allow_html=True)

elif page=='Map / Routes':
    if not st.session_state.plan: st.warning('Generate a trip first.'); st.stop()
    st.subheader('Map / Routes')
    rows=[]
    for day in st.session_state.plan['itinerary']:
        for a in day['activities']:
            if a['lat'] and a['lon']: rows.append({'lat':a['lat'],'lon':a['lon'],'day':day['day'],'name':a['name']})
    if rows:
        mapdf=pd.DataFrame(rows); st.map(mapdf[['lat','lon']],zoom=11)
        st.dataframe(mapdf,use_container_width=True,hide_index=True)
        if settings.geoapify_api_key and len(rows)>=2:
            try:
                route=clients['geoapify'].route([(r['lat'],r['lon']) for r in rows[:8]],mode='drive')
                st.json(route)
            except Exception as e: st.warning(f'Geoapify route call failed: {e}')
        else: st.caption('Add GEOAPIFY_API_KEY to request a live road route; the map still works from fused coordinates.')
    else: st.info('No coordinates available for the current recommendations.')

elif page=='Hotels':
    if not st.session_state.plan: st.warning('Generate a trip first.'); st.stop()
    st.subheader('Hotels')
    i=st.session_state.inputs; hotels=st.session_state.fused[(st.session_state.fused.destination.str.lower()==i.destination.lower()) & st.session_state.fused.item_type.eq('hotel')].copy()
    st.dataframe(hotels[['name','subcategory','rating','price_per_person','price_unit','address','source']].sort_values('rating',ascending=False),use_container_width=True,hide_index=True)

elif page=='Transport':
    if not st.session_state.plan: st.warning('Generate a trip first.'); st.stop()
    st.subheader('Transport')
    tr=st.session_state.get('transport_rec') or {}
    if tr.get('mode'):
        st.markdown(f"<div class='card'><div class='te-title'>🚆 Travel by {tr['mode']}</div>{tr.get('duration','')} · ~{tr.get('est_cost_per_person','')}/person<div class='small' style='margin-top:.4rem'>{tr.get('reason','')}</div></div>",unsafe_allow_html=True)
        st.caption('⚠️ Estimate from general travel knowledge — not a live fare/booking lookup.')
    else:
        st.info('Add an origin city (and GEMINI_API_KEY) when generating a trip to get a transport recommendation.')
    i=st.session_state.inputs; f=st.session_state.fused[st.session_state.fused.destination.str.lower().eq(i.destination.lower())]
    transport=f[f.tags.str.contains('transport|bus|metro|train',case=False,na=False)]
    if transport.empty:
        st.write('Transport estimate is derived from traveler count and trip duration because the fixed API set does not provide ticket-fare inventory.')
    else: st.dataframe(transport[['name','category','subcategory','rating','address','source']],use_container_width=True,hide_index=True)
    st.metric('Current estimated transport',f"{st.session_state.plan['costs']['transport']:,.0f} {i.currency}")

elif page=='Restaurants / Activities':
    if not st.session_state.plan: st.warning('Generate a trip first.'); st.stop()
    i=st.session_state.inputs; st.subheader('Restaurants / Activities')
    f=st.session_state.fused[st.session_state.fused.destination.str.lower().eq(i.destination.lower())]
    st.write('### Restaurants'); st.dataframe(f[f.item_type.eq('restaurant')][['name','subcategory','rating','price_per_person','address','source']].sort_values('rating',ascending=False),use_container_width=True,hide_index=True)
    st.write('### Attractions / events'); st.dataframe(f[f.item_type.isin(['attraction','event'])][['name','category','subcategory','rating','price_per_person','address','source']].sort_values('rating',ascending=False),use_container_width=True,hide_index=True)

elif page=='Budget':
    if not st.session_state.plan: st.warning('Generate a trip first.'); st.stop()
    i=st.session_state.inputs; c=st.session_state.plan['costs']; st.subheader('Budget Breakdown')
    cats=['Hotel','Activities','Food','Transport']; amts=[c['hotel'],c['activities'],c['food'],c['transport']]
    colors=[PRIMARY,ACCENT,GOOD,WARN]
    remaining=max(0.0,i.budget-c['total'])
    bcol1,bcol2=st.columns([1.1,1])
    with bcol1:
        st.markdown("<div class='card'><div class='te-title'>Total budget vs. used</div>",unsafe_allow_html=True)
        st.plotly_chart(donut_chart(cats,amts,colors),use_container_width=True,config={'displayModeBar':False})
        st.markdown('</div>',unsafe_allow_html=True)
    with bcol2:
        used_amt=c['total']
        st.markdown(f"<div class='chip-row'>{chip(f'{i.budget:,.0f}','Total budget ('+i.currency+')')}{chip(f'{used_amt:,.0f}','Used ('+i.currency+')')}</div>",unsafe_allow_html=True)
        st.progress(min(c['total']/i.budget,1.0) if i.budget else 1.0)
        p_within=st.session_state.plan['within_budget']; status='good' if p_within else 'bad'
        st.markdown(f"<span class='pill {status}'>{'Within budget' if p_within else 'Over budget'}</span>",unsafe_allow_html=True)
        st.markdown(f"<div class='card' style='margin-top:.7rem'><div class='te-title'>Remaining budget</div><div style='font-size:1.6rem;font-weight:800'>{remaining:,.0f} {i.currency}</div></div>",unsafe_allow_html=True)
        bdf=pd.DataFrame({'Category':cats,'Amount':amts})
        st.dataframe(bdf,use_container_width=True,hide_index=True)
    st.write('### Export')
    ecol1,ecol2=st.columns(2)
    ecol1.download_button('⬇️ Export fused dataset (CSV)',st.session_state.fused.to_csv(index=False).encode(),file_name='tripease_fused_dataset.csv',mime='text/csv',use_container_width=True)
    xlsx_path='/tmp/tripease_fused_dataset.xlsx'; st.session_state.fused.to_excel(xlsx_path,index=False)
    ecol2.download_button('⬇️ Export fused dataset (Excel)',open(xlsx_path,'rb').read(),file_name='tripease_fused_dataset.xlsx',mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',use_container_width=True)

elif page=='Data Science & Analytics':

    st.subheader('📊 Data Science & Analytics')

    # Analytics should be usable before a trip is generated. Prefer the
    # current fused trip data, otherwise analyze the bundled project dataset.
    if st.session_state.fused is not None:
        f = st.session_state.fused.copy()
        st.caption('Analysis source: current trip dataset (bundled data + available API results).')
    else:
        f = cached_base_dataset(settings.dataset_path).copy()
        st.caption('Analysis source: bundled TripEase dataset. Generate a trip to include live API enrichment.')
    i = st.session_state.inputs

    # Dataset overview
    st.write('### Dataset Overview')

    c1, c2, c3 = st.columns(3)
    c1.metric('Total Records', len(f))
    c2.metric('Unique Items', f['item_id'].nunique())
    c3.metric('Unique Sources', f['source'].nunique())

    st.divider()

    # 1. Category distribution
    st.write('### 1. Category Distribution')

    if 'category' in f.columns:
        dist = f['category'].fillna('Unknown').value_counts().reset_index()
        dist.columns = ['Category', 'Count']

        fig = px.bar(
            dist,
            x='Category',
            y='Count',
            color='Category',
            title='Tourism Records by Category'
        )
        st.plotly_chart(fig, use_container_width=True)

    # Destination comparison
    st.write('### Destination Comparison')
    if 'destination' in f.columns:
        destination_counts = f['destination'].fillna('Unknown').value_counts().head(12).sort_values()
        fig = px.bar(destination_counts, x=destination_counts.values, y=destination_counts.index,
                     orientation='h', labels={'x':'Records','y':'Destination'},
                     title='Top Destinations by Available Records')
        st.plotly_chart(fig, use_container_width=True)

    # Descriptive statistics
    st.write('### Descriptive Statistics')
    numeric_cols = [c for c in ['rating', 'price_per_person', 'avg_duration_hours'] if c in f.columns]
    if numeric_cols:
        st.dataframe(f[numeric_cols].describe().T, use_container_width=True)

    # 2. Ratings distribution
    st.write('### 2. Ratings Distribution')

    if 'rating' in f.columns:
        ratings = f[f['rating'] > 0]

        if not ratings.empty:
            fig = px.histogram(
                ratings,
                x='rating',
                nbins=20,
                title='Distribution of Attraction Ratings'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info('No rating data available.')

    # 3. Price distribution
    st.write('### 3. Price Distribution')

    if 'price_per_person' in f.columns:
        prices = f[f['price_per_person'] >= 0]

        if not prices.empty:
            fig = px.histogram(
                prices,
                x='price_per_person',
                nbins=25,
                title='Distribution of Travel Prices'
            )
            st.plotly_chart(fig, use_container_width=True)

    # 4. Rating vs Price
    st.write('### 4. Rating vs Price')

    if {'rating', 'price_per_person'}.issubset(f.columns):
        chart_data = f[
            (f['rating'] > 0) &
            (f['price_per_person'] >= 0)
        ]

        if not chart_data.empty:
            fig = px.scatter(
                chart_data,
                x='price_per_person',
                y='rating',
                color='category' if 'category' in f.columns else None,
                hover_name='name' if 'name' in f.columns else None,
                title='Price vs Rating'
            )
            st.plotly_chart(fig, use_container_width=True)

    # 5. Weather trends
    st.write('### 5. Weather Trends')

    wt = weather_trend(st.session_state.weather)

    if not wt.empty:
        fig = px.line(
            wt,
            x='date',
            y='temperature_c',
            markers=True,
            title='Temperature Forecast'
        )
        st.plotly_chart(fig, use_container_width=True)

        if 'rain_mm' in wt.columns:
            fig = px.bar(
                wt,
                x='date',
                y='rain_mm',
                title='Expected Rainfall'
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info('Weather charts will appear when forecast data is available.')

    # 6. Correlation heatmap
    st.write('### 6. Correlation Heatmap')

    numeric_data = f.select_dtypes(include='number')
    numeric_data = numeric_data.dropna(axis=1, how='all')

    if numeric_data.shape[1] >= 2:
        corr = numeric_data.corr()

        fig = px.imshow(
            corr,
            text_auto='.2f',
            aspect='auto',
            color_continuous_scale='RdBu_r',
            zmin=-1,
            zmax=1,
            title='Correlation Between Numeric Features'
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info('Not enough numeric data for correlation analysis.')

    # 7. Data quality
    st.write('### 7. Fused Data Quality')

    quality = pd.DataFrame({
        'Metric': [
            'Total Rows',
            'Unique Item IDs',
            'Unique Sources',
            'Missing Ratings',
            'Missing Coordinates'
        ],
        'Value': [
            len(f),
            f['item_id'].nunique(),
            f['source'].nunique(),
            int(f['rating'].isna().sum()),
            int((f['lat'].isna() | f['lon'].isna()).sum())
        ]
    })

    st.dataframe(quality, use_container_width=True, hide_index=True)

    st.download_button(
        'Download Cleaned Fused CSV',
        f.to_csv(index=False).encode('utf-8'),
        file_name='tripease_clean_fused.csv',
        mime='text/csv'
    )

elif page=='Compare Plans':
    st.subheader('Compare Plans')
    if len(st.session_state.compare_plans)<2: st.info('Generate at least two different trip configurations to compare plans.')
    else:
        rows=[]
        for x in st.session_state.compare_plans[-6:]:
            p=x['plan']; rows.append({'Plan':x['label'],'Estimated total':p['costs']['total'],'Hotel':p['hotel']['name'] if p.get('hotel') else 'None','Days':len(p['itinerary']),'Within budget':p['within_budget']})
        st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
        st.write('### Cost comparison'); st.bar_chart(pd.DataFrame(rows).set_index('Plan')['Estimated total'])

elif page=='AI Travel Assistant':
    if not st.session_state.plan or st.session_state.fused is None: st.warning('Generate a trip first.'); st.stop()
    st.subheader('AI Travel Assistant')
    st.caption('Grounded in retrieved fused records. Actions update the current dashboard plan.')
    if 'rag_agent' not in st.session_state:
        rag=FusedDatasetRAG(settings.gemini_api_key,settings.embedding_model); rag.build(st.session_state.fused); st.session_state.rag_agent=TravelAgent(build_provider(settings.gemini_api_key,settings.gemini_model),rag)
    for m in st.session_state.messages: st.chat_message(m['role']).write(m['content'])
    msg=st.chat_input('Try: make Day 2 less busy, change hotel, add Gateway of India to Day 1, reduce the budget...')
    if msg:
        st.session_state.messages.append({'role':'user','content':msg}); result=st.session_state.rag_agent.invoke(msg,st.session_state.plan); st.session_state.plan,action_msg=apply_action(st.session_state.plan,result.get('action'),st.session_state.fused,st.session_state.inputs); reply=result.get('response','') + ('\n\nDashboard update: '+action_msg if action_msg else '')
        st.session_state.messages.append({'role':'assistant','content':reply}); st.rerun()

if st.session_state.api_errors:
    with st.sidebar.expander('API warnings'):
        for k,v in st.session_state.api_errors.items(): st.warning(f'{k}: {v}')