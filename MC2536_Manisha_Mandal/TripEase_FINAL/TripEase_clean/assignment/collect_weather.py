from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests
from dotenv import load_dotenv

from assignment.common import (
    API_FILE, DATA, FINAL_FILE, ORIGINAL_FILE, REPORTS, ensure_dirs,
    normalize_key, read_csv_safely,
)

WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
GEOCODE_URL = "https://api.openweathermap.org/geo/1.0/direct"


def build_city_coordinates() -> dict[str, tuple[float, float]]:
    """Use coordinates already bundled with TripEase's Geoapify-enriched file."""
    coords: dict[str, tuple[float, float]] = {}
    if FINAL_FILE.exists():
        enriched = read_csv_safely(FINAL_FILE)
        if {"destination", "lat", "lon"}.issubset(enriched.columns):
            enriched["lat"] = pd.to_numeric(enriched["lat"], errors="coerce")
            enriched["lon"] = pd.to_numeric(enriched["lon"], errors="coerce")
            valid = enriched.dropna(subset=["destination", "lat", "lon"])
            grouped = valid.groupby("destination", dropna=True).agg(lat=("lat", "median"), lon=("lon", "median"))
            for city, row in grouped.iterrows():
                coords[normalize_key(city)] = (float(row.lat), float(row.lon))
    # Fall back to the earlier Geoapify enrichment if needed.
    geo_file = DATA / "fused_dataset_geoapify.csv"
    if geo_file.exists():
        geo = read_csv_safely(geo_file)
        if {"City", "lat", "lon"}.issubset(geo.columns):
            geo["lat"] = pd.to_numeric(geo["lat"], errors="coerce")
            geo["lon"] = pd.to_numeric(geo["lon"], errors="coerce")
            valid = geo.dropna(subset=["City", "lat", "lon"])
            grouped = valid.groupby("City", dropna=True).agg(lat=("lat", "median"), lon=("lon", "median"))
            for city, row in grouped.iterrows():
                coords.setdefault(normalize_key(city), (float(row.lat), float(row.lon)))
    return coords


def request_json(session: requests.Session, url: str, params: dict[str, Any], timeout: int, retries: int = 3) -> Any:
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            response = session.get(url, params=params, timeout=timeout)
            if response.status_code == 429 or response.status_code >= 500:
                if attempt < retries:
                    retry_after = response.headers.get("Retry-After")
                    pause = float(retry_after) if retry_after and retry_after.isdigit() else min(2 ** attempt, 8)
                    time.sleep(pause)
                    continue
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, (dict, list)):
                raise ValueError("API returned an unsupported JSON response type")
            return payload
        except (requests.RequestException, ValueError) as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(min(2 ** attempt, 8))
    raise RuntimeError(str(last_error or "Unknown API error"))


def geocode_city(session: requests.Session, city: str, api_key: str, timeout: int) -> tuple[float, float] | None:
    try:
        payload = request_json(session, GEOCODE_URL, {"q": f"{city},India", "limit": 1, "appid": api_key}, timeout)
        if payload and isinstance(payload, list) and payload[0].get("lat") is not None:
            return float(payload[0]["lat"]), float(payload[0]["lon"])
    except Exception:
        return None
    return None


