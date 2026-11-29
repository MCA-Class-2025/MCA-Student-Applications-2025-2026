"""Incremental API enrichment for Atlas Travel Intelligence.

Run as a script for a full batch, or call enrich_destination(city, country)
from the Streamlit dashboard to refresh only the selected destination.
"""
import argparse, json, time, hashlib, os, shutil, tempfile
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1] if Path(__file__).parent.name.lower() == "fusion" else Path(__file__).resolve().parent
DATA=ROOT/"data"; REPORTS=ROOT/"reports"; CACHE=DATA/"api_cache"
DATA.mkdir(exist_ok=True); REPORTS.mkdir(exist_ok=True); CACHE.mkdir(exist_ok=True)
INPUT=DATA/"travel_attractions_1500.csv"; CSV=DATA/"travel_attractions_enriched.csv"; OUTPUT=DATA/"travel_attractions_master.xlsx"
S=requests.Session(); S.headers.update({"User-Agent":"TravelDestinationIntelligence/1.1 (academic project)"})
TIMEOUT=20

def cached_get(key,url,params=None,ttl=1):
    raw=json.dumps([key,url,params],sort_keys=True,default=str).encode()
    path=CACHE/(hashlib.sha256(raw).hexdigest()+".json")
    if path.exists() and time.time()-path.stat().st_mtime<ttl*86400:
        try:return json.loads(path.read_text(encoding="utf-8")),"CACHED"
        except Exception:pass
    try:
        response=S.get(url,params=params,timeout=TIMEOUT); response.raise_for_status()
        payload=response.json(); path.write_text(json.dumps(payload,ensure_ascii=False),encoding="utf-8")
        return payload,"SUCCESS"
    except Exception as exc:return {},"ERROR: "+str(exc)[:220]

def avg(values):
    vals=[v for v in values if isinstance(v,(int,float)) and pd.notna(v)]
    return round(sum(vals)/len(vals),1) if vals else None

def get_weather(row):
    lat,lon=row.get("latitude"),row.get("longitude")
    if pd.isna(lat) or pd.isna(lon): return {},"SKIPPED: coordinates missing"
    p={"latitude":float(lat),"longitude":float(lon),"daily":"temperature_2m_max,temperature_2m_min,precipitation_probability_max","forecast_days":7,"timezone":"auto"}
    f,fs=cached_get("forecast","https://api.open-meteo.com/v1/forecast",p,1)
    end=date.today()-timedelta(days=1)
    hp={"latitude":float(lat),"longitude":float(lon),"start_date":(end-timedelta(days=29)).isoformat(),"end_date":end.isoformat(),"daily":"temperature_2m_mean,precipitation_sum","timezone":"auto"}
    h,hs=cached_get("history","https://archive-api.open-meteo.com/v1/archive",hp,30)
    fd=f.get("daily",{}); hd=h.get("daily",{})
    rain=[x for x in fd.get("precipitation_probability_max",[]) if x is not None]
    precip=[x for x in hd.get("precipitation_sum",[]) if x is not None]
    return {"forecast_avg_max_temp_c":avg(fd.get("temperature_2m_max",[])),"forecast_avg_min_temp_c":avg(fd.get("temperature_2m_min",[])),"forecast_max_rain_probability_pct":max(rain) if rain else None,"past_30d_avg_temp_c":avg(hd.get("temperature_2m_mean",[])),"past_30d_precipitation_mm":round(sum(precip),1) if precip else None},f"forecast={fs}; historical={hs}"

def get_wikipedia(name):
    if not name or pd.isna(name): return {},"SKIPPED: no name"
    data,status=cached_get("wikipedia","https://en.wikipedia.org/api/rest_v1/page/summary/"+quote(str(name).replace(" ","_"),safe=""),None,90)
    return {"wikipedia_title":data.get("title"),"wikipedia_summary":data.get("extract"),"wikipedia_url":data.get("content_urls",{}).get("desktop",{}).get("page")},status

