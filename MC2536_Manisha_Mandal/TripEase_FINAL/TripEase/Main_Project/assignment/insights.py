from __future__ import annotations

import pandas as pd

from assignment.common import (
    FINAL_FILE, GEO_FUSED_FILE, ORIGINAL_FILE, REPORTS, WEATHER_FUSED_FILE,
    ensure_dirs, normalize_key, read_csv_safely,
)


def main() -> int:
    ensure_dirs()
    df = read_csv_safely(ORIGINAL_FILE).loc[:, lambda x: ~x.columns.astype(str).str.match(r"^Unnamed:")].copy()
    rating = pd.to_numeric(df.get("Google review rating"), errors="coerce")
    fee = pd.to_numeric(df.get("Entrance Fee in INR"), errors="coerce")
    duration = pd.to_numeric(df.get("time needed to visit in hrs"), errors="coerce")
    city_counts = df["City"].value_counts(dropna=True)
    type_counts = df["Type"].value_counts(dropna=True) if "Type" in df else pd.Series(dtype=int)
    best_time = df["Best Time to visit"].value_counts(dropna=True) if "Best Time to visit" in df else pd.Series(dtype=int)
    findings: list[dict[str, str]] = []

    city_labels = int(df["City"].nunique())
    city_keys = int(df["City"].map(normalize_key).nunique())
    findings.append({"finding": "Dataset coverage", "evidence": f"{len(df)} attraction records cover {city_labels} distinct raw City labels and {df['State'].nunique()} states; normalizing case and punctuation gives {city_keys} city keys.", "interpretation": "The City field repeats because each row is an attraction. One case-only variant (Dalhousie/dalhousie) collapses to the same normalized key, so the API collector requests one observation for the normalized location."})
    if city_labels != city_keys:
        findings.append({"finding": "City labels need normalization", "evidence": f"There are {city_labels} exact City labels but {city_keys} normalized City keys. The difference is caused by case-only spelling variants.", "interpretation": "Normalize City values before an API join to avoid duplicate weather requests for the same location and accidental many-to-many joins."})
    if not rating.dropna().empty:
        findings.append({"finding": "Visitor ratings", "evidence": f"Mean rating {rating.mean():.2f}/5; median {rating.median():.2f}; {int((rating >= 4.0).sum())} of {int(rating.notna().sum())} rated attractions are at least 4.0.", "interpretation": "Ratings are generally concentrated in the higher part of the 5-point scale; use rating as a popularity proxy, not as a verified measure of visitor volume."})
    if not fee.dropna().empty:
        q1, q3 = fee.quantile([.25, .75]); upper = q3 + 1.5 * (q3-q1)
        findings.append({"finding": "Entrance fees are uneven", "evidence": f"Median fee ₹{fee.median():,.0f}; mean ₹{fee.mean():,.0f}; maximum ₹{fee.max():,.0f}; IQR upper fence ₹{upper:,.0f}; {int((fee > upper).sum())} rows lie above the IQR fence.", "interpretation": "A small number of high-fee attractions may pull the mean upward. IQR flags candidates for inspection; an expensive ticket is not automatically an error."})
        findings.append({"finding": "Free-entry attractions", "evidence": f"{int((fee == 0).sum())} records have an entrance fee of ₹0 among {int(fee.notna().sum())} non-missing fee records.", "interpretation": "Cost-aware itinerary planning should distinguish free attractions from paid attractions instead of treating all entrance fees as positive prices."})
    if not city_counts.empty:
        findings.append({"finding": "Attractions are not evenly distributed by city", "evidence": f"{city_counts.index[0]} has the largest number of listed attractions ({int(city_counts.iloc[0])}); average is {len(df)/city_keys:.2f} records per normalized city key.", "interpretation": "The attraction catalogue is unevenly sampled across cities; comparisons of city totals should account for dataset coverage."})
    if not type_counts.empty:
        findings.append({"finding": "Most common attraction type", "evidence": f"{type_counts.index[0]} is the most common type ({int(type_counts.iloc[0])} records; {type_counts.iloc[0]/len(df)*100:.1f}% of rows).", "interpretation": "Recommendations based only on frequency may over-represent this attraction type; use the user's interests and ratings alongside counts."})
    if not best_time.empty:
        findings.append({"finding": "Preferred visit-time category", "evidence": f"{best_time.index[0]} is the most frequent 'Best Time to visit' label ({int(best_time.iloc[0])} records).", "interpretation": "The time label can support rough itinerary scheduling, but it is a category from the source dataset rather than live crowd or opening-hour information."})
    if GEO_FUSED_FILE.exists():
        geo = read_csv_safely(GEO_FUSED_FILE)
        if {"Google review rating", "google_rating_2"}.issubset(geo.columns):
            a = pd.to_numeric(geo["Google review rating"], errors="coerce")
            b = pd.to_numeric(geo["google_rating_2"], errors="coerce")
            comparable = a.notna() & b.notna()
            conflicts = comparable & ((a-b).abs() > 0.01)
            findings.append({"finding": "Rating sources disagree on some attractions", "evidence": f"{int(conflicts.sum())} of {int(comparable.sum())} comparable rating pairs differ by more than 0.01 in the existing Geoapify-enriched file.", "interpretation": "Keep both source values or document a preferred source; do not silently overwrite one rating with the other."})
        if {"Entrance Fee in INR", "price_fare_2"}.issubset(geo.columns):
            a = pd.to_numeric(geo["Entrance Fee in INR"], errors="coerce")
            b = pd.to_numeric(geo["price_fare_2"], errors="coerce")
            comparable = a.notna() & b.notna()
            conflicts = comparable & ((a-b).abs() > 0.01)
            findings.append({"finding": "Entrance-fee sources disagree on some attractions", "evidence": f"{int(conflicts.sum())} of {int(comparable.sum())} comparable fee pairs differ by more than 0.01 in the existing Geoapify-enriched file.", "interpretation": "Fees may differ by date, ticket category or source. Preserve provenance and verify large discrepancies before itinerary cost calculations."})
        if {"lat", "lon"}.issubset(geo.columns):
            coord = geo[["lat", "lon"]].notna().all(axis=1)
            findings.append({"finding": "Geoapify added geographic coverage", "evidence": f"{int(coord.sum())} of {len(geo)} attraction rows have both latitude and longitude ({coord.mean()*100:.1f}%).", "interpretation": "Coordinates enable map display, distance calculations and weather lookup; one or more rows may remain without coordinates and should be kept visible in the quality report."})
    if WEATHER_FUSED_FILE.exists():
        weather = read_csv_safely(WEATHER_FUSED_FILE)
        if "weather_api_matched" in weather.columns:
            matched = weather["weather_api_matched"].fillna(False).astype(bool)
            findings.append({"finding": "Weather API match coverage", "evidence": f"{int(matched.sum())} of {len(weather)} attraction rows matched a city-level weather record ({matched.mean()*100:.1f}%).", "interpretation": "Weather can enrich attraction analysis at city level, but each city's current weather snapshot is shared across that city's listed attractions and is not attraction-specific."})
        if "temperature_c" in weather.columns:
            temp = pd.to_numeric(weather["temperature_c"], errors="coerce")
            good = weather.loc[temp.notna(), ["City"]].copy(); good["temperature_c"] = temp.dropna().values
            if len(good):
                hottest = good.loc[good.temperature_c.idxmax()]
                findings.append({"finding": "Weather variation across cities", "evidence": f"Highest captured temperature was {hottest.temperature_c:.1f}°C in {hottest.City} at collection time.", "interpretation": "Weather-aware itinerary suggestions can avoid assuming that all Indian destinations have the same conditions; the observation is a time-specific snapshot, not a forecast."})

    pd.DataFrame(findings).to_csv(REPORTS / "insights.csv", index=False, encoding="utf-8-sig")
    lines = ["# TripEase – Data Insights", "", "These findings are calculated from the CSV files bundled in this project. Weather-specific findings appear after `api_data.csv` has been collected and fused.", ""]
    for i, row in enumerate(findings, 1):
        lines += [f"## {i}. {row['finding']}", f"**Evidence:** {row['evidence']}", f"**Interpretation:** {row['interpretation']}", ""]
    (REPORTS / "insights.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {len(findings)} evidence-based findings to {REPORTS / 'insights.md'}")
    if len(findings) < 5:
        print("NOTE: Some expected insight categories were not present in the source file.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
