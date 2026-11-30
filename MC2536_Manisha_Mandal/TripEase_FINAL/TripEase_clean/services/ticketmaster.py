from datetime import date
import pandas as pd
from services.http import get_json

class TicketmasterService:
    BASE = 'https://app.ticketmaster.com/discovery/v2/events.json'
    def __init__(self, api_key: str, timeout: int = 20): self.api_key, self.timeout = api_key, timeout
    def events(self, lat: float, lon: float, start: date, end: date, radius_km: int = 50) -> pd.DataFrame:
        if not self.api_key: return pd.DataFrame()
        data = get_json(self.BASE, {
            'apikey': self.api_key, 'latlong': f'{lat},{lon}', 'radius': radius_km,
            'unit': 'km', 'startDateTime': f'{start.isoformat()}T00:00:00Z',
            'endDateTime': f'{end.isoformat()}T23:59:59Z', 'size': 50
        }, self.timeout)
        rows=[]
        for e in data.get('_embedded', {}).get('events', []):
            v=(e.get('_embedded', {}).get('venues') or [{}])[0]
            loc=v.get('location', {})
            rows.append({'destination_id':'API','destination':'','country':'','currency':'','lat':loc.get('latitude'),'lon':loc.get('longitude'),
                         'item_type':'event','item_id':e.get('id'),'name':e.get('name','Event'),'category':'event','subcategory':(e.get('classifications') or [{}])[0].get('segment',{}).get('name','Event'),
                         'rating':0.0,'price_per_person':0.0,'price_unit':'unknown','avg_duration_hours':2.0,'tags':'event','address':v.get('name',''),'source':'Ticketmaster Discovery API','event_date':(e.get('dates',{}).get('start',{}).get('localDate')),'url':e.get('url','')})
        return pd.DataFrame(rows)
