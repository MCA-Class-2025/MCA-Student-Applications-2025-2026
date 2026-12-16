import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ============================================================
# PART E — EXPLORATORY DATA ANALYSIS
# API-FUSED FASHION DATASET
# ============================================================

DATA_PATH = "data/fused_api_fashion_dataset.csv"
OUTPUT_DIR = "data/eda_report"

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 60)
print("PART E — EDA")
print("=" * 60)

# ------------------------------------------------------------
# 1. Load Dataset
# ------------------------------------------------------------

print("\nLoading API-fused dataset...")

df = pd.read_csv(DATA_PATH)

print(f"Dataset shape: {df.shape}")
print(f"Columns: {df.columns.tolist()}")

# ------------------------------------------------------------
# 2. Actual API Columns
# ------------------------------------------------------------

api_columns = [
    "api_product_count",
    "api_avg_price",
    "api_avg_rating",
    "api_total_reviews"
]

print("\nChecking API columns:")
print("-" * 60)

for col in api_columns:
    if col in df.columns:
        print(f"✅ {col}")
    else:
        print(f"❌ {col} NOT FOUND")

# ------------------------------------------------------------
# 3. Convert API Variables to Numeric
# ------------------------------------------------------------

for col in api_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# ------------------------------------------------------------
# 4. API Data Availability
# ------------------------------------------------------------

print("\nAPI Data Availability:")
print("-" * 60)

for col in api_columns:
    print(
        f"{col}: "
        f"{df[col].notna().sum()} available, "
        f"{df[col].isna().sum()} missing"
    )

# ------------------------------------------------------------
# 5. Create API EDA Dataset
# ------------------------------------------------------------

api_df = df[
    [
        "category",
        "api_product_count",
        "api_avg_price",
        "api_avg_rating",
        "api_total_reviews"
    ]
].copy()

api_df = api_df.dropna(
    subset=[
        "api_avg_price",
        "api_avg_rating",
        "api_total_reviews"
    ],
    how="all"
)

api_df["category"] = (
    api_df["category"]
    .astype(str)
    .str.strip()
)

print(
    f"\nRows containing API information: {len(api_df)}"
)

# ============================================================
# GRAPH 1
# API Average Price by Category
# ============================================================

print("\nGenerating Graph 1 — API Average Price by Category...")

price_category = (
    api_df
    .dropna(subset=["api_avg_price"])
    .groupby("category")["api_avg_price"]
    .mean()
    .sort_values(ascending=False)
)

plt.figure(figsize=(12, 6))

price_category.plot(kind="bar")

plt.title("API Average Price by Category")
plt.xlabel("Category")
plt.ylabel("Average Price")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "01_api_average_price_by_category.png"
    ),
    dpi=300
)

plt.close()

# ============================================================
# GRAPH 2
# API Average Rating by Category
# ============================================================

print("Generating Graph 2 — API Average Rating by Category...")

rating_category = (
    api_df
    .dropna(subset=["api_avg_rating"])
    .groupby("category")["api_avg_rating"]
    .mean()
    .sort_values(ascending=False)
)

plt.figure(figsize=(12, 6))

rating_category.plot(kind="bar")

plt.title("API Average Rating by Category")
plt.xlabel("Category")
plt.ylabel("Average Rating")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "02_api_average_rating_by_category.png"
    ),
    dpi=300
)

plt.close()

# ============================================================
# GRAPH 3
# API Reviews by Category
# ============================================================

print("Generating Graph 3 — API Reviews by Category...")

reviews_category = (
    api_df
    .dropna(subset=["api_total_reviews"])
    .groupby("category")["api_total_reviews"]
    .sum()
    .sort_values(ascending=False)
)

plt.figure(figsize=(12, 6))

reviews_category.plot(kind="bar")

plt.title("API Total Reviews by Category")
plt.xlabel("Category")
plt.ylabel("Total Review Count")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "03_api_reviews_by_category.png"
    ),
    dpi=300
)

plt.close()

# ============================================================
# GRAPH 4
# Price vs Rating
# ============================================================

print("Generating Graph 4 — Price vs Rating...")

