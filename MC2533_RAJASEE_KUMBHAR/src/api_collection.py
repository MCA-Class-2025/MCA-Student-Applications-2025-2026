"""
=============================================================================
Module: src/api_collection.py
Project: NoticeSenseAI
Description: Automated multi-API data collection engine across 5 public REST
             APIs (Nominatim, Open-Meteo Weather/Archive, Open-Meteo Air
             Quality, Hipo Universities, and REST Countries v3.1).

Design Principles:
  - Zero fabricated fallbacks: failed or unavailable API fields remain None/NaN
    and are explicitly tracked via per-API status columns.
  - Supports both historical dates (via Open-Meteo Archive & AQ start/end_date)
    and forecast dates so external data matches authentic notice dates.
  - Saves raw JSON responses under data/raw_api/ for verification and reporting.
=============================================================================
"""

import os
import re
import json
import time
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple

import requests
import pandas as pd


RAW_API_DIR = os.path.join("data", "raw_api")


def _safe_filename(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", text).strip("_")[:60]


class APIDataCollector:
    """
    Orchestrates programmatic HTTP GET calls across five public REST APIs
    to gather geographic, meteorological, air quality, academic domain,
    and national profile indicators without fabricating missing values.
    """

    def __init__(
        self,
        user_agent: str = "NoticeSenseAI/2.0 (academic-research; SNDT-MCA)",
        save_raw: bool = True,
        timeout: int = 15,
    ):
        self.user_agent = user_agent
        self.headers = {"User-Agent": self.user_agent}
        self.save_raw = save_raw
        self.timeout = timeout
        self._last_nominatim_call = 0.0
        if self.save_raw:
            os.makedirs(RAW_API_DIR, exist_ok=True)

    def _save_raw_json(self, api_name: str, key: str, payload: Any) -> None:
        if not self.save_raw:
            return
        fname = f"{api_name}_{_safe_filename(key)}.json"
        path = os.path.join(RAW_API_DIR, fname)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
        except Exception as err:
            print(f"[Warning] Could not save raw API JSON '{path}': {err}")

    def _get_json(
        self,
        url: str,
        params: Optional[Dict[str, Any]] = None,
        use_headers: bool = False,
        retries: int = 2,
    ) -> Tuple[Optional[Any], str]:
        """Execute HTTP GET with bounded retries; return (json_data, status_code_str)."""
        last_err = "unknown_error"
        for attempt in range(retries + 1):
            try:
                resp = requests.get(
                    url,
                    params=params,
                    headers=self.headers if use_headers else None,
                    timeout=self.timeout,
                )
                resp.raise_for_status()
                return resp.json(), "ok"
            except requests.exceptions.Timeout:
                last_err = "timeout"
            except requests.exceptions.HTTPError as err:
                status_code = err.response.status_code if err.response is not None else "http"
                last_err = f"http_{status_code}"
                if status_code in (400, 404):
                    break
            except Exception as err:
                last_err = f"error:{type(err).__name__}"
            if attempt < retries:
                time.sleep(1.0 * (attempt + 1))
        return None, last_err

    # -------------------------------------------------------------------------
    # API 1: Nominatim (OpenStreetMap) Geocoding API
    # -------------------------------------------------------------------------
    def fetch_geocoding(self, place_name: str) -> Tuple[Dict[str, Any], str]:
        """
        Geocodes a university/campus query to latitude, longitude, formatted
        address, and ISO country code. Respects Nominatim 1 req/sec policy.
        """
        elapsed = time.time() - self._last_nominatim_call
        if elapsed < 1.1:
            time.sleep(1.1 - elapsed)

        url = "https://nominatim.openstreetmap.org/search"
        params = {
            "q": place_name,
            "format": "json",
            "addressdetails": 1,
            "limit": 1,
        }
        data, status = self._get_json(url, params=params, use_headers=True)
        self._last_nominatim_call = time.time()

        if status != "ok":
            print(f"[Warning] Nominatim failed for '{place_name}': {status}")
            return {}, status

        if not data:
            return {}, "not_found"

        top = data[0]
        self._save_raw_json("nominatim", place_name, top)
        addr = top.get("address", {})
        country_code = addr.get("country_code")
        return {
            "Place_Query": place_name,
            "Venue_Address": top.get("display_name"),
            "Latitude": float(top["lat"]) if top.get("lat") is not None else None,
            "Longitude": float(top["lon"]) if top.get("lon") is not None else None,
            "City": addr.get("city") or addr.get("town") or addr.get("suburb"),
            "State": addr.get("state"),
            "Country_Code": country_code.upper() if country_code else None,
            "Country_Name": addr.get("country"),
        }, "ok"

    # -------------------------------------------------------------------------
    # API 2: Open-Meteo Weather API (Archive for past dates, Forecast for near-term)
    # -------------------------------------------------------------------------
    def fetch_weather_for_range(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        label: str = "loc",
    ) -> Tuple[Dict[str, Dict[str, Any]], str]:
        """
        Retrieves daily weather observations/forecasts between start_date and
        end_date (YYYY-MM-DD). Uses Open-Meteo Historical Archive for past dates
        and Open-Meteo Forecast API for current/future dates.
        """
        today = date.today()
        s_dt = datetime.strptime(start_date, "%Y-%m-%d").date()
        e_dt = datetime.strptime(end_date, "%Y-%m-%d").date()

        daily_fields = "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code,wind_speed_10m_max"
        combined: Dict[str, Dict[str, Any]] = {}
        statuses: List[str] = []

        # Archive covers up to (today - 2 days) reliably
        archive_cutoff = today - timedelta(days=2)

        if s_dt <= archive_cutoff:
            arch_end = min(e_dt, archive_cutoff)
            url = "https://archive-api.open-meteo.com/v1/archive"
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "start_date": s_dt.isoformat(),
                "end_date": arch_end.isoformat(),
                "daily": daily_fields,
                "timezone": "auto",
            }
            payload, status = self._get_json(url, params=params)
            statuses.append(f"archive:{status}")
            if status == "ok" and payload and "daily" in payload:
                self._save_raw_json("openmeteo_weather_archive", f"{label}_{s_dt}_{arch_end}", payload)
                self._parse_weather_daily(payload["daily"], combined)

        if e_dt > archive_cutoff:
            fc_start = max(s_dt, archive_cutoff + timedelta(days=1))
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "start_date": fc_start.isoformat(),
                "end_date": e_dt.isoformat(),
                "daily": daily_fields,
                "timezone": "auto",
            }
            payload, status = self._get_json(url, params=params)
            statuses.append(f"forecast:{status}")
            if status == "ok" and payload and "daily" in payload:
                self._save_raw_json("openmeteo_weather_forecast", f"{label}_{fc_start}_{e_dt}", payload)
                self._parse_weather_daily(payload["daily"], combined)

        overall = "ok" if combined else "|".join(statuses) or "no_data"
        return combined, overall

    def fetch_weather(self, latitude: float, longitude: float, forecast_days: int = 7) -> Dict[str, Any]:
        """Legacy helper for 7-day forecast."""
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code,wind_speed_10m_max",
            "forecast_days": forecast_days,
            "timezone": "auto",
        }
        payload, status = self._get_json(url, params=params)
        if status == "ok" and payload:
            return payload.get("daily", {})
        return {}

    @staticmethod
    def _parse_weather_daily(daily: Dict[str, Any], target: Dict[str, Dict[str, Any]]) -> None:
        times = daily.get("time", [])
        tmax = daily.get("temperature_2m_max", [])
        tmin = daily.get("temperature_2m_min", [])
        prec = daily.get("precipitation_sum", [])
        wcode = daily.get("weather_code", [])
        wind = daily.get("wind_speed_10m_max", [])
        for i, d_str in enumerate(times):
            target[d_str] = {
                "Temperature_Max_C": tmax[i] if i < len(tmax) else None,
                "Temperature_Min_C": tmin[i] if i < len(tmin) else None,
                "Precipitation_mm": prec[i] if i < len(prec) else None,
                "Weather_Code": wcode[i] if i < len(wcode) else None,
                "Wind_Speed_Max_kmh": wind[i] if i < len(wind) else None,
            }

    # -------------------------------------------------------------------------
    # API 3: Open-Meteo Air Quality API
    # -------------------------------------------------------------------------
    def fetch_air_quality_for_range(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        label: str = "loc",
    ) -> Tuple[Dict[str, Dict[str, Optional[float]]], str]:
        """
        Retrieves hourly PM2.5, PM10, and US AQI values for [start_date, end_date]
        and aggregates to daily averages. Missing hourly series stay None (no fabrication).
        """
        url = "https://air-quality-api.open-meteo.com/v1/air-quality"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": "pm2_5,pm10,us_aqi",
            "start_date": start_date,
            "end_date": end_date,
            "timezone": "auto",
        }
        payload, status = self._get_json(url, params=params)
        if status != "ok" or not payload or "hourly" not in payload:
            print(f"[Warning] Open-Meteo AQ API failed for ({latitude}, {longitude}): {status}")
            return {}, status

        self._save_raw_json("openmeteo_aq", f"{label}_{start_date}_{end_date}", {
            "latitude": payload.get("latitude"),
            "longitude": payload.get("longitude"),
            "hourly_units": payload.get("hourly_units"),
            "sample_first_24h": {
                k: v[:24] for k, v in payload.get("hourly", {}).items() if isinstance(v, list)
            },
        })

        hourly = payload["hourly"]
        times = hourly.get("time", [])
        pm25 = hourly.get("pm2_5", [])
        pm10 = hourly.get("pm10", [])
        aqi = hourly.get("us_aqi", [])

        daily_accum: Dict[str, Dict[str, List[float]]] = {}
        for i, ts in enumerate(times):
            d_key = ts[:10]
            if d_key not in daily_accum:
                daily_accum[d_key] = {"pm2_5": [], "pm10": [], "us_aqi": []}
            if i < len(pm25) and pm25[i] is not None:
                daily_accum[d_key]["pm2_5"].append(float(pm25[i]))
            if i < len(pm10) and pm10[i] is not None:
                daily_accum[d_key]["pm10"].append(float(pm10[i]))
            if i < len(aqi) and aqi[i] is not None:
                daily_accum[d_key]["us_aqi"].append(float(aqi[i]))

        daily_metrics: Dict[str, Dict[str, Optional[float]]] = {}
        for d_str, vals in daily_accum.items():
            daily_metrics[d_str] = {
                "PM2_5_ug_m3": round(sum(vals["pm2_5"]) / len(vals["pm2_5"]), 2) if vals["pm2_5"] else None,
                "PM10_ug_m3": round(sum(vals["pm10"]) / len(vals["pm10"]), 2) if vals["pm10"] else None,
                "Air_Quality_Index_US_AQI": round(sum(vals["us_aqi"]) / len(vals["us_aqi"]), 1) if vals["us_aqi"] else None,
            }
        return daily_metrics, "ok"

    # -------------------------------------------------------------------------
    # API 4: Hipo Universities API
    # -------------------------------------------------------------------------
    def fetch_university_info(self, university_name: str, country: str = "India") -> Tuple[Dict[str, Any], str]:
        """
        Queries the Hipo global universities database for official domain and
        web portal. Returns None values if not found or unreachable (no fallback).
        """
        url = "http://universities.hipolabs.com/search"
        clean_name = university_name.strip()
        params = {"name": clean_name, "country": country}
        data, status = self._get_json(url, params=params, use_headers=True)

        if status != "ok":
            print(f"[Warning] Hipo Universities API failed for '{clean_name}': {status}")
            return {}, status

        if not data:
            return {}, "not_found"

        # Prefer an entry whose name contains the distinguishing token (avoid wrong campus match)
        tokens = [t.lower() for t in re.split(r"[\s,]+", clean_name) if len(t) >= 4]
        matched = None
        for entry in data:
            ename = (entry.get("name") or "").lower()
            if all(tok in ename for tok in tokens):
                matched = entry
                break
        if matched is None:
            return {}, "no_exact_match"

        self._save_raw_json("hipo_university", clean_name, matched)
        domains = matched.get("domains") or []
        webpages = matched.get("web_pages") or []
        return {
            "University_Official_Name": matched.get("name"),
            "University_Domain": domains[0] if domains else None,
            "University_Webpage": webpages[0] if webpages else None,
            "Alpha_Two_Code": matched.get("alpha_two_code"),
        }, "ok"

    # -------------------------------------------------------------------------
    # API 5: REST Countries v3.1 API
    # -------------------------------------------------------------------------
    def fetch_country_profile(self, country_code: str = "IN") -> Tuple[Dict[str, Any], str]:
        """
        Retrieves national demographic, currency, and language profile.
        Returns empty dict and error status on failure (no fabricated defaults).
        """
        if not country_code:
            return {}, "missing_country_code"
        url = f"https://restcountries.com/v3.1/alpha/{country_code}"
        data, status = self._get_json(url)
        c_data = data[0] if isinstance(data, list) and data else (data if isinstance(data, dict) else None)
        if status != "ok" or not isinstance(c_data, dict) or not c_data.get("name"):
            # Retry via name endpoint for IN if alpha endpoint schema differs
            if country_code.upper() == "IN":
                data, status = self._get_json("https://restcountries.com/v3.1/name/india", params={"fullText": "true"})
                c_data = data[0] if isinstance(data, list) and data else (data if isinstance(data, dict) else None)
        if status != "ok" or not isinstance(c_data, dict) or not c_data.get("name"):
            print(f"[Warning] REST Countries API failed for '{country_code}': {status}")
            return {}, status if status != "ok" else "unexpected_schema"
        self._save_raw_json("restcountries", country_code, {
            "name": c_data.get("name"),
            "capital": c_data.get("capital"),
            "population": c_data.get("population"),
            "currencies": c_data.get("currencies"),
            "languages": c_data.get("languages"),
            "region": c_data.get("region"),
            "flag": c_data.get("flag"),
        })

        currencies = c_data.get("currencies") or {}
        curr_str = None
        if currencies:
            code = list(currencies.keys())[0]
            details = currencies[code]
            curr_str = f"{details.get('name', '')} ({code} {details.get('symbol', '')})".strip()

        languages = list((c_data.get("languages") or {}).values())
        lang_str = ", ".join(languages) if languages else None
        capitals = c_data.get("capital") or []

        return {
            "Official_Country_Name": (c_data.get("name") or {}).get("official"),
            "Capital_City": capitals[0] if capitals else None,
            "Country_Population": c_data.get("population"),
            "Country_Currency": curr_str,
            "Official_Languages": lang_str,
            "Country_Region": c_data.get("region"),
            "Country_Flag": c_data.get("flag"),
        }, "ok"

    # -------------------------------------------------------------------------
    # Master Collection Pipeline for (Institution, Date) pairs
    # -------------------------------------------------------------------------
    def collect_for_institution_dates(
        self,
        institution_date_pairs: List[Tuple[str, str]],
        geocode_queries: Optional[Dict[str, str]] = None,
        hipo_queries: Optional[Dict[str, str]] = None,
    ) -> pd.DataFrame:
        """
        Collects authentic API data for a list of (Institution_Name, Date) pairs.
        Caches per-institution geocoding/Hipo/country calls and queries weather
        and AQ APIs for the exact date span needed per institution.
        """
        geocode_queries = geocode_queries or {}
        hipo_queries = hipo_queries or {}

        # Group dates by institution
        inst_dates: Dict[str, List[str]] = {}
        for inst, d_str in institution_date_pairs:
            if not inst or not d_str or pd.isna(d_str):
                continue
            inst_dates.setdefault(inst, []).append(str(d_str)[:10])

        country_cache: Dict[str, Tuple[Dict[str, Any], str]] = {}
        all_rows: List[Dict[str, Any]] = []

        for inst, dates_list in inst_dates.items():
            unique_dates = sorted(set(dates_list))
            print(f"[API Engine] Collecting for '{inst}' ({len(unique_dates)} dates: {unique_dates[0]} .. {unique_dates[-1]})")

            geo_q = geocode_queries.get(inst, inst)
            geo, geo_status = self.fetch_geocoding(geo_q)

            hipo_q = hipo_queries.get(inst, inst)
            uni, hipo_status = self.fetch_university_info(hipo_q)

            cc = geo.get("Country_Code") or uni.get("Alpha_Two_Code") or "IN"
            if cc not in country_cache:
                country_cache[cc] = self.fetch_country_profile(cc)
            country, country_status = country_cache[cc]

            lat = geo.get("Latitude")
            lon = geo.get("Longitude")
            weather_map: Dict[str, Dict[str, Any]] = {}
            aq_map: Dict[str, Dict[str, Optional[float]]] = {}
            weather_status = "skipped_no_coords"
            aq_status = "skipped_no_coords"

            if lat is not None and lon is not None:
                # Query per-date or bounded chunks (<= 90 days per request) to stay fast & clean
                for d_str in unique_dates:
                    w_sub, w_st = self.fetch_weather_for_range(lat, lon, d_str, d_str, label=_safe_filename(inst))
                    weather_map.update(w_sub)
                    weather_status = "ok" if d_str in w_sub else w_st

                    aq_sub, aq_st = self.fetch_air_quality_for_range(lat, lon, d_str, d_str, label=_safe_filename(inst))
                    aq_map.update(aq_sub)
                    aq_status = "ok" if d_str in aq_sub else aq_st

            inst_code = re.sub(r"[^A-Za-z0-9]+", "", inst.split()[0]).upper()[:6]
            for d_str in unique_dates:
                w_day = weather_map.get(d_str, {})
                aq_day = aq_map.get(d_str, {})
                row_weather_st = "ok" if w_day.get("Temperature_Max_C") is not None else "no_data_for_date"
                row_aq_st = "ok" if aq_day.get("Air_Quality_Index_US_AQI") is not None else "no_data_for_date"

                all_rows.append({
                    "API_Record_ID": f"API_{inst_code}_{d_str}",
                    "Institution_Name": inst,
                    "Date": d_str,
                    "Venue_Address": geo.get("Venue_Address"),
                    "Latitude": lat,
                    "Longitude": lon,
                    "Temperature_Max_C": w_day.get("Temperature_Max_C"),
                    "Temperature_Min_C": w_day.get("Temperature_Min_C"),
                    "Precipitation_mm": w_day.get("Precipitation_mm"),
                    "Weather_Code": w_day.get("Weather_Code"),
                    "Wind_Speed_Max_kmh": w_day.get("Wind_Speed_Max_kmh"),
                    "PM2_5_ug_m3": aq_day.get("PM2_5_ug_m3"),
                    "PM10_ug_m3": aq_day.get("PM10_ug_m3"),
                    "Air_Quality_Index_US_AQI": aq_day.get("Air_Quality_Index_US_AQI"),
                    "University_Official_Name": uni.get("University_Official_Name"),
                    "University_Domain": uni.get("University_Domain"),
                    "University_Webpage": uni.get("University_Webpage"),
                    "Official_Country_Name": country.get("Official_Country_Name"),
                    "Capital_City": country.get("Capital_City"),
                    "Country_Population": country.get("Country_Population"),
                    "Country_Currency": country.get("Country_Currency"),
                    "Official_Languages": country.get("Official_Languages"),
                    "Country_Flag": country.get("Country_Flag"),
                    "Nominatim_API_Status": geo_status,
                    "Weather_API_Status": row_weather_st if lat is not None else weather_status,
                    "AQ_API_Status": row_aq_st if lat is not None else aq_status,
                    "Hipo_API_Status": hipo_status,
                    "Country_API_Status": country_status,
                })

        return pd.DataFrame(all_rows)


