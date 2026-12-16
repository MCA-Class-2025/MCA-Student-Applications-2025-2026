import pandas as pd
import numpy as np
import os

# ============================================================
# PART D — DATA QUALITY ASSESSMENT
# ============================================================

INPUT_FILE = "data/fused_api_fashion_dataset.csv"
OUTPUT_DIR = "data/quality_report"

os.makedirs(OUTPUT_DIR, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

print("=" * 70)
print("PART D — DATA QUALITY ASSESSMENT")
print("=" * 70)

# ============================================================
# 1. STRUCTURAL CHECKS
# ============================================================

print("\n1. STRUCTURAL CHECKS")
print("-" * 70)

rows, columns = df.shape

print(f"Dataset dimensions : {rows} rows × {columns} columns")

print("\nData types:")
print(df.dtypes.to_string())

# Unique values
unique_data = []

for column in df.columns:
    unique_data.append({
        "attribute": column,
        "unique_values": df[column].nunique(dropna=True)
    })

unique_df = pd.DataFrame(unique_data)

print("\nUnique values:")
print(unique_df.to_string(index=False))

# Duplicate records
duplicate_records = df.duplicated().sum()

print(f"\nDuplicate records: {duplicate_records}")


# ============================================================
# 2. DUPLICATE IDENTIFIERS
# ============================================================

print("\n2. DUPLICATE IDENTIFIER CHECK")
print("-" * 70)

# The original dataset does not contain a dedicated ID column.
# Therefore, we use combinations of meaningful fields to check
# whether duplicate identifiers exist.

identifier_candidates = [
    ["category", "image_path"],
    ["category", "text"],
    ["category", "image_path", "text"]
]

for cols in identifier_candidates:

    existing = [c for c in cols if c in df.columns]

    if len(existing) == len(cols):

        duplicate_count = df.duplicated(
            subset=existing
        ).sum()

        print(
            f"Duplicate combinations {existing}: "
            f"{duplicate_count}"
        )


# ============================================================
# 3. MISSING DATA
# ============================================================

print("\n3. MISSING DATA ANALYSIS")
print("-" * 70)

missing_count = df.isnull().sum()

missing_percentage = (
    df.isnull().mean() * 100
).round(2)

missing_df = pd.DataFrame({
    "attribute": df.columns,
    "missing_values": missing_count.values,
    "missing_percentage": missing_percentage.values
})

print(missing_df.to_string(index=False))

max_missing_column = (
    missing_df
    .sort_values("missing_values", ascending=False)
    .iloc[0]
)

print(
    f"\nAttribute with maximum missing data: "
    f"{max_missing_column['attribute']}"
)

print(
    f"Missing values: "
    f"{int(max_missing_column['missing_values'])}"
)

# Save missing report
missing_df.to_csv(
    f"{OUTPUT_DIR}/missing_values_report.csv",
    index=False
)


# ============================================================
# 4. MISSING DATA TREATMENT
# ============================================================

print("\n4. MISSING DATA TREATMENT")
print("-" * 70)

# API-derived columns
api_columns = [
    "api_product_count",
    "api_avg_price",
    "api_avg_rating",
    "api_total_reviews"
]

for column in api_columns:

    if column in df.columns:

        count = df[column].isna().sum()

        print(
            f"{column}: {count} missing values"
        )

print(
    "\nTreatment:"
)

print(
    "API fields are left as missing (NaN) when an original "
    "fashion category has no corresponding API product."
)

print(
    "This is intentional because filling these values with "
    "zero would incorrectly imply that the product/category "
    "has a price, rating, or review count of zero."
)


# ============================================================
# 5. CATEGORICAL CONSISTENCY
# ============================================================

print("\n5. CONSISTENCY CHECK")
print("-" * 70)

if "category" in df.columns:

    categories = (
        df["category"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    print("Number of unique categories:", categories.nunique())

    print("\nCategory values:")
    print(
        categories.value_counts().to_string()
    )

    # Check leading/trailing spaces
    whitespace_count = (
        df["category"]
        .astype(str)
        .str.strip()
        .ne(df["category"].astype(str))
        .sum()
    )

    print(
        "\nCategories with leading/trailing spaces:",
        whitespace_count
    )


# ============================================================
# 6. NUMERICAL CONSISTENCY
# ============================================================

print("\n6. NUMERICAL CONSISTENCY")
print("-" * 70)

numeric_columns = [
    "api_product_count",
    "api_avg_price",
    "api_avg_rating",
    "api_total_reviews"
]

for column in numeric_columns:

    if column in df.columns:

        series = df[column].dropna()

        print(f"\n{column}")

        print("Minimum:", series.min())
        print("Maximum:", series.max())

        if column == "api_avg_price":
            print(
                "Negative values:",
                (series < 0).sum()
            )

        elif column == "api_avg_rating":
            print(
                "Values outside 0–5:",
                ((series < 0) | (series > 5)).sum()
            )

        elif column in [
            "api_product_count",
            "api_total_reviews"
        ]:
            print(
                "Negative values:",
                (series < 0).sum()
            )


# ============================================================
# 7. OUTLIER DETECTION USING IQR
# ============================================================

print("\n7. OUTLIER DETECTION — IQR METHOD")
print("-" * 70)

outlier_results = []

for column in [
    "api_avg_price",
    "api_avg_rating",
    "api_total_reviews"
]:

    if column not in df.columns:
        continue

    series = df[column].dropna()

    if len(series) == 0:
        continue

    Q1 = series.quantile(0.25)
    Q2 = series.quantile(0.50)
    Q3 = series.quantile(0.75)

    IQR = Q3 - Q1

    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    outliers = series[
        (series < lower_bound) |
        (series > upper_bound)
    ]

    outlier_results.append({
        "attribute": column,
        "Q1": Q1,
        "median": Q2,
        "Q3": Q3,
        "IQR": IQR,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "outlier_count": len(outliers)
    })

    print(f"\n{column}")

    print("Q1:", round(Q1, 2))
    print("Median:", round(Q2, 2))
    print("Q3:", round(Q3, 2))
    print("IQR:", round(IQR, 2))
    print("Lower bound:", round(lower_bound, 2))
    print("Upper bound:", round(upper_bound, 2))
    print("Outliers:", len(outliers))

    if len(outliers) > 0:
        print("Outlier values:")
        print(outliers.to_string())


outlier_df = pd.DataFrame(outlier_results)

outlier_df.to_csv(
    f"{OUTPUT_DIR}/outlier_report.csv",
    index=False
)


# ============================================================
# 8. FINAL QUALITY SUMMARY
# ============================================================

print("\n" + "=" * 70)
print("FINAL DATA QUALITY SUMMARY")
print("=" * 70)

print(f"Rows: {rows}")
print(f"Columns: {columns}")
print(f"Duplicate records: {duplicate_records}")
print(
    f"Total missing values: {int(missing_count.sum())}"
)

print(
    f"Total numerical outlier observations: "
    f"{int(outlier_df['outlier_count'].sum())}"
)

print("\nQuality assessment completed successfully.")

print("\nReports saved in:")
print(OUTPUT_DIR)

print("\nFiles created:")

for file in os.listdir(OUTPUT_DIR):
    print(" -", file)

print("\n" + "=" * 70)