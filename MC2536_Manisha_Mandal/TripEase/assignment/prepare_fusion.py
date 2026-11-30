from __future__ import annotations

import json
from datetime import datetime, timezone

import pandas as pd

from assignment.common import (
    API_FILE, DATA, ORIGINAL_FILE, REPORTS, WEATHER_FUSED_FILE,
    clean_frame, ensure_dirs, normalize_key, read_csv_safely,
)


def main() -> int:
    ensure_dirs()
    if not ORIGINAL_FILE.exists():
        raise FileNotFoundError(f"Original dataset missing: {ORIGINAL_FILE}")
    original = clean_frame(read_csv_safely(ORIGINAL_FILE))
    if "City" not in original.columns:
        raise ValueError("Original dataset has no City column")
    original_city_labels = int(original["City"].nunique(dropna=True))
    original.to_csv(DATA / "cleaned_original_dataset.csv", index=False, encoding="utf-8-sig")
    original["_city_key"] = original["City"].map(normalize_key)
    original = original[original["_city_key"].ne("")].copy()
    normalized_city_keys = int(original["_city_key"].nunique())
    collisions = {}
    for key, group in original.groupby("_city_key"):
        labels = sorted(group["City"].dropna().astype(str).unique())
        if len(labels) > 1:
            collisions[key] = labels

    original_city_count = int(original["_city_key"].nunique())
    report: dict[str, object] = {
        "join_key": "City",
        "join_type": "left join (many original attractions to one weather row per city)",
        "original_records": int(len(original)),
        "original_unique_city_labels_exact": original_city_labels,
        "original_unique_cities": original_city_count,
        "original_normalized_city_keys": normalized_city_keys,
        "city_label_normalization_collisions": collisions,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    if not API_FILE.exists():
        print("Cleaned original data saved. Weather fusion was not run because data/api_data.csv does not exist yet.")
        print("Run: python -m assignment.collect_weather")
        return 0

    api = clean_frame(read_csv_safely(API_FILE))
    if "City" not in api.columns:
        raise ValueError("data/api_data.csv must contain a City column")
    api["_city_key"] = api["City"].map(normalize_key)
    api = api[api["_city_key"].ne("")].copy()
    duplicate_api_keys = int(api["_city_key"].duplicated(keep=False).sum())
    if duplicate_api_keys:
        # Prefer the most recent observation per city when a file contains resume duplicates.
        sort_col = "observed_at_utc" if "observed_at_utc" in api.columns else None
        if sort_col:
            api = api.sort_values(sort_col)
        api = api.drop_duplicates(subset="_city_key", keep="last")

    api_cols = [c for c in api.columns if c not in {"City", "State", "_city_key"}]
    collisions = [c for c in api_cols if c in original.columns]
    api = api.rename(columns={c: f"api_{c}" for c in collisions})
    api_cols = [f"api_{c}" if c in collisions else c for c in api_cols]
    right = api[["_city_key", "City", *api_cols]].copy()
    right = right.rename(columns={"City": "api_City"})

    fused = original.merge(right, on="_city_key", how="left", validate="many_to_one", indicator=True)
    fused["weather_api_matched"] = fused["_merge"].eq("both")
    matched_original_records = int(fused["weather_api_matched"].sum())
    unmatched_original_records = int((~fused["weather_api_matched"]).sum())
    matched_cities = int(fused.loc[fused["weather_api_matched"], "_city_key"].nunique())
    api_cities_not_in_original = int((~right["_city_key"].isin(original["_city_key"])).sum())
    fused = fused.drop(columns=["_merge", "_city_key"])
    fused.to_csv(WEATHER_FUSED_FILE, index=False, encoding="utf-8-sig")

    report.update({
        "api_records_after_deduplication": int(len(api)),
        "api_unique_cities": int(api["_city_key"].nunique()),
        "duplicate_api_city_keys_before_deduplication": duplicate_api_keys,
        "matched_original_records": matched_original_records,
        "unmatched_original_records": unmatched_original_records,
        "matched_cities": matched_cities,
        "unmatched_original_cities": int(original_city_count - matched_cities),
        "api_cities_not_in_original": api_cities_not_in_original,
        "lost_original_records": int(len(original) - len(fused)),
        "added_records_from_join": int(len(fused) - len(original)),
        "fused_records": int(len(fused)),
        "fused_columns": int(len(fused.columns)),
        "join_key_note": "City is repeated in the attraction table because each row represents a place. The API table is reduced to one weather snapshot per City, so the relationship is many-to-one.",
    })
    with open(REPORTS / "fusion_validation.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    pd.DataFrame([
        {"metric": k, "value": v} for k, v in report.items() if isinstance(v, (int, float, str))
    ]).to_csv(REPORTS / "fusion_validation.csv", index=False, encoding="utf-8-sig")
    print(f"Weather-fused dataset saved: {WEATHER_FUSED_FILE}")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
