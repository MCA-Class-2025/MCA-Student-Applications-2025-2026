from services.http import get_json

class FrankfurterService:
    BASE = 'https://api.frankfurter.dev/v2'
    def __init__(self, timeout: int = 20): self.timeout = timeout
    def rate(self, base: str, quote: str) -> float:
        if base.upper() == quote.upper(): return 1.0
        data = get_json(f'{self.BASE}/rate/{base.upper()}/{quote.upper()}', {}, self.timeout)
        return float(data['rate'])
