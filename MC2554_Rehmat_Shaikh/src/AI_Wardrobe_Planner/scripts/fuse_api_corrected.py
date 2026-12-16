import pandas as pd
import os

# ============================================================
# 1. LOAD DATASETS
# ============================================================

original_path = "data/fused_fashion_dataset_final.csv"
api_path = "data/product_api_dataset.csv"

original = pd.read_csv(original_path)
api = pd.read_csv(api_path)

print("=" * 60)
print("DATASET INFORMATION")
print("=" * 60)

print(f"Original dataset: {len(original)} records")
print(f"API dataset:      {len(api)} records")


# ============================================================
# 2. CREATE CATEGORY MAPPING
# ============================================================

# API product → corresponding category in original dataset

api_to_original = {
    "Men's Denim Jacket": "Jackets",
    "Women's Floral Maxi Dress": "Dresses",
    "Unisex Casual Sneakers": "Casual Shoes",
    "Leather Tote Bag": "Handbags",
    "Polarized Sunglasses": "Sunglasses",
    "Men's Formal Shirt": "Shirts",
    "Women's High Heels": "Heels",
    "Graphic Print T-Shirt": "Tshirts",
    "Women's Designer Handbag": "Handbags",
    "Comfortable Flip-Flops": "Flip Flops"
}

api["fusion_category"] = api["product_name"].map(api_to_original)


# ============================================================
# 3. CHECK MAPPING
# ============================================================

print("\n" + "=" * 60)
print("API → ORIGINAL CATEGORY MAPPING")
print("=" * 60)

print(
    api[
        ["product_name", "sub_category", "fusion_category"]
    ].to_string(index=False)
)


# ============================================================
# 4. CHECK ORIGINAL CATEGORIES
# ============================================================

original_categories = set(original["category"].dropna().unique())
api_categories = set(api["fusion_category"].dropna().unique())

matching_categories = original_categories.intersection(api_categories)

print("\n" + "=" * 60)
print("FUSION VALIDATION")
print("=" * 60)

print("Matching categories:")
for category in sorted(matching_categories):
    print("  ✓", category)

print(f"\nNumber of matching categories: {len(matching_categories)}")


# ============================================================
# 5. CREATE API CATEGORY SUMMARY
# ============================================================

api_summary = (
    api.groupby("fusion_category")
    .agg(
        api_product_count=("api_id", "count"),
        api_avg_price=("price", "mean"),
        api_avg_rating=("rating", "mean"),
        api_total_reviews=("review_count", "sum"),
    )
    .reset_index()
)

print("\n" + "=" * 60)
print("API CATEGORY SUMMARY")
print("=" * 60)

print(api_summary.to_string(index=False))


# ============================================================
# 6. LEFT JOIN WITH ORIGINAL DATASET
# ============================================================

fused = original.merge(
    api_summary,
    how="left",
    left_on="category",
    right_on="fusion_category"
)


# ============================================================
# 7. CLEAN RESULT
# ============================================================

if "fusion_category" in fused.columns:
    fused.drop(columns=["fusion_category"], inplace=True)


# ============================================================
# 8. SAVE FUSED DATASET
# ============================================================

output_path = "data/fused_api_fashion_dataset_corrected.csv"

fused.to_csv(output_path, index=False)


# ============================================================
# 9. FINAL VALIDATION
# ============================================================

print("\n" + "=" * 60)
print("FINAL FUSION RESULTS")
print("=" * 60)

print(f"Original records : {len(original)}")
print(f"API records      : {len(api)}")
print(f"Fused records    : {len(fused)}")
print(f"Original columns : {len(original.columns)}")
print(f"Fused columns    : {len(fused.columns)}")


# Categories with API information

matched_original_records = original[
    original["category"].isin(matching_categories)
]

unmatched_original_records = original[
    ~original["category"].isin(matching_categories)
]

print(
    f"\nOriginal records matched with API: "
    f"{len(matched_original_records)}"
)

print(
    f"Original records without API match: "
    f"{len(unmatched_original_records)}"
)


# ============================================================
# 10. DUPLICATE CHECK
# ============================================================

print("\n" + "=" * 60)
print("DUPLICATE CHECK")
print("=" * 60)

print(
    "Duplicate records in original:",
    original.duplicated().sum()
)

print(
    "Duplicate records in API:",
    api.duplicated().sum()
)

print(
    "Duplicate API IDs:",
    api["api_id"].duplicated().sum()
)


# ============================================================
# 11. MISSING API DATA
# ============================================================

api_columns = [
    "api_product_count",
    "api_avg_price",
    "api_avg_rating",
    "api_total_reviews"
]

missing_api = fused[api_columns].isna().any(axis=1).sum()

print(
    "\nFused records without API information:",
    missing_api
)


# ============================================================
# 12. API RECORDS ADDED
# ============================================================

print(
    "API products successfully integrated:",
    len(api[api["fusion_category"].isin(matching_categories)])
)


print("\n" + "=" * 60)
print("DONE")
print("=" * 60)

print(f"Saved fused dataset to:")
print(output_path)