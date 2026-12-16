from nearby_places_api import search_nearby_places, _build_query

latitude = 19.0760
longitude = 72.8777
radius = 2000

print("=" * 65)
print("OVERPASS API REQUEST")
print("=" * 65)

print("Endpoint:")
print("https://overpass-api.de/api/interpreter")

print("\nParameters:")
print("Latitude:", latitude)
print("Longitude:", longitude)
print("Radius:", radius, "meters")

print("\nOverpass Query:")
print(_build_query(latitude, longitude, radius))

print("=" * 65)
print("OVERPASS API RESPONSE")
print("=" * 65)

results = search_nearby_places(
    latitude,
    longitude,
    radius=radius,
    max_results=10
)

print("\nFound", len(results), "nearby fashion malls:\n")

for i, place in enumerate(results, 1):
    print(f"{i}. {place['name']}")
    print("   Type:", place["type"])
    print("   Distance:", round(place["distance_km"], 2), "km")
    print("   Fashion Stores:", place["fashion_store_count"])
    print()