# The three original archive labels identify the coordinates used for those requests.
CAMPUS_LOOKUPS = {
    "SNDT Juhu, Mumbai": ("SNDT Women's University, Juhu, Mumbai, India", "SNDT_Women_s_University_Mumbai", "juhu"),
    "SNDT Churchgate, Mumbai": ("SNDT Women's University, Churchgate, Mumbai, India", None, "churchgate"),
    "SNDT JDBIMSR, Pune": ("SNDT Women's University, Karve Road, Pune, India", None, "pune"),
    "VJTI Matunga, Mumbai": ("VJTI, Mumbai", "VJTI_Mumbai", "matunga"),
    "IIT Bombay Powai, Mumbai": ("Indian Institute of Technology Bombay, Powai, Mumbai, India", "IIT_Bombay_Mumbai", "powai"),
}
HIPO_LOOKUPS = {
    "SNDT Women's University, Mumbai": "Thackersey",
    "IIT Bombay, Mumbai": "Bombay",
    "VJTI, Mumbai": "Veermata Jijabai",
}


def read_archive(filename):
    from pathlib import Path
    path = Path(RAW_API_DIR) / filename
    if path.is_file():
        with path.open(encoding="utf-8") as stream:
            return json.load(stream)
    return None


def provider_status(values):
    present = sum(value is not None for value in values.values())
    return "ok" if present == len(values) and present else "partial" if present else "no_data_for_date"


