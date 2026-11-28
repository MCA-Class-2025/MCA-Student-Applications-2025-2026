
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# PART C: DATA FUSION AND VALIDATION
# Project: Fake Website Detection using ML
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

ORIGINAL_PATH = DATA_DIR / "phishing_features.csv"
API_PATH = DATA_DIR / "api_dataset.csv"
OUTPUT_PATH = DATA_DIR / "fused_website_dataset.csv"
REPORT_PATH = DATA_DIR / "part_c_fusion_report.csv"

ORIGINAL_KEY = "url"
API_KEY = "api_url"


# --------------------------------------------------
# 1. Check files
# --------------------------------------------------

if not ORIGINAL_PATH.exists():
    raise FileNotFoundError(
        f"Original dataset not found: {ORIGINAL_PATH}"
    )

if not API_PATH.exists():
    raise FileNotFoundError(
        f"API dataset not found: {API_PATH}\n"
        "Run collect_api_data.py first."
    )


# --------------------------------------------------
# 2. Load datasets
# --------------------------------------------------

print("\nLoading datasets...")

original = pd.read_csv(ORIGINAL_PATH, low_memory=False)
api = pd.read_csv(API_PATH, low_memory=False)

print("\nOriginal dataset shape:", original.shape)
print("API dataset shape:", api.shape)

print("\nOriginal columns:")
print(original.columns.tolist())

print("\nAPI columns:")
print(api.columns.tolist())


# --------------------------------------------------
# 3. Validate URL columns
# --------------------------------------------------

if ORIGINAL_KEY not in original.columns:
    raise ValueError(
        f"'{ORIGINAL_KEY}' missing from original dataset. "
        f"Available columns: {original.columns.tolist()}"
    )

if API_KEY not in api.columns:
    raise ValueError(
        f"'{API_KEY}' missing from API dataset. "
        f"Available columns: {api.columns.tolist()}"
    )


# --------------------------------------------------
# 4. Normalize URL keys
# --------------------------------------------------

def normalize_url(value):
    """
    Normalize URL strings for exact URL matching.
    This does not prove two URLs are equivalent.
    """
    if pd.isna(value):
        return pd.NA

    value = str(value).strip().lower()

    if not value:
        return pd.NA

    # Remove fragment
    value = value.split("#", 1)[0]

    # Remove trailing slash for matching
    value = value.rstrip("/")

    if not value:
        return pd.NA

    return value


original["fusion_key"] = original[ORIGINAL_KEY].map(normalize_url)
api["fusion_key"] = api[API_KEY].map(normalize_url)

original_valid = original.dropna(subset=["fusion_key"]).copy()
api_valid = api.dropna(subset=["fusion_key"]).copy()

original_missing_key = len(original) - len(original_valid)
api_missing_key = len(api) - len(api_valid)


# --------------------------------------------------
# 5. Count duplicate keys
# --------------------------------------------------

original_duplicate_key_rows = int(
    original_valid["fusion_key"].duplicated(keep=False).sum()
)

api_duplicate_key_rows = int(
    api_valid["fusion_key"].duplicated(keep=False).sum()
)

print("\n--- Duplicate Key Analysis ---")
print("Original rows involved in duplicate keys:",
      original_duplicate_key_rows)
print("API rows involved in duplicate keys:",
      api_duplicate_key_rows)


# --------------------------------------------------
# 6. Prepare API dataset
# --------------------------------------------------

# Preserve the API records separately for reporting.
# If several API rows share a URL, retain one for this
# merge and report the duplicates above.
api_unique = api_valid.drop_duplicates(
    subset=["fusion_key"],
    keep="first"
).copy()

# Rename API columns so their origin remains clear.
# Keep fusion_key unchanged for the join.
api_rename = {
    column: f"api_{column}"
    for column in api_unique.columns
    if column != "fusion_key"
}

api_unique = api_unique.rename(columns=api_rename)


# --------------------------------------------------
# 7. Left join
# --------------------------------------------------

# A left join preserves all original records with valid keys.
# Records without usable URLs are added back afterwards
# so that no original rows are silently discarded.

fused_valid = original_valid.merge(
    api_unique,
    on="fusion_key",
    how="left",
    indicator=True,
    validate="many_to_one"
)

matched_rows = int(
    (fused_valid["_merge"] == "both").sum()
)

unmatched_rows = int(
    (fused_valid["_merge"] == "left_only").sum()
)

