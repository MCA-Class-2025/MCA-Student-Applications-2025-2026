from dataclasses import dataclass, asdict
from datetime import date, timedelta
import math
import pandas as pd
import numpy as np

@dataclass
class TripInputs:
    destination: str
    start_date: date
    end_date: date
    travelers: int
    budget: float
    currency: str
    interests: list[str]
    priorities: list[str]
    origin: str = ''
    female_travelers: int = 0
    male_travelers: int = 0


def recommend_transport(origin: str, destination: str, travelers: int, api_key: str, model: str) -> dict:
    """
    Decides a single best inter-city transport mode (train/bus/cab/flight) the
    way a human planner would just commit to one — not a menu of options.
    This is an ESTIMATE from the model's general knowledge (no live fare API
    exists for this), always labeled as such by the caller.
    """
    if not api_key or not origin:
        return {}
    import json
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_core.messages import HumanMessage, SystemMessage

    system = (
        "You decide the single best way to travel between two Indian cities for a trip planner app, "
        "the way an experienced human trip planner would just decide, not present a menu of options. "
        "Weigh train, bus, cab, and flight (only consider flight if distance is large) based on distance, "
        "typical duration, comfort, and cost for the given traveler count, then commit to ONE. Base this on "
        "general knowledge, not live data. Respond ONLY as JSON: "
        '{"mode": "Train", "duration": "...", "est_cost_per_person": "...", "reason": "..."}'
    )
    try:
        llm = ChatGoogleGenerativeAI(model=model, google_api_key=api_key, temperature=0.3)
        resp = llm.invoke([SystemMessage(content=system),
                            HumanMessage(content=f"From {origin} to {destination}, {travelers} traveler(s).")])
        text = resp.content.strip().removeprefix('```json').removeprefix('```').removesuffix('```').strip()
        data = json.loads(text)
        data['is_estimate'] = True
        return data
    except Exception:
        return {}


def _interest_score(row, interests):
    text=' '.join([str(row.get('tags','')),str(row.get('category','')),str(row.get('subcategory','')),str(row.get('name',''))]).lower()
    return sum(1 for i in interests if i.lower().strip() and i.lower().strip() in text)

def recommend_items(df: pd.DataFrame, inputs: TripInputs, item_type: str, limit=20):
    x=df[df.item_type.eq(item_type)].copy()
    if x.empty: return x
    x['interest_score']=x.apply(lambda r:_interest_score(r,inputs.interests),axis=1)
    x['budget_score']=np.where(x.price_per_person<=inputs.budget,1,0)
    x['priority_score']=x['interest_score']*3+x['budget_score']+x['rating'].fillna(0)
    if 'budget' in [p.lower() for p in inputs.priorities]: x['priority_score'] += x['budget_score']*2
    if 'rating' in [p.lower() for p in inputs.priorities]: x['priority_score'] += x['rating'].fillna(0)
    return x.sort_values(['priority_score','rating'],ascending=False).head(limit).reset_index(drop=True)

def build_plan(fused, inputs: TripInputs, weather=None, events=None):
    hotels=recommend_items(fused,inputs,'hotel',10)
    attractions=recommend_items(fused,inputs,'attraction',30)
    restaurants=recommend_items(fused,inputs,'restaurant',20)
    if events is not None and not events.empty: events=events.copy()
    days=max(1,(inputs.end_date-inputs.start_date).days+1)
    selected_attractions=attractions.head(max(1,min(len(attractions),days*3)))
    selected_restaurants=restaurants.head(max(1,min(len(restaurants),days)))
    itinerary=[]
    for idx in range(days):
        d=inputs.start_date+timedelta(days=idx)
        day_items=selected_attractions.iloc[idx*3:(idx+1)*3]
        day_events=pd.DataFrame()
        if events is not None and not events.empty and 'event_date' in events.columns:
            day_events=events[events.event_date.astype(str).eq(d.isoformat())].head(1)
        activities=[]
        for _,r in day_items.iterrows():
            activities.append({'item_id':r.item_id,'name':r['name'],'category':r.category,'duration_hours':float(r.avg_duration_hours),'cost':float(r.price_per_person)*inputs.travelers,'lat':float(r.lat) if pd.notna(r.lat) else None,'lon':float(r.lon) if pd.notna(r.lon) else None,'why':f"Matches {', '.join(inputs.interests) if inputs.interests else 'your general interests'}; rating {r.rating:.1f}."})
        if not day_events.empty:
            r=day_events.iloc[0]; activities.append({'item_id':r.item_id,'name':r['name'],'category':'event','duration_hours':float(r.avg_duration_hours),'cost':0.0,'lat':float(r.lat) if pd.notna(r.lat) else None,'lon':float(r.lon) if pd.notna(r.lon) else None,'why':'Scheduled during your trip window from Ticketmaster.'})
        restaurant=None
        if idx < len(selected_restaurants):
            r=selected_restaurants.iloc[idx]; restaurant={'item_id':r.item_id,'name':r['name'],'cost':float(r.price_per_person)*inputs.travelers,'why':f"Fits your preferences and has rating {r.rating:.1f}."}
        itinerary.append({'day':idx+1,'date':d.isoformat(),'activities':activities,'restaurant':restaurant})
    hotel=hotels.iloc[0].to_dict() if not hotels.empty else None
    hotel_cost=(float(hotel['price_per_person'])*days*inputs.travelers) if hotel else 0.0
    activity_cost=sum(a['cost'] for day in itinerary for a in day['activities'])
    food_cost=sum((day['restaurant'] or {}).get('cost',0) for day in itinerary)
    transport_est=max(0.0, inputs.travelers*days*300)
    estimated_total=hotel_cost+activity_cost+food_cost+transport_est
    return {'inputs':asdict(inputs),'hotel':hotel,'itinerary':itinerary,'costs':{'hotel':hotel_cost,'activities':activity_cost,'food':food_cost,'transport':transport_est,'total':estimated_total},'within_budget':estimated_total<=inputs.budget}