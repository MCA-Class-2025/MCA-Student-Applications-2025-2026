from location_api import search_location


print("=" * 60)
print("LOCATION / GEOCODING API TEST")
print("=" * 60)


city = input("\nEnter city name: ")


locations = search_location(city)


if not locations:

    print("\n❌ Location not found.")

else:

    print(
        f"\n📍 Found {len(locations)} location(s):\n"
    )

    for i, location in enumerate(
        locations,
        start=1
    ):

        print("-" * 50)

        print(
            f"Result {i}"
        )

        print(
            "City:",
            location["name"]
        )

        print(
            "State:",
            location["state"]
        )

        print(
            "Country:",
            location["country"]
        )

        print(
            "Country Code:",
            location["country_code"]
        )

        print(
            "Latitude:",
            location["latitude"]
        )

        print(
            "Longitude:",
            location["longitude"]
        )

        print(
            "Timezone:",
            location["timezone"]
        )


print("\n" + "=" * 60)