def get_wikidata(df):
    if "wikidata_id" not in df: return {}
    ids=list(dict.fromkeys(str(v) for v in df.wikidata_id if pd.notna(v) and str(v).startswith("Q")))
    output={}
    for i in range(0,len(ids),40):
        batch=ids[i:i+40]
        data,status=cached_get("wikidata","https://www.wikidata.org/w/api.php",{"action":"wbgetentities","ids":"|".join(batch),"props":"labels|descriptions|claims","languages":"en","format":"json"},30)
        for qid,entity in data.get("entities",{}).items():
            claims=entity.get("claims",{})
            def claim(prop):
                try:return claims[prop][0]["mainsnak"]["datavalue"]["value"]
                except Exception:return None
            inception=claim("P571"); architect=claim("P84"); heritage=claim("P1435")
            output[qid]={"wikidata_description":entity.get("descriptions",{}).get("en",{}).get("value"),"inception_date":inception.get("time") if isinstance(inception,dict) else None,"architect_wikidata_id":architect.get("id") if isinstance(architect,dict) else None,"heritage_designation_wikidata_id":heritage.get("id") if isinstance(heritage,dict) else None,"official_website":claim("P856")}
        time.sleep(.1)
    return output

def country_enrichment(df):
    """Fetch currency and holiday information once per country, not per attraction."""
    result = {}
    if "country_iso2" not in df.columns:
        return result

    try:
        import pycountry
        from babel.numbers import get_territory_currencies
        currency_map = {}
        for country in pycountry.countries:
            found = get_territory_currencies(country.alpha_2, tender=True)
            if found:
                currency_map[country.alpha_2] = found[0]
    except Exception:
        currency_map = {}

    country_codes = sorted(set(str(x) for x in df.country_iso2.dropna() if str(x).strip()))
    for code in country_codes:
        currency = currency_map.get(code)
        rate = 1.0 if currency == "INR" else None
        fx_status = "NO_CURRENCY_MAPPING" if not currency else ("SUCCESS" if currency == "INR" else "NO_DATA")
        if currency and currency != "INR":
            # Primary source: Frankfurter. Some national currencies are not covered
            # by its reference dataset (for example ARS), so use a no-key fallback
            # only when the primary source has no usable rate.
            fx, fx_status = cached_get(
                "frankfurter", "https://api.frankfurter.dev/v1/latest",
                {"base": "INR", "symbols": currency}, 1
            )
            inverse = (fx.get("rates") or {}).get(currency)
            if inverse:
                rate = round(1 / float(inverse), 5)
            else:
                fallback, fallback_status = cached_get(
                    "currency_fallback",
                    "https://open.er-api.com/v6/latest/INR",
                    None, 1
                )
                fallback_inverse = (fallback.get("rates") or {}).get(currency)
                if fallback_inverse:
                    rate = round(1 / float(fallback_inverse), 5)
                    fx_status = "FALLBACK_" + str(fallback_status)
                else:
                    fx_status = "NO_DATA"

        year = date.today().year
        available, available_status = cached_get(
            "nager_available", "https://date.nager.at/api/v3/AvailableCountries", None, 7
        )
        supported = {x.get("countryCode") for x in available if isinstance(x, dict)} if isinstance(available, list) else set()
        if code not in supported:
            holiday_values = {
                "public_holidays_this_year": None, "next_public_holiday": None,
                "next_public_holiday_date": None, "holiday_api_status": "UNSUPPORTED_COUNTRY"
            }
        else:
            holidays, holiday_status = cached_get(
                "nager_date", f"https://date.nager.at/api/v3/PublicHolidays/{year}/{code}", None, 30
            )
            if isinstance(holidays, list):
                upcoming = sorted(
                    [item for item in holidays if item.get("date", "") >= date.today().isoformat()],
                    key=lambda item: item.get("date", "")
                )
                holiday_values = {
                    "public_holidays_this_year": len(holidays),
                    "next_public_holiday": ((upcoming[0].get("localName") or upcoming[0].get("name")) if upcoming else None),
                    "next_public_holiday_date": upcoming[0].get("date") if upcoming else None,
                    "holiday_api_status": holiday_status
                }
            else:
                holiday_values = {
                    "public_holidays_this_year": None, "next_public_holiday": None,
                    "next_public_holiday_date": None, "holiday_api_status": holiday_status
                }

        result[code] = {
            "currency_code": currency, "currency_inr_per_unit": rate,
            "frankfurter_status": (
                fx_status if rate is None or str(fx_status).startswith("FALLBACK_")
                else ("CACHED" if fx_status == "CACHED" else "SUCCESS")
            ),
            **holiday_values
        }
    return result

