"""Combine the Phase-1 API-enriched dataset with Indian packaged-food records.

This is row-wise concatenation of two datasets, not the API matching/join step.
Missing numeric values are deliberately preserved as NaN; they are not replaced
with medians because that would create artificial nutrition/price observations.
"""
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
PHASE1_PATH = DATA_DIR / "final_clean_dataset.csv"
INDIA_PATH = DATA_DIR / "packaged_foods_india.csv"
OUTPUT_PATH = DATA_DIR / "new_fused_dataset.csv"

RENAME_MAP = {
    "Item name": "product_name", "Brand_Name": "brands",
    "Category": "categories", "Sub_Category": "sub_categories",
    "Ingredients": "ingredients_text", "Calories_kcal": "energy_kcal",
    "Carbohydrates_g": "carbohydrates_100g", "Proteins_g": "proteins_100g",
    "Total_Fat_g": "fat_100g", "Saturated_Fat_g": "saturated_fat_100g",
    "Trans_Fat_g": "trans_fat_100g", "Sugar_g": "sugars_100g",
    "Sodium_mg": "sodium_mg", "Dietary_Fiber_g": "fiber_100g",
    "Cholesterol_mg": "cholesterol_mg", "Calcium_mg": "calcium_mg",
    "Iron_mg": "iron_mg", "Price_INR": "price_inr",
    "Serving_Size_g": "serving_size_g",
}


def main():
    if not PHASE1_PATH.exists():
        raise FileNotFoundError(f"Missing Phase-1 API-enriched dataset: {PHASE1_PATH}")
    if not INDIA_PATH.exists():
        raise FileNotFoundError(f"Missing Indian packaged-food dataset: {INDIA_PATH}")

    phase1 = pd.read_csv(PHASE1_PATH, low_memory=False)
    india = pd.read_csv(INDIA_PATH, low_memory=False).rename(columns=RENAME_MAP)

    phase1["data_source"] = "Phase1_Fused"
    india["data_source"] = "Packaged_Foods_India"

    # Preserve all rows and all columns from both source groups.
    fused = pd.concat([phase1, india], ignore_index=True, sort=False)

    # Fill text blanks for readability only; keep numeric blanks as NaN.
    text_cols = fused.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        fused[col] = fused[col].where(fused[col].notna(), "Unknown")

    expected_rows = len(phase1) + len(india)
    if len(fused) != expected_rows:
        raise RuntimeError(f"Row validation failed: expected {expected_rows}, got {len(fused)}")
    if "data_source" not in fused.columns or fused["data_source"].isna().any():
        raise RuntimeError("data_source validation failed")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fused.to_csv(OUTPUT_PATH, index=False)

    print("DATA FUSION COMPLETE")
    print(f"Phase-1 API-enriched: {phase1.shape[0]:,} rows × {phase1.shape[1]:,} columns")
    print(f"Indian packaged foods: {india.shape[0]:,} rows × {india.shape[1]:,} columns")
    print(f"Final combined: {fused.shape[0]:,} rows × {fused.shape[1]:,} columns")
    print("Rows by source:")
    print(fused["data_source"].value_counts(dropna=False).to_string())
    print(f"Saved: {OUTPUT_PATH}")
    print("Note: numeric missing values remain missing; they were not median-imputed.")


if __name__ == "__main__":
    main()
