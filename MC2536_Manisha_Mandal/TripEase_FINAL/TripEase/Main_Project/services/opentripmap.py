import pandas as pd
from services.http import get_json

class OpenTripMapService:
    BASE = 'https://api.opentripmap.com/0.1/en/places'
    def __init__(self, api_key: str, timeout: int = 20):
        self.api_key, self.timeout = api_key, timeout

    def geoname(self, destination: str):
        if not self.api_key: return None
        return get_json(f'{self.BASE}/geoname', {'name': destination, 'apikey': self.api_key}, self.timeout)

    def attractions(self, lat: float, lon: float, radius: int = 15000, limit: int = 50, kinds: str = 'interesting_places') -> pd.DataFrame:
        if not self.api_key: return pd.DataFrame()
        data = get_json(f'{self.BASE}/radius', {
            'radius': radius, 'lat': lat, 'lon': lon, 'kinds': kinds,
            'format': 'json', 'limit': limit, 'apikey': self.api_key
        }, self.timeout)
        rows = []
        for x in data if isinstance(data, list) else []:
            point = x.get('point', {})
            rows.append({
                'destination_id': 'API', 'destination': '', 'country': '', 'currency': '',
                'lat': point.get('lat'), 'lon': point.get('lon'), 'item_type': 'attraction',
                'item_id': x.get('xid'), 'name': x.get('name', 'Unnamed attraction'),
                'category': 'attraction', 'subcategory': (x.get('kinds') or '').split(',')[0] or 'general',
                'rating': self._rating(x.get('rate')), 'price_per_person': 0.0, 'price_unit': 'unknown',
                'avg_duration_hours': 1.5, 'tags': x.get('kinds', ''), 'address': '', 'source': 'OpenTripMap'
            })
        return pd.DataFrame(rows)

    @staticmethod
    def _rating(rate):
        try:
            if isinstance(rate, str): rate = rate.replace('h','')
            return float(rate) if rate is not None else 0.0
        except (TypeError, ValueError): return 0.0
