"""Reproducible TripEase dataset preparation.

Uses the bundled source CSVs only. No API records are fabricated. Missing or
geographically implausible coordinates remain null and are reported.
Run from Main_Project: python -m assignment.prepare_project_data
"""
from __future__ import annotations
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PROJECT = ROOT.parent
FUSION = PROJECT / "fusion"
ORIGINAL = FUSION / "Original_Datasets"
CLEANED = FUSION / "Cleaned_Datasets"
FUSED = FUSION / "Fused_Datasets"

def read_csv(path: Path) -> pd.DataFrame:
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return pd.read_csv(path, encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise UnicodeError(f"Unable to decode {path}")

def clean_text(df: pd.DataFrame) -> pd.DataFrame:
    x = df.copy()
    x = x.loc[:, ~x.columns.astype(str).str.match(r"^Unnamed:")]
    x.columns = [str(c).strip() for c in x.columns]
    for col in x.select_dtypes(include="object"):
        x[col] = x[col].map(lambda v: v.strip() if isinstance(v, str) else v)
        x[col] = x[col].replace({"": pd.NA, "None": pd.NA, "nan": pd.NA})
    return x

def clean_attractions(df: pd.DataFrame) -> pd.DataFrame:
    x = clean_text(df)
    numeric = ["Establishment Year", "time needed to visit in hrs",
               "Google review rating", "Entrance Fee in INR",
               "Number of google review in lakhs"]
    for c in numeric:
        if c in x:
            x[c] = pd.to_numeric(x[c], errors="coerce")
    if "Google review rating" in x:
        x.loc[~x["Google review rating"].between(0, 5), "Google review rating"] = pd.NA
    if "Entrance Fee in INR" in x:
        x.loc[x["Entrance Fee in INR"] < 0, "Entrance Fee in INR"] = pd.NA
    if "time needed to visit in hrs" in x:
        x.loc[x["time needed to visit in hrs"] < 0, "time needed to visit in hrs"] = pd.NA
    # The source is attraction-level; retain records with a name, do not impute.
    if "Name" in x:
        x = x.dropna(subset=["Name"])
        x = x.drop_duplicates(subset=["State", "City", "Name"], keep="first")
    return x.reset_index(drop=True)

def clean_places(df: pd.DataFrame) -> pd.DataFrame:
    x = clean_text(df)
    for c in ["latitude", "longitude", "google_rating", "price_fare"]:
        if c in x: x[c] = pd.to_numeric(x[c], errors="coerce")
    if "google_rating" in x:
        x.loc[~x.google_rating.between(0, 5), "google_rating"] = pd.NA
    if "price_fare" in x:
        x.loc[x.price_fare < 0, "price_fare"] = pd.NA
    if {"latitude", "longitude"}.issubset(x.columns):
        valid = x.latitude.between(6, 38) & x.longitude.between(68, 98)
        x.loc[~valid, ["latitude", "longitude"]] = pd.NA
    if "popular_destination" in x:
        x = x.dropna(subset=["popular_destination"])
        x = x.drop_duplicates(subset=["state", "city", "popular_destination"], keep="first")
    return x.reset_index(drop=True)

def main() -> int:
    for p in (ORIGINAL, CLEANED, FUSED): p.mkdir(parents=True, exist_ok=True)
    raw_attractions = read_csv(ORIGINAL / "Top Indian Places to Visit.csv")
    raw_places = read_csv(ORIGINAL / "places.csv")
    attractions = clean_attractions(raw_attractions)
    places = clean_places(raw_places)
    attractions.to_csv(CLEANED / "cleaned_original_dataset.csv", index=False, encoding="utf-8-sig")
    places.to_csv(CLEANED / "cleaned_places_dataset.csv", index=False, encoding="utf-8-sig")

    # Validate both existing fusion tables and strip export-index columns.
    for fusion_name in ("fused_dataset.csv", "fused_dataset_geoapify.csv"):
        fusion_file = FUSED / fusion_name
        if fusion_file.exists():
            fusion_table = clean_text(read_csv(fusion_file))
            if {"lat", "lon"}.issubset(fusion_table.columns):
                fusion_table["lat"] = pd.to_numeric(fusion_table["lat"], errors="coerce")
                fusion_table["lon"] = pd.to_numeric(fusion_table["lon"], errors="coerce")
                valid = fusion_table["lat"].between(6, 38) & fusion_table["lon"].between(68, 98)
                fusion_table.loc[~valid, ["lat", "lon"]] = pd.NA
            fusion_table.to_csv(fusion_file, index=False, encoding="utf-8-sig")
    fused_path = FUSED / "fused_dataset_geoapify.csv"
    if fused_path.exists():
        fused = clean_text(read_csv(fused_path))
        if {"lat", "lon"}.issubset(fused.columns):
            fused["lat"] = pd.to_numeric(fused["lat"], errors="coerce")
            fused["lon"] = pd.to_numeric(fused["lon"], errors="coerce")
            valid = fused["lat"].between(6, 38) & fused["lon"].between(68, 98)
            fused.loc[~valid, ["lat", "lon"]] = pd.NA
        fused.to_csv(fused_path, index=False, encoding="utf-8-sig")

    # Build the normalized application dataset from the fused attraction table.
    if fused_path.exists():
        src = read_csv(fused_path)
        src = clean_text(src)
        def col(name, fallback=None):
            if name in src: return src[name]
            return fallback if fallback is not None else pd.Series(pd.NA, index=src.index)
        out = pd.DataFrame({
            "destination_id": [f"D{i:04d}" for i in range(1, len(src)+1)],
            "destination": col("City").fillna("").astype(str).str.strip(),
            "country": "India", "currency": "INR",
            "lat": pd.to_numeric(col("lat"), errors="coerce"),
            "lon": pd.to_numeric(col("lon"), errors="coerce"),
            "item_type": "Attraction",
            "item_id": [f"I{i:04d}" for i in range(1, len(src)+1)],
            "name": col("Name").fillna("").astype(str).str.strip(),
            "category": col("interest").fillna(col("Significance")).fillna("Tourist Attraction"),
            "subcategory": col("Type").fillna("Attraction"),
            "rating": pd.to_numeric(col("google_rating_2").fillna(col("Google review rating")), errors="coerce"),
            "price_per_person": pd.to_numeric(col("price_fare_2").fillna(col("Entrance Fee in INR")), errors="coerce"),
            "price_unit": "INR_per_person",
            "avg_duration_hours": pd.to_numeric(col("time needed to visit in hrs"), errors="coerce"),
            "tags": col("interest").fillna("").astype(str) + ", " + col("Type").fillna("").astype(str) + ", " + col("Significance").fillna("").astype(str) + ", " + col("Best Time to visit").fillna("").astype(str),
            "address": col("City").fillna("").astype(str) + ", " + col("State").fillna("").astype(str) + ", India",
            "source": "Bundled attraction dataset + bundled places dataset + existing Geoapify enrichment"
        })
        out.loc[~out["rating"].between(0, 5), "rating"] = pd.NA
        out.loc[out["price_per_person"] < 0, "price_per_person"] = pd.NA
        out.loc[out["avg_duration_hours"] < 0, "avg_duration_hours"] = pd.NA
        out = out.drop_duplicates(subset=["item_id", "name"])
        out.to_csv(FUSED / "final_dataset.csv", index=False, encoding="utf-8-sig")
        # Keep the application's runtime copy synchronized with the reproducible fused output.
        out.to_csv(DATA / "final_dataset.csv", index=False, encoding="utf-8-sig")

    print(f"Cleaned attractions: {len(attractions)} rows")
    print(f"Cleaned places: {len(places)} rows")
    print(f"Fused application dataset: {len(out) if fused_path.exists() else 0} rows")
    print("Invalid or missing coordinates were retained as null, not guessed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