def _read_master():
    """Read the newest available master without preferring a stale CSV over Excel."""
    if OUTPUT.exists():
        try:
            return pd.read_excel(OUTPUT, sheet_name="Attractions")
        except Exception:
            pass
    if CSV.exists():
        return pd.read_csv(CSV, low_memory=False)
    if INPUT.exists():
        return pd.read_csv(INPUT, low_memory=False)
    raise FileNotFoundError(f"No attraction source found in {DATA}")


def _nonempty(value):
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return False
    return str(value).strip() not in ("", "nan", "None", "NaT")


def _merge_valid(old, new):
    """Only replace existing values when the new API response is meaningful."""
    result = old.copy()
    for col in new.columns:
        if col not in result.columns:
            result[col] = pd.NA
        incoming = new[col]
        valid = incoming.map(_nonempty)
        result.loc[valid.index[valid], col] = incoming.loc[valid]
    return result


def _save_master(df, new_logs):
    """Safely stage, verify and replace master files; never update CSV ahead of XLSX."""
    DATA.mkdir(exist_ok=True)
    REPORTS.mkdir(exist_ok=True)
    if "record_id" in df and df.record_id.duplicated().any():
        raise ValueError("Duplicate record_id detected; refusing to save fused data.")

    reference = pd.DataFrame([
        ["Open-Meteo", "One city-level 7-day forecast and previous 30-day weather summary"],
        ["Wikipedia REST", "Attraction summary and page URL"],
        ["Wikidata", "Description, inception, architect, heritage and official website"],
        ["Frankfurter", "Country-level indicative INR per currency unit"],
        ["Nager.Date", "Country-level public holidays for supported countries"],
    ], columns=["API", "Purpose"])

    old_sheets = {}
    old_logs = pd.DataFrame()
    if OUTPUT.exists():
        try:
            with pd.ExcelFile(OUTPUT, engine="openpyxl") as book:
                for sheet in book.sheet_names:
                    if sheet != "Attractions":
                        old_sheets[sheet] = pd.read_excel(book, sheet_name=sheet)
            old_logs = old_sheets.get("API_Log", pd.DataFrame())
        except PermissionError as exc:
            raise PermissionError(
                "The master Excel workbook is open or locked. Close travel_attractions_master.xlsx in Excel and retry. "
                "No master CSV or workbook was changed."
            ) from exc
        except Exception as exc:
            raise IOError(f"Could not safely read the existing master workbook: {exc}") from exc

    log_parts = [old_logs]
    standalone_log = REPORTS / "api_processing_log.csv"
    if standalone_log.exists():
        try:
            log_parts.append(pd.read_csv(standalone_log, low_memory=False))
        except Exception:
            pass
    log_parts.append(pd.DataFrame(new_logs))
    logs = pd.concat(log_parts, ignore_index=True, sort=False)
    if not logs.empty:
        logs = logs.drop_duplicates(keep="last")
    old_sheets["API_Log"] = logs
    old_sheets["API_Reference"] = reference

    # Stage all files in the same directories so os.replace remains atomic.
    xlsx_fd, xlsx_name = tempfile.mkstemp(prefix="atlas_master_", suffix=".xlsx", dir=DATA)
    csv_fd, csv_name = tempfile.mkstemp(prefix="atlas_data_", suffix=".csv", dir=DATA)
    log_fd, log_name = tempfile.mkstemp(prefix="atlas_log_", suffix=".csv", dir=REPORTS)
    os.close(xlsx_fd); os.close(csv_fd); os.close(log_fd)
    xlsx_tmp, csv_tmp, log_tmp = Path(xlsx_name), Path(csv_name), Path(log_name)

    # Backups support rollback if a later replacement fails.
    backups = {}
    try:
        with pd.ExcelWriter(xlsx_tmp, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="Attractions", index=False)
            for sheet_name, sheet_df in old_sheets.items():
                safe_name = str(sheet_name)[:31]
                if safe_name != "Attractions":
                    (sheet_df if isinstance(sheet_df, pd.DataFrame) else pd.DataFrame()).to_excel(
                        writer, sheet_name=safe_name, index=False
                    )
        df.to_csv(csv_tmp, index=False)
        logs.to_csv(log_tmp, index=False)

        # Verify the staged workbook before touching either master.
        check = pd.read_excel(xlsx_tmp, sheet_name="Attractions", usecols=["record_id"])
        if len(check) != len(df) or check.record_id.duplicated().any():
            raise IOError("Staged Excel verification failed; original master files were left untouched.")

        for target in (OUTPUT, CSV, REPORTS / "api_processing_log.csv"):
            if target.exists():
                backup = target.with_name(target.name + ".atlas_backup")
                shutil.copy2(target, backup)
                backups[target] = backup

        # Excel first: if the workbook is open/locked, this fails before CSV is replaced.
        os.replace(xlsx_tmp, OUTPUT)
        os.replace(csv_tmp, CSV)
        os.replace(log_tmp, REPORTS / "api_processing_log.csv")

        # Verify both masters after replacement.
        verify_xlsx = pd.read_excel(OUTPUT, sheet_name="Attractions", usecols=["record_id"])
        verify_csv = pd.read_csv(CSV, usecols=["record_id"])
        if (len(verify_xlsx) != len(df) or len(verify_csv) != len(df)
                or verify_xlsx.record_id.duplicated().any()
                or verify_csv.record_id.duplicated().any()):
            raise IOError("Post-save verification failed; restoring the previous master files.")
    except PermissionError as exc:
        # Roll back anything already replaced. If Excel has the workbook open,
        # the first replace fails and the original CSV remains untouched.
        for target, backup in backups.items():
            if backup.exists():
                try: os.replace(backup, target)
                except OSError: pass
        raise PermissionError(
            "Excel is locking travel_attractions_master.xlsx. Close the workbook and retry. "
            "The previous master files have been preserved."
        ) from exc
    except Exception:
        for target, backup in backups.items():
            if backup.exists():
                try: os.replace(backup, target)
                except OSError: pass
        raise
    finally:
        for temp_path in (xlsx_tmp, csv_tmp, log_tmp):
            try: temp_path.unlink(missing_ok=True)
            except OSError: pass
        for backup in backups.values():
            try: backup.unlink(missing_ok=True)
            except OSError: pass

