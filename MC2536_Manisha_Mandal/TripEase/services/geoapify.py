import pandas as pd
from services.http import get_json

class GeoapifyService:
    BASE = 'https://api.geoapify.com/v2/places'
    GEOCODE = 'https://api.geoapify.com/v1/geocode/search'
    ROUTE = 'https://api.geoapify.com/v1/routing'
    def __init__(self, api_key: str, timeout: int = 20):
        self.api_key, self.timeout = api_key, timeout

    def geocode(self, destination: str):
        if not self.api_key: return None
        data = get_json(self.GEOCODE, {'text': destination, 'format': 'json', 'limit': 1, 'apiKey': self.api_key}, self.timeout)
        results = data.get('results', [])
        return results[0] if results else None

    def places(self, lat: float, lon: float, categories: str, radius: int = 12000, limit: int = 50) -> pd.DataFrame:
        if not self.api_key: return pd.DataFrame()
        data = get_json(self.BASE, {
            'categories': categories, 'filter': f'circle:{lon},{lat},{radius}',
            'limit': limit, 'apiKey': self.api_key
        }, self.timeout)
        rows = []
        for f in data.get('features', []):
            p = f.get('properties', {})
            cats = p.get('categories', [])
            if isinstance(cats, str): cats = [cats]
            item_type = 'hotel' if any('accommodation.hotel' in c for c in cats) else ('restaurant' if any('catering' in c for c in cats) else 'place')
            rows.append({
                'destination_id':'API','destination':'','country':'','currency':'','lat':p.get('lat'),'lon':p.get('lon'),
                'item_type':item_type,'item_id':p.get('place_id'),'name':p.get('name') or p.get('address_line1') or 'Unnamed place',
                'category':item_type,'subcategory':','.join(cats[:3]),'rating':float(p.get('rating') or 0),
                'price_per_person':0.0,'price_unit':'unknown','avg_duration_hours':1.0,
                'tags':','.join(cats),'address':p.get('formatted') or p.get('address_line2') or '','source':'Geoapify Places'
            })
        return pd.DataFrame(rows)

    def route(self, waypoints: list[tuple[float,float]], mode: str = 'drive'):
        if not self.api_key or len(waypoints) < 2: return None
        wp = '|'.join(f'{lat},{lon}' for lat, lon in waypoints)
        return get_json(self.ROUTE, {'waypoints': wp, 'mode': mode, 'format':'json', 'apiKey': self.api_key}, self.timeout)
