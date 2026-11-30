import requests
from typing import Any, Dict

def get_json(url: str, params: Dict[str, Any], timeout: int = 20) -> Dict[str, Any] | list:
    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    return response.json()