def run_collection_from_original(original_csv_path="data/original_dataset.csv", live=False):
    original = pd.read_csv(original_csv_path)
    pairs = original[["Institution_Name", "Campus", "Analysis_Date"]].dropna().drop_duplicates()
    if pairs.duplicated(["Campus", "Analysis_Date"]).any():
        raise ValueError("A campus-date has multiple parent institutions.")
    collector = APIDataCollector(save_raw=live)
    campuses = {}
    registries = {}
    rows = []
    for inst, campus, day in pairs.itertuples(index=False, name=None):
        query, legacy, expected_place = CAMPUS_LOOKUPS[campus]
        label = _safe_filename(campus)
        geo_file = f"nominatim_{_safe_filename(query)}.json"
        if campus not in campuses:
            raw_geo = read_archive(geo_file)
            geo_status = "not_collected"
            if raw_geo is None and live:
                _, geo_status = collector.fetch_geocoding(query)
                raw_geo = read_archive(geo_file)
            if raw_geo and expected_place in str(raw_geo.get("display_name", "")).lower():
                geo = {
                    "Venue_Address": raw_geo["display_name"],
                    "Latitude": float(raw_geo["lat"]),
                    "Longitude": float(raw_geo["lon"]),
                }
                campuses[campus] = geo, "ok"
            else:
                campuses[campus] = dict.fromkeys(["Venue_Address", "Latitude", "Longitude"]), (
                    "location_mismatch" if raw_geo else geo_status
                )
        geo, geo_status = campuses[campus]

        if inst not in registries:
            registry_query = HIPO_LOOKUPS[inst]
            filename = f"hipo_university_{_safe_filename(registry_query)}.json"
            payload = read_archive(filename)
            if payload:
                registries[inst] = ({
                    "University_Official_Name": payload.get("name"),
                    "University_Domain": next(iter(payload.get("domains", [])), None),
                    "University_Webpage": next(iter(payload.get("web_pages", [])), None),
                }, "ok", filename)
            else:
                # The previous collection returned no VJTI entry. Preserve that limitation.
                registries[inst] = ({}, "not_found_previous_collection" if inst == "VJTI, Mumbai" else "not_collected", None)
        registry, hipo_status, hipo_file = registries[inst]

        w_file = f"openmeteo_weather_archive_{label}_{day}_{day}.json"
        aq_file = f"openmeteo_aq_{label}_{day}_{day}.json"
        if legacy and not read_archive(w_file):
            legacy_file = f"openmeteo_weather_archive_{legacy}_{day}_{day}.json"
            if read_archive(legacy_file):
                w_file = legacy_file
        if legacy and not read_archive(aq_file):
            legacy_file = f"openmeteo_aq_{legacy}_{day}_{day}.json"
            if read_archive(legacy_file):
                aq_file = legacy_file

        weather_raw, aq_raw = read_archive(w_file), read_archive(aq_file)
        weather_keys = {
            "Temperature_Max_C": "temperature_2m_max", "Temperature_Min_C": "temperature_2m_min",
            "Precipitation_mm": "precipitation_sum", "Weather_Code": "weather_code",
            "Wind_Speed_Max_kmh": "wind_speed_10m_max",
        }
        hourly_keys = {"PM2_5_ug_m3": "pm2_5", "PM10_ug_m3": "pm10", "Air_Quality_Index_US_AQI": "us_aqi"}
        weather, aq = dict.fromkeys(weather_keys), dict.fromkeys(hourly_keys)
        w_status = aq_status = "not_collected" if geo_status == "ok" else "skipped_no_verified_coordinates"
        if geo_status == "ok" and live:
            if not weather_raw:
                _, w_status = collector.fetch_weather_for_range(geo["Latitude"], geo["Longitude"], day, day, label)
                weather_raw = read_archive(w_file)
            if not aq_raw:
                _, aq_status = collector.fetch_air_quality_for_range(geo["Latitude"], geo["Longitude"], day, day, label)
                aq_raw = read_archive(aq_file)
        if weather_raw and geo_status == "ok":
            parsed = {}
            collector._parse_weather_daily(weather_raw["daily"], parsed)
            weather.update(parsed.get(day, {}))
            if weather.get("Temperature_Min_C") is not None and weather.get("Temperature_Max_C") is not None:
                if weather["Temperature_Min_C"] > weather["Temperature_Max_C"]:
                    weather["Temperature_Min_C"] = weather["Temperature_Max_C"] = None
            w_status = provider_status(weather)
        if aq_raw and geo_status == "ok":
            hourlies = aq_raw.get("hourly", aq_raw.get("sample_first_24h", {}))
            hour_indices = [i for i, ts in enumerate(hourlies.get("time", [])) if ts[:10] == day]
            for field, key in hourly_keys.items():
                series = hourlies.get(key, [])
                vals = [series[i] for i in hour_indices if i < len(series) and series[i] is not None and series[i] >= 0]
                if vals:
                    aq[field] = round(sum(vals) / len(vals), 1 if key == "us_aqi" else 2)
            aq_status = provider_status(aq)

        rows.append({
            "API_Record_ID": f"API_{label.upper()}_{day}", "Institution_Name": inst, "Campus": campus, "Date": day,
            **geo, **weather, **aq,
            **dict.fromkeys(["University_Official_Name", "University_Domain", "University_Webpage"]),
            **registry,
            "Nominatim_API_Status": geo_status, "Weather_API_Status": w_status, "AQ_API_Status": aq_status,
            "Hipo_API_Status": hipo_status, "Geocode_Source": geo_file if geo_status == "ok" else None,
            "Weather_Source": w_file if weather_raw and geo_status == "ok" else None,
            "Air_Quality_Source": aq_file if aq_raw and geo_status == "ok" else None,
            "Hipo_Source": hipo_file,
        })
    if not rows:
        raise ValueError("No reviewed campus-date keys are available.")
    result = pd.DataFrame(rows)
    # Archived API coverage is preserved if an offline rebuild follows an attempted live request.
    if not live and os.path.exists("data/api_dataset.csv"):
        previous = pd.read_csv("data/api_dataset.csv")
        if {"Campus", "Date"}.issubset(previous):
            previous = previous.set_index(["Campus", "Date"], verify_integrity=True)
            for i, row in result.iterrows():
                key = (row["Campus"], row["Date"])
                if key in previous.index:
                    for field in ("Nominatim_API_Status", "Weather_API_Status", "AQ_API_Status"):
                        if row[field] in {"not_collected", "skipped_no_verified_coordinates"}:
                            result.at[i, field] = previous.at[key, field]
    result.to_csv("data/api_dataset.csv", index=False)
    print(f"Saved {len(result)} requested campus-date records to data/api_dataset.csv.")
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Build the API dataset by replaying the request archive.")
    parser.add_argument("--live", action="store_true", help="Request only uncovered campus-dates from public providers.")
    run_collection_from_original(live=parser.parse_args().live)
