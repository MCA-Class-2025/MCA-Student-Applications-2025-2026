import pandas as pd
from .planner import recommend_items

def apply_action(plan, action, fused, inputs):
    action=action or {}; typ=action.get('type','none'); params=action.get('parameters') or {}
    message='No dashboard change was requested.'
    if typ=='none': return plan,message
    if typ=='change_hotel':
        hotels=recommend_items(fused,inputs,'hotel',20)
        query=str(params.get('name','')).lower()
        matches=hotels[hotels.name.str.lower().str.contains(query,regex=False)] if query else hotels.iloc[1:2]
        if matches.empty: return plan,'I could not find that hotel in the fused dataset.'
        h=matches.iloc[0].to_dict(); days=len(plan['itinerary']); plan['hotel']=h
        plan['costs']['hotel']=float(h['price_per_person'])*days*inputs.travelers
        plan['costs']['total']=sum(plan['costs'].values())
        plan['within_budget']=plan['costs']['total']<=inputs.budget
        return plan,f"Hotel changed to {h['name']}."
    if typ=='add_attraction':
        attractions=recommend_items(fused,inputs,'attraction',30)
        query=str(params.get('name','')).lower()
        matches=attractions[attractions.name.str.lower().str.contains(query,regex=False)] if query else attractions.head(1)
        if matches.empty: return plan,'I could not find that attraction in the fused dataset.'
        r=matches.iloc[0]
        day_no=int(params.get('day',1)); day=next((d for d in plan['itinerary'] if d['day']==day_no),None)
        if day is None: return plan,'That day does not exist in the current itinerary.'
        day['activities'].append({'item_id':r.item_id,'name':r.name,'category':r.category,'duration_hours':float(r.avg_duration_hours),'cost':float(r.price_per_person)*inputs.travelers,'lat':float(r.lat),'lon':float(r.lon),'why':'Added from the grounded fused dataset at your request.'})
        plan['costs']['activities'] += float(r.price_per_person)*inputs.travelers
        plan['costs']['total']=sum(plan['costs'].values()); plan['within_budget']=plan['costs']['total']<=inputs.budget
        return plan,f"Added {r['name']} to Day {day_no}."
    if typ=='remove_attraction':
        query=str(params.get('name','')).lower()
        removed=False; cost=0
        for day in plan['itinerary']:
            keep=[]
            for a in day['activities']:
                if query and query in a['name'].lower() and not removed: cost=a['cost']; removed=True
                else: keep.append(a)
            day['activities']=keep
        if not removed: return plan,'I could not find that attraction in the current itinerary.'
        plan['costs']['activities']=max(0,plan['costs']['activities']-cost); plan['costs']['total']=sum(plan['costs'].values()); plan['within_budget']=plan['costs']['total']<=inputs.budget
        return plan,f"Removed the requested attraction and updated the budget."
    if typ=='reduce_budget':
        target=float(params.get('budget',inputs.budget))
        if target<=0: target=inputs.budget*0.8
        # Remove the lowest-rated paid activity until the estimate is within target.
        candidates=[]
        for day in plan['itinerary']:
            for a in day['activities']:
                if a['cost']>0: candidates.append((a.get('name',''),day,a))
        while plan['costs']['total']>target and candidates:
            _,day,a=candidates.pop()
            if a in day['activities']:
                day['activities'].remove(a); plan['costs']['activities']=max(0,plan['costs']['activities']-a['cost']); plan['costs']['total']=sum(plan['costs'].values())
        plan['within_budget']=plan['costs']['total']<=target
        return plan,'I reduced paid activities using the current fused data and recalculated the trip estimate.'
    if typ=='less_busy':
        for day in plan['itinerary']:
            if len(day['activities'])>2: day['activities']=day['activities'][:2]
        plan['costs']['activities']=sum(a['cost'] for d in plan['itinerary'] for a in d['activities']); plan['costs']['total']=sum(plan['costs'].values()); plan['within_budget']=plan['costs']['total']<=inputs.budget
        return plan,'I reduced each day to a lighter schedule and recalculated the estimate.'
    return plan,message
