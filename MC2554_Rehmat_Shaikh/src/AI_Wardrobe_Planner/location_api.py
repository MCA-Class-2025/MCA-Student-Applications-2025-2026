import requests


def search_location(city):

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city,
        "count": 5,
        "language": "en",
        "format": "json"
    }

    response = requests.get(
        url,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    if "results" not in data:
        return []

    locations = []

    for result in data["results"]:

        locations.append({
            "name": result.get("name"),
            "country": result.get("country"),
            "country_code": result.get("country_code"),
            "state": result.get("admin1"),
            "latitude": result.get("latitude"),
            "longitude": result.get("longitude"),
            "timezone": result.get("timezone")
        })

    return locations