fused_valid["api_match_status"] = fused_valid["_merge"].map({
    "both": "matched",
    "left_only": "no_api_match"
})

fused_valid = fused_valid.drop(columns=["_merge"])


# --------------------------------------------------
# 8. Preserve original rows without a usable URL
# --------------------------------------------------

if original_missing_key > 0:
    original_no_key = original[
        original["fusion_key"].isna()
    ].copy()

    # Add empty API columns to keep the same schema.
    for column in api_unique.columns:
        if column != "fusion_key" and column not in original_no_key.columns:
            original_no_key[column] = pd.NA

    original_no_key["api_match_status"] = "missing_original_url"

    # Align columns before concatenation
    all_columns = list(dict.fromkeys(
        list(fused_valid.columns) + list(original_no_key.columns)
    ))

    fused_valid = fused_valid.reindex(columns=all_columns)
    original_no_key = original_no_key.reindex(columns=all_columns)

    fused = pd.concat(
        [fused_valid, original_no_key],
        ignore_index=True
    )
else:
    fused = fused_valid


# --------------------------------------------------
# 9. Validate fusion
# --------------------------------------------------

print("\n========== PART C: FUSION VALIDATION ==========")

print("Original rows:", len(original))
print("Original rows with usable URL:", len(original_valid))
print("Original rows without usable URL:", original_missing_key)

print("API rows:", len(api))
print("API rows with usable URL:", len(api_valid))
print("API rows without usable URL:", api_missing_key)

print("Unique API URL keys:", api_unique["fusion_key"].nunique())

print("Matched original rows:", matched_rows)
print("Unmatched original rows:", unmatched_rows)

print("Original rows involved in duplicate URL keys:",
      original_duplicate_key_rows)
print("API rows involved in duplicate URL keys:",
      api_duplicate_key_rows)

print("Rows after fusion:", len(fused))
print("Original row count preserved:", len(fused) == len(original))


# --------------------------------------------------
# 10. Save fused dataset
# --------------------------------------------------

fused.to_csv(OUTPUT_PATH, index=False)

print("\nFused dataset shape:", fused.shape)
print("Fused dataset saved to:", OUTPUT_PATH)


# --------------------------------------------------
# 11. Create comparison report
# --------------------------------------------------

def dataset_statistics(name, df, key_column=None):
    stats = {
        "dataset": name,
        "rows": len(df),
        "columns": len(df.columns),
        "duplicate_full_rows": int(df.duplicated().sum()),
        "total_missing_cells": int(df.isna().sum().sum()),
        "missing_percentage": round(
            df.isna().sum().sum() /
            (df.shape[0] * df.shape[1]) * 100, 2
        ) if df.shape[0] * df.shape[1] else 0.0
    }

    if key_column and key_column in df.columns:
        keys = df[key_column].map(normalize_url)
        stats["unique_url_keys"] = int(keys.nunique(dropna=True))
        stats["missing_url_keys"] = int(keys.isna().sum())
        stats["duplicate_url_key_rows"] = int(
            keys.dropna().duplicated(keep=False).sum()
        )
    else:
        stats["unique_url_keys"] = None
        stats["missing_url_keys"] = None
        stats["duplicate_url_key_rows"] = None

    return stats


report_rows = [
    dataset_statistics("Original", original, ORIGINAL_KEY),
    dataset_statistics("API", api, API_KEY),
    dataset_statistics("Fused", fused, ORIGINAL_KEY)
]

report_rows.append({
    "dataset": "Fusion validation",
    "rows": len(fused),
    "columns": len(fused.columns),
    "duplicate_full_rows": int(fused.duplicated().sum()),
    "total_missing_cells": int(fused.isna().sum().sum()),
    "missing_percentage": round(
        fused.isna().sum().sum() /
        (fused.shape[0] * fused.shape[1]) * 100, 2
    ) if fused.shape[0] * fused.shape[1] else 0.0,
    "unique_url_keys": int(api_unique["fusion_key"].nunique()),
    "missing_url_keys": original_missing_key,
    "duplicate_url_key_rows": original_duplicate_key_rows
})

report = pd.DataFrame(report_rows)

report.to_csv(REPORT_PATH, index=False)

print("\n========== DATASET COMPARISON ==========")
print(report.to_string(index=False))

print("\nComparison report saved to:", REPORT_PATH)
print("\nPart C data fusion completed.")