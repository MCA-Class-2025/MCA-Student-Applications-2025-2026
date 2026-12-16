from weather_api import (
    get_coordinates,
    get_weather_summary,
    weather_description
)


city = input("Enter city name: ")


location = get_coordinates(city)


if location is None:

    print("❌ City not found.")

    exit()


print("\n" + "=" * 60)

print(
    f"🌦️ WEATHER FOR {location['name']}, "
    f"{location['country']}"
)

print("=" * 60)


weather = get_weather_summary(
    location["latitude"],
    location["longitude"]
)


print(
    "\n🌡️ Temperature:",
    weather["temperature"],
    "°C"
)


print(
    "🌡️ Feels Like:",
    weather["feels_like"],
    "°C"
)


print(
    "💧 Humidity:",
    weather["humidity"],
    "%"
)


print(
    "🌧️ Precipitation:",
    weather["precipitation"],
    "mm"
)


print(
    "☁️ Condition:",
    weather_description(
        weather["weather_code"]
    )
)


print(
    "💨 Wind:",
    weather["wind_speed"],
    "km/h"
)


print("\n" + "=" * 60)