def _status_label(status):
    return str(status or "NO_DATA")


def enrich_destination(city, country=None, include_country=True):
    """Refresh only matching catalogue records; return (updated_df, logs, count).

    The five providers are represented explicitly in per-record fields and in an
    append-only API_Log. Existing successful values survive empty/error responses.
    """
    full = _read_master()
    if "city_en" not in full.columns:
        raise ValueError("Dataset has no city_en column")
    mask = full.city_en.astype("string").str.casefold().eq(str(city).strip().casefold())
    if country and "country_en" in full.columns:
        mask &= full.country_en.astype("string").str.casefold().eq(str(country).strip().casefold())
    idx = full.index[mask]
    if len(idx) == 0:
        return full, [], 0

    subset = full.loc[idx].copy()
    logs = []
    now = pd.Timestamp.now().isoformat(timespec="seconds")

    # Wikidata is fetched in batches, then assigned back to each catalogue record.
    wd = get_wikidata(subset)
    for col in ["wikidata_description", "inception_date", "architect_wikidata_id",
                "heritage_designation_wikidata_id", "official_website"]:
        values = []
        for _, row in subset.iterrows():
            val = wd.get(str(row.get("wikidata_id")), {}).get(col)
            values.append(val)
        subset[col] = values
    # Batch-level Wikidata status is reflected per record.
    for _, row in subset.iterrows():
        qid = str(row.get("wikidata_id", ""))
        logs.append({"run_at": now, "record_id": row.get("record_id"), "attraction": row.get("name_en"),
                     "city": city, "country": country, "api_name": "Wikidata",
                     "status": "SUCCESS" if wd.get(qid) else "NO_DATA"})

    # Wikipedia is attraction-level, so each attraction gets its own summary.
    wiki_rows = []
    for _, row in subset.iterrows():
        w, ws = get_wikipedia(row.get("name_en"))
        wiki_rows.append(w)
        logs.append({"run_at": now, "record_id": row.get("record_id"), "attraction": row.get("name_en"),
                     "city": city, "country": country, "api_name": "Wikipedia REST", "status": _status_label(ws),
                     "details": w.get("wikipedia_url")})
        time.sleep(.03)
    wiki_part = pd.DataFrame(wiki_rows, index=subset.index)
    for col in wiki_part.columns:
        if col not in subset.columns: subset[col] = pd.NA
        valid = wiki_part[col].map(_nonempty)
        subset.loc[valid.index[valid], col] = wiki_part.loc[valid, col]

    # Open-Meteo is CITY-level: use the median attraction coordinates as a
    # representative city-centre point, call forecast/archive once, then attach
    # the same city weather snapshot to each attraction row for filtering/export.
    coordinate_rows = subset[["latitude", "longitude"]].apply(pd.to_numeric, errors="coerce").dropna()
    if not coordinate_rows.empty:
        city_point = {"latitude": float(coordinate_rows.latitude.median()),
                      "longitude": float(coordinate_rows.longitude.median())}
        city_weather, weather_status = get_weather(city_point)
        for col, value in city_weather.items():
            if col not in subset.columns: subset[col] = pd.NA
            if _nonempty(value): subset[col] = value
    else:
        city_weather, weather_status = {}, "SKIPPED: city coordinates missing"
    subset["open_meteo_status"] = _status_label(weather_status)
    logs.append({"run_at": now, "record_id": None, "attraction": None,
                 "city": city, "country": country, "api_name": "Open-Meteo",
                 "status": _status_label(weather_status),
                 "details": "One city-level forecast and 30-day history using median attraction coordinates"})

    if include_country:
        # Country-level sources are called once per country and copied to each matching row.
        country_data = country_enrichment(subset)
        for code, values in country_data.items():
            cm = subset.country_iso2.astype(str).eq(str(code))
            for col, val in values.items():
                if col not in subset.columns: subset[col] = pd.NA
                if _nonempty(val): subset.loc[cm, col] = val
            # These are country-level providers. Store their result on each matching
            # attraction row for convenient filtering, but create only ONE audit-log
            # entry per country/currency instead of repeating it for every attraction.
            subset.loc[cm, "frankfurter_status"] = _status_label(values.get("frankfurter_status", "NO_DATA"))
            subset.loc[cm, "nager_date_status"] = _status_label(values.get("holiday_api_status", "NO_DATA"))
            country_code = str(code)
            country_name = str(subset.loc[cm, "country_en"].dropna().iloc[0]) if "country_en" in subset and not subset.loc[cm, "country_en"].dropna().empty else country
            logs.append({"run_at": now, "record_id": None, "attraction": None,
                         "city": None, "country": country_name, "country_iso2": country_code,
                         "api_name": "Frankfurter",
                         "status": _status_label(values.get("frankfurter_status", "NO_DATA"))})
            logs.append({"run_at": now, "record_id": None, "attraction": None,
                         "city": None, "country": country_name, "country_iso2": country_code,
                         "api_name": "Nager.Date",
                         "status": _status_label(values.get("holiday_api_status", "NO_DATA"))})
    # Per-provider status columns make the source of each field visible in the UI.
    log_frame = pd.DataFrame(logs)
    status_map = {"Wikidata": "wikidata_status", "Wikipedia REST": "wikipedia_status"}
    for api, col in status_map.items():
        if col not in subset.columns: subset[col] = pd.NA
        api_logs = log_frame[log_frame.api_name == api] if not log_frame.empty else pd.DataFrame()
        if not api_logs.empty:
            by_id = api_logs.drop_duplicates("record_id", keep="last").set_index("record_id").status
            subset[col] = subset.record_id.map(by_id).combine_first(subset[col] if col in subset else pd.Series(index=subset.index, dtype=object))
    subset["api_last_fetched_at"] = now

    # Merge only valid incoming cells into the master; all other records remain untouched.
    existing = full.loc[idx].copy()
    merged = _merge_valid(existing, subset)
    for col in merged.columns:
        if col not in full.columns: full[col] = pd.NA
    full.loc[idx, merged.columns] = merged
    _save_master(full, logs)
    return full, logs, len(idx)