def flatten_weather(city: str, state: str | None, payload: dict[str, Any], lat: float, lon: float) -> dict[str, Any]:
    main = payload.get("main") or {}
    weather_items = payload.get("weather") or [{}]
    weather = weather_items[0] if weather_items else {}
    wind = payload.get("wind") or {}
    clouds = payload.get("clouds") or {}
    rain = payload.get("rain") or {}
    snow = payload.get("snow") or {}
    sys_data = payload.get("sys") or {}
    observed = payload.get("dt")
    return {
        "City": city,
        "State": state or "",
        "country_code": sys_data.get("country", ""),
        "temperature_c": main.get("temp"),
        "feels_like_c": main.get("feels_like"),
        "temp_min_c": main.get("temp_min"),
        "temp_max_c": main.get("temp_max"),
        "humidity_pct": main.get("humidity"),
        "pressure_hpa": main.get("pressure"),
        "weather_main": weather.get("main", ""),
        "weather_description": weather.get("description", ""),
        "wind_speed_mps": wind.get("speed"),
        "wind_direction_deg": wind.get("deg"),
        "cloudiness_pct": clouds.get("all"),
        "rain_1h_mm": rain.get("1h", 0.0),
        "snow_1h_mm": snow.get("1h", 0.0),
        "visibility_m": payload.get("visibility"),
        "latitude": lat,
        "longitude": lon,
        "observed_at_utc": datetime.fromtimestamp(observed, tz=timezone.utc).isoformat() if observed else "",
        "collection_time_utc": datetime.now(timezone.utc).isoformat(),
        "source": "OpenWeatherMap Current Weather API",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect current OpenWeatherMap weather for every city in the TripEase original dataset.")
    parser.add_argument("--delay", type=float, default=0.15, help="Pause between successful city requests in seconds (default: 0.15).")
    parser.add_argument("--timeout", type=int, default=20)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--limit", type=int, default=0, help="Optional city limit for a small test run; 0 means all cities.")
    parser.add_argument("--no-resume", action="store_true", help="Do not skip cities already present in data/api_data.csv.")
    args = parser.parse_args()
    ensure_dirs()
    load_dotenv()
    api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()
    if not api_key or api_key == "your_openweathermap_api_key":
        print("ERROR: OPENWEATHER_API_KEY is not configured. Copy .env.example to .env and add your own key.")
        return 2
    if not ORIGINAL_FILE.exists():
        print(f"ERROR: Original dataset not found: {ORIGINAL_FILE}")
        return 2

    original = read_csv_safely(ORIGINAL_FILE)
    if "City" not in original.columns:
        print("ERROR: Original dataset must contain a City column.")
        return 2
    cities = original[[c for c in ["City", "State"] if c in original.columns]].dropna(subset=["City"]).copy()
    if "State" not in cities:
        cities["State"] = ""
    # Treat case-only spellings as the same location so we make one API call per normalized city.
    cities["_city_key"] = cities["City"].map(normalize_key)
    cities = cities.drop_duplicates(subset=["_city_key"], keep="first").drop(columns="_city_key")
    if args.limit > 0:
        cities = cities.head(args.limit)
    coordinates = build_city_coordinates()

    existing: list[dict[str, Any]] = []
    if API_FILE.exists() and not args.no_resume:
        previous = read_csv_safely(API_FILE)
        if "City" in previous.columns:
            existing = previous.to_dict("records")
    completed_keys = {normalize_key(r.get("City")) for r in existing}
    session = requests.Session()
    session.headers.update({"User-Agent": "TripEase-Student-Data-Collection/1.0"})
    rows = existing.copy()
    log_rows: list[dict[str, Any]] = []
    sample_response_saved = (REPORTS / "openweather_sample_response.json").exists()
    total = len(cities)
    successes_before = len(completed_keys)

    for index, row in cities.reset_index(drop=True).iterrows():
        city = str(row["City"]).strip()
        state_value = row.get("State", "")
        state = "" if pd.isna(state_value) else str(state_value).strip()
        key = normalize_key(city)
        if key in completed_keys:
            continue
        location = coordinates.get(key)
        if location is None:
            location = geocode_city(session, city, api_key, args.timeout)
        if location is None:
            log_rows.append({"City": city, "State": state, "status": "missing_coordinates", "message": "No usable coordinates found in bundled Geoapify data or OpenWeather geocoding."})
            print(f"[{index + 1}/{total}] SKIP {city}: no coordinates")
            continue
        lat, lon = location
        try:
            payload = request_json(session, WEATHER_URL, {"lat": lat, "lon": lon, "appid": api_key, "units": "metric"}, args.timeout, args.retries)
            if payload.get("cod") not in (None, 200, "200"):
                raise RuntimeError(str(payload.get("message", payload.get("cod"))))
            rows.append(flatten_weather(city, state, payload, lat, lon))
            if not sample_response_saved:
                import json
                sample = {"request": {"endpoint": WEATHER_URL, "method": "GET", "units": "metric", "latitude": lat, "longitude": lon}, "response": payload}
                (REPORTS / "openweather_sample_response.json").write_text(json.dumps(sample, indent=2, ensure_ascii=False), encoding="utf-8")
                sample_response_saved = True
            completed_keys.add(key)
            log_rows.append({"City": city, "State": state, "status": "success", "message": "Current weather received"})
            print(f"[{index + 1}/{total}] OK {city}")
        except Exception as exc:
            log_rows.append({"City": city, "State": state, "status": "api_error", "message": str(exc)[:300]})
            print(f"[{index + 1}/{total}] ERROR {city}: {exc}")
        if args.delay > 0:
            time.sleep(args.delay)

    if rows:
        api_df = pd.DataFrame(rows).drop_duplicates(subset=["City"], keep="last")
        api_df.to_csv(API_FILE, index=False, encoding="utf-8-sig")
    else:
        api_df = pd.DataFrame()
    if log_rows:
        pd.DataFrame(log_rows).to_csv(REPORTS / "weather_collection_log.csv", index=False, encoding="utf-8-sig")

    requested = len(cities)
    returned = len(api_df)
    print("\nCollection summary")
    print(f"Unique cities in this run: {requested}")
    print(f"Previously collected cities: {successes_before}")
    print(f"Weather rows now saved: {returned}")
    print(f"Output: {API_FILE}")
    print(f"Collection log: {REPORTS / 'weather_collection_log.csv'}")
    if returned < requested:
        print("NOTE: Some city rows may still be missing. Review the collection log and rerun to retry failed cities.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
