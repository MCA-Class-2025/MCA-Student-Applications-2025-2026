from datetime import date
import pandas as pd
from services.http import get_json

class OpenWeatherService:
    BASE = 'https://api.openweathermap.org/data/2.5'
    def __init__(self, api_key: str, timeout: int = 20):
        self.api_key, self.timeout = api_key, timeout

    def forecast(self, lat: float, lon: float, start: date, end: date) -> pd.DataFrame:
        if not self.api_key:
            return pd.DataFrame()
        data = get_json(f'{self.BASE}/forecast', {
            'lat': lat, 'lon': lon, 'appid': self.api_key, 'units': 'metric'
        }, self.timeout)
        rows = []
        for item in data.get('list', []):
            d = pd.to_datetime(item['dt_txt']).date()
            if start <= d <= end:
                rows.append({
                    'date': d, 'temperature_c': item['main'].get('temp'),
                    'feels_like_c': item['main'].get('feels_like'),
                    'humidity_pct': item['main'].get('humidity'),
                    'weather': item['weather'][0].get('description', ''),
                    'rain_mm': item.get('rain', {}).get('3h', 0.0),
                    'wind_mps': item.get('wind', {}).get('speed', 0.0),
                    'source': 'OpenWeatherMap'
                })
        df = pd.DataFrame(rows)
        if df.empty: return df
        return df.groupby('date', as_index=False).agg(
            temperature_c=('temperature_c','mean'), feels_like_c=('feels_like_c','mean'),
            humidity_pct=('humidity_pct','mean'), weather=('weather', lambda s: s.mode().iat[0] if not s.mode().empty else s.iloc[0]),
            rain_mm=('rain_mm','sum'), wind_mps=('wind_mps','mean'), source=('source','first')
        )