price_rating_df = api_df.dropna(
    subset=[
        "api_avg_price",
        "api_avg_rating"
    ]
)

plt.figure(figsize=(10, 6))

plt.scatter(
    price_rating_df["api_avg_price"],
    price_rating_df["api_avg_rating"],
    alpha=0.5
)

plt.title("API Average Price vs API Average Rating")
plt.xlabel("Average Price")
plt.ylabel("Average Rating")
plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "04_price_vs_rating.png"
    ),
    dpi=300
)

plt.close()

# ============================================================
# GRAPH 5
# Rating vs Review Count
# ============================================================

print("Generating Graph 5 — Rating vs Review Count...")

rating_reviews_df = api_df.dropna(
    subset=[
        "api_avg_rating",
        "api_total_reviews"
    ]
)

plt.figure(figsize=(10, 6))

plt.scatter(
    rating_reviews_df["api_avg_rating"],
    rating_reviews_df["api_total_reviews"],
    alpha=0.5
)

plt.title("API Average Rating vs Total Reviews")
plt.xlabel("Average Rating")
plt.ylabel("Total Review Count")
plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "05_rating_vs_review_count.png"
    ),
    dpi=300
)

plt.close()

# ============================================================
# GRAPH 6
# Correlation Heatmap
# ============================================================

print("Generating Graph 6 — Correlation Heatmap...")

correlation_columns = [
    "api_product_count",
    "api_avg_price",
    "api_avg_rating",
    "api_total_reviews"
]

correlation_df = api_df[
    correlation_columns
].corr()

plt.figure(figsize=(9, 7))

sns.heatmap(
    correlation_df,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    linewidths=0.5
)

plt.title("Correlation Heatmap — API Variables")
plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "06_correlation_heatmap.png"
    ),
    dpi=300
)

plt.close()

# ============================================================
# NUMERICAL SUMMARY
# ============================================================

print("Generating Numerical Summary...")

numerical_summary = api_df[
    correlation_columns
].describe(
    percentiles=[
        0.25,
        0.50,
        0.75
    ]
).T

numerical_summary["median"] = (
    api_df[correlation_columns]
    .median()
)

numerical_summary = numerical_summary[
    [
        "count",
        "mean",
        "median",
        "std",
        "min",
        "25%",
        "50%",
        "75%",
        "max"
    ]
]

# Save CSV
numerical_summary.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "07_numerical_summary.csv"
    )
)

# Save TXT
with open(
    os.path.join(
        OUTPUT_DIR,
        "07_numerical_summary.txt"
    ),
    "w"
) as f:

    f.write(
        "NUMERICAL SUMMARY — API VARIABLES\n"
    )

    f.write("=" * 70 + "\n\n")

    f.write(
        numerical_summary.round(2).to_string()
    )

# ============================================================
# CATEGORY SUMMARY
# ============================================================

print("Generating Category Summary...")

category_summary = (
    api_df
    .groupby("category")
    .agg(
        average_price=(
            "api_avg_price",
            "mean"
        ),
        average_rating=(
            "api_avg_rating",
            "mean"
        ),
        total_reviews=(
            "api_total_reviews",
            "sum"
        ),
        product_count=(
            "api_product_count",
            "sum"
        )
    )
    .sort_values(
        "product_count",
        ascending=False
    )
)

category_summary.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "08_category_summary.csv"
    )
)

# ============================================================
# PRINT RESULTS
# ============================================================

print("\n" + "=" * 60)
print("NUMERICAL SUMMARY")
print("=" * 60)

print(
    numerical_summary.round(2)
)

print("\n" + "=" * 60)
print("CATEGORY SUMMARY")
print("=" * 60)

print(
    category_summary.round(2)
)

# ============================================================
# FINAL
# ============================================================

print("\n" + "=" * 60)
print("✅ PART E EDA COMPLETED SUCCESSFULLY")
print("=" * 60)

print("\nEDA files saved in:")
print(OUTPUT_DIR)

print("\nGenerated files:")

for file in sorted(os.listdir(OUTPUT_DIR)):
    print(f"  ✅ {file}")

print("\nDone!")