def enrich_country(country):
    """Refresh all catalogue cities in a country, while calling country APIs once."""
    full = _read_master()
    if "country_en" not in full.columns or "city_en" not in full.columns:
        raise ValueError("Dataset must contain country_en and city_en columns")
    country_mask = full.country_en.astype("string").str.casefold().eq(str(country).strip().casefold())
    country_rows = full.loc[country_mask].copy()
    if country_rows.empty:
        return full, [], 0

    all_logs = []
    updated_count = 0
    for city in country_rows.city_en.dropna().astype(str).drop_duplicates().tolist():
        _, logs, count = enrich_destination(city, country, include_country=False)
        all_logs.extend(logs)
        updated_count += count

    # Currency and holidays are fetched once for the country and propagated to its rows.
    full = _read_master()
    country_rows = full.loc[country_mask].copy()
    country_values = country_enrichment(country_rows)
    now = pd.Timestamp.now().isoformat(timespec="seconds")
    for code, values in country_values.items():
        cm = country_rows.country_iso2.astype(str).eq(str(code))
        for col, value in values.items():
            if col not in full.columns:
                full[col] = pd.NA
            if _nonempty(value):
                full.loc[country_rows.index[cm], col] = value
        country_name = str(country_rows.loc[cm, "country_en"].dropna().iloc[0]) if not country_rows.loc[cm, "country_en"].dropna().empty else str(country)
        all_logs.append({"run_at": now, "record_id": None, "attraction": None, "city": None,
                         "country": country_name, "country_iso2": str(code),
                         "api_name": "Frankfurter", "status": _status_label(values.get("frankfurter_status"))})
        all_logs.append({"run_at": now, "record_id": None, "attraction": None, "city": None,
                         "country": country_name, "country_iso2": str(code),
                         "api_name": "Nager.Date", "status": _status_label(values.get("holiday_api_status"))})
    _save_master(full, all_logs[-2:] if all_logs else [])
    return _read_master(), all_logs, updated_count

def enrich(limit=None):
    """Batch enrichment with one weather retrieval per city and country APIs per country."""
    if CSV.exists() or OUTPUT.exists():
        full = _read_master()
    elif INPUT.exists():
        full = pd.read_csv(INPUT, low_memory=False)
    else:
        raise FileNotFoundError(f"Missing {INPUT}")

    df = full.head(limit).copy() if limit else full.copy()
    now = pd.Timestamp.now().isoformat(timespec="seconds")

    wd = get_wikidata(df)
    for col in ["wikidata_description", "inception_date", "architect_wikidata_id",
                "heritage_designation_wikidata_id", "official_website"]:
        df[col] = [wd.get(str(q), {}).get(col) for q in df.get("wikidata_id", pd.Series(index=df.index, dtype=object))]

    logs = []
    wiki_rows = []
    for _, row in df.iterrows():
        wiki, wiki_status = get_wikipedia(row.get("name_en"))
        wiki_rows.append(wiki)
        logs.append({"run_at": now, "record_id": row.get("record_id"), "attraction": row.get("name_en"),
                     "city": row.get("city_en"), "country": row.get("country_en"),
                     "api_name": "Wikipedia REST", "status": _status_label(wiki_status),
                     "details": wiki.get("wikipedia_url")})
    wiki_frame = pd.DataFrame(wiki_rows, index=df.index)
    for col in wiki_frame.columns:
        if col not in df.columns: df[col] = pd.NA
        valid = wiki_frame[col].map(_nonempty)
        df.loc[valid.index[valid], col] = wiki_frame.loc[valid, col]

    # Group by city + country so weather is fetched once for each represented city.
    group_cols = [c for c in ["country_en", "city_en"] if c in df.columns]
    if group_cols:
        for key, group in df.groupby(group_cols, dropna=False):
            coords = group[["latitude", "longitude"]].apply(pd.to_numeric, errors="coerce").dropna()
            city_weather, weather_status = ({}, "SKIPPED: city coordinates missing")
            if not coords.empty:
                city_point = {"latitude": float(coords.latitude.median()),
                              "longitude": float(coords.longitude.median())}
                city_weather, weather_status = get_weather(city_point)
                for col, value in city_weather.items():
                    if col not in df.columns: df[col] = pd.NA
                    if _nonempty(value): df.loc[group.index, col] = value
            city_value = group.iloc[0].get("city_en")
            country_value = group.iloc[0].get("country_en")
            df.loc[group.index, "open_meteo_status"] = _status_label(weather_status)
            logs.append({"run_at": now, "record_id": None, "attraction": None,
                         "city": city_value, "country": country_value,
                         "api_name": "Open-Meteo", "status": _status_label(weather_status),
                         "details": "One city-level forecast and 30-day history"})
    # Country-level currency and holiday data are fetched once per country.
    country_values = country_enrichment(df)
    for code, values in country_values.items():
        if "country_iso2" not in df.columns: continue
        mask = df.country_iso2.astype(str).eq(str(code))
        for col, value in values.items():
            if col not in df.columns: df[col] = pd.NA
            if _nonempty(value): df.loc[mask, col] = value
        country_name = str(df.loc[mask, "country_en"].dropna().iloc[0]) if "country_en" in df and not df.loc[mask, "country_en"].dropna().empty else str(code)
        logs.append({"run_at": now, "record_id": None, "attraction": None, "city": None,
                     "country": country_name, "country_iso2": str(code),
                     "api_name": "Frankfurter", "status": _status_label(values.get("frankfurter_status"))})
        logs.append({"run_at": now, "record_id": None, "attraction": None, "city": None,
                     "country": country_name, "country_iso2": str(code),
                     "api_name": "Nager.Date", "status": _status_label(values.get("holiday_api_status"))})

    for col in df.columns:
        if col not in full.columns: full[col] = pd.NA
    full.loc[df.index, df.columns] = df
    _save_master(full, logs)
    return full, pd.DataFrame(logs)

if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--limit",type=int,default=50); parser.add_argument("--all",action="store_true"); args=parser.parse_args()
    enrich(None if args.all else max(1,args.limit))
