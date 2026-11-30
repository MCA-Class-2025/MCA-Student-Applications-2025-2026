from __future__ import annotations

import json
import pandas as pd

from assignment.common import (
    API_FILE, DATA, FINAL_FILE, GEO_FUSED_FILE, ORIGINAL_FILE, REPORTS,
    WEATHER_FUSED_FILE, clean_frame, ensure_dirs, read_csv_safely,
)


def profile_dataset(label: str, path) -> tuple[list[dict], dict]:
    df = clean_frame(read_csv_safely(path))
    rows: list[dict] = []
    for col in df.columns:
        rows.append({
            "dataset": label,
            "column": col,
            "dtype": str(df[col].dtype),
            "records": int(len(df)),
            "missing_count": int(df[col].isna().sum()),
            "missing_pct": round(float(df[col].isna().mean() * 100), 2),
            "unique_values": int(df[col].nunique(dropna=True)),
        })
    id_cols = [c for c in ["Name", "item_id", "destination_id", "City"] if c in df.columns]
    summary = {
        "dataset": label,
        "file": str(path.relative_to(path.parents[1])) if len(path.parents) > 1 else str(path),
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "unique_city_values": int(df["City"].nunique()) if "City" in df.columns else (int(df["destination"].nunique()) if "destination" in df.columns else None),
        "identifier_duplicate_counts": {c: int(df[c].duplicated().sum()) for c in id_cols},
        "total_missing_cells": int(df.isna().sum().sum()),
    }
    return rows, summary


def iqr_outliers(label: str, df: pd.DataFrame) -> list[dict]:
    rows = []
    for col in df.select_dtypes(include="number").columns:
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        if len(series) < 4 or series.nunique() < 2:
            continue
        q1, q3 = series.quantile([0.25, 0.75])
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        count = int(((series < lower) | (series > upper)).sum())
        rows.append({
            "dataset": label, "column": col, "q1": round(float(q1), 4),
            "q3": round(float(q3), 4), "iqr": round(float(iqr), 4),
            "lower_bound": round(float(lower), 4), "upper_bound": round(float(upper), 4),
            "outlier_count": count, "outlier_pct": round(count / len(series) * 100, 2),
            "rule": "Values below Q1 - 1.5*IQR or above Q3 + 1.5*IQR; flags are candidates for review, not automatic errors.",
        })
    return rows


def consistency_checks(original: pd.DataFrame) -> list[dict]:
    checks = []
    text_cols = [c for c in original.select_dtypes(include="object").columns]
    for col in text_cols:
        raw = original[col].dropna().astype(str)
        trimmed = raw.str.strip()
        if len(raw):
            checks.append({"dataset": "original", "check": f"Whitespace in {col}", "count": int((raw != trimmed).sum()), "details": "Values with leading/trailing whitespace; inspect before normalization."})
            casefold_unique = trimmed.str.casefold().nunique()
            checks.append({"dataset": "original", "check": f"Case-only variants in {col}", "count": int(trimmed.nunique() - casefold_unique), "details": "Difference between exact and case-insensitive unique counts; may indicate category/casing inconsistencies."})
    if "State" in original:
        for value in sorted(original["State"].dropna().astype(str).unique()):
            if value.casefold() in {"maharastra", "maharasthra"}:
                checks.append({"dataset": "original", "check": "Possible state spelling issue", "count": int(original["State"].eq(value).sum()), "details": f"Observed value '{value}'; likely spelling variant of 'Maharashtra'. Not auto-corrected."})
    if "City" in original:
        weird = original["City"].dropna().astype(str).str.contains(r"Ã|�", regex=True)
        if weird.any():
            vals = sorted(original.loc[weird, "City"].astype(str).unique())
            checks.append({"dataset": "original", "check": "Possible text encoding issue in City", "count": int(weird.sum()), "details": "; ".join(vals[:10])})
    return checks


def numeric_validation(original: pd.DataFrame) -> list[dict]:
    checks = []
    bounds = {
        "Google review rating": (0, 5),
        "Entrance Fee in INR": (0, None),
        "time needed to visit in hrs": (0, None),
        "Number of google review in lakhs": (0, None),
    }
    for col, (lower, upper) in bounds.items():
        if col not in original:
            continue
        values = pd.to_numeric(original[col], errors="coerce")
        invalid = pd.Series(False, index=original.index)
        if lower is not None: invalid |= values < lower
        if upper is not None: invalid |= values > upper
        checks.append({"column": col, "non_numeric_or_missing": int(values.isna().sum()), "outside_expected_bounds": int(invalid.sum()), "minimum": values.min(), "maximum": values.max(), "expected_range": f"{lower if lower is not None else '-infinity'} to {upper if upper is not None else 'infinity'}"})
    if "Establishment Year" in original:
        years = pd.to_numeric(original["Establishment Year"], errors="coerce")
        future = years > 2026
        checks.append({"column": "Establishment Year", "non_numeric_or_missing": int(years.isna().sum()), "outside_expected_bounds": int(future.sum()), "minimum": years.min(), "maximum": years.max(), "expected_range": "Unknown/historical year through 2026 (future years flagged)"})
    return checks


def fusion_conflicts() -> list[dict]:
    if not GEO_FUSED_FILE.exists():
        return []
    df = clean_frame(read_csv_safely(GEO_FUSED_FILE))
    checks = []
    pairs = [("Google review rating", "google_rating_2"), ("Entrance Fee in INR", "price_fare_2")]
    for left, right in pairs:
        if left in df and right in df:
            a, b = pd.to_numeric(df[left], errors="coerce"), pd.to_numeric(df[right], errors="coerce")
            comparable = a.notna() & b.notna()
            differing = comparable & ((a - b).abs() > 0.01)
            checks.append({"source_column": left, "enrichment_column": right, "comparable_records": int(comparable.sum()), "conflicting_values": int(differing.sum()), "explanation": "Numeric values differ by more than 0.01; this is a source disagreement to document, not an automatic overwrite."})
    return checks


def main() -> int:
    ensure_dirs()
    paths = [("original", ORIGINAL_FILE), ("existing_geoapify_fused", GEO_FUSED_FILE), ("existing_final", FINAL_FILE)]
    if API_FILE.exists(): paths.append(("openweathermap_api", API_FILE))
    if WEATHER_FUSED_FILE.exists(): paths.append(("weather_fused", WEATHER_FUSED_FILE))
    all_profile, summaries, outliers = [], [], []
    for label, path in paths:
        if not path.exists():
            continue
        df = clean_frame(read_csv_safely(path))
        pr, summary = profile_dataset(label, path)
        all_profile.extend(pr)
        summaries.append(summary)
        outliers.extend(iqr_outliers(label, df))
    # Compact comparison table for the assignment's before/API/after dataset dimensions.
    comparison_rows = []
    for summary in summaries:
        comparison_rows.append({
            "dataset": summary["dataset"], "records": summary["rows"], "attributes": summary["columns"],
            "unique_cities": summary["unique_city_values"],
            "duplicate_rows": summary["exact_duplicate_rows"],
            "missing_cells": summary["total_missing_cells"],
            "duplicate_identifier_counts": json.dumps(summary["identifier_duplicate_counts"], ensure_ascii=False),
            "status": "Available",
        })
    for pending_name in ["openweathermap_api", "weather_fused"]:
        if not any(r["dataset"] == pending_name for r in comparison_rows):
            comparison_rows.append({"dataset": pending_name, "records": None, "attributes": None, "unique_cities": None,
                                    "duplicate_rows": None, "missing_cells": None, "duplicate_identifier_counts": "", "status": "Not collected yet"})
    pd.DataFrame(comparison_rows).to_csv(REPORTS / "dataset_comparison.csv", index=False, encoding="utf-8-sig")

    original_raw = read_csv_safely(ORIGINAL_FILE)
    pd.DataFrame(consistency_checks(original_raw)).to_csv(REPORTS / "consistency_checks.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(numeric_validation(original_raw)).to_csv(REPORTS / "numeric_validation.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(fusion_conflicts()).to_csv(REPORTS / "existing_fusion_conflicts.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(all_profile).to_csv(REPORTS / "column_quality_profile.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(summaries).to_json(REPORTS / "dataset_quality_summary.json", orient="records", indent=2, force_ascii=False)
    pd.DataFrame(outliers).to_csv(REPORTS / "numeric_outliers_iqr.csv", index=False, encoding="utf-8-sig")
    print(pd.DataFrame(summaries).to_string(index=False))
    print(f"\nReports written to {REPORTS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
