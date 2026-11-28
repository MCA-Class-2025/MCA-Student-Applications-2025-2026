
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ---------------------------------------------------
# PART E: EXPLORATORY DATA ANALYSIS OF FUSED DATASET
# ---------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = DATA_DIR / "eda_outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DATA_PATH = DATA_DIR / "fused_website_dataset.csv"

if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Fused dataset not found: {DATA_PATH}\n"
        "Run part_c_data_fusion.py first."
    )

df = pd.read_csv(DATA_PATH, low_memory=False)

print("=" * 60)
print("PART E: EDA OF FUSED WEBSITE DATASET")
print("=" * 60)

print("\nDataset shape:", df.shape)
print("\nColumns:")
print(df.columns.tolist())

print("\nFirst five rows:")
print(df.head().to_string())

# ---------------------------------------------------
# 1. DATA OVERVIEW
# ---------------------------------------------------

overview = pd.DataFrame({
    "column": df.columns,
    "data_type": df.dtypes.astype(str).values,
    "missing_values": df.isna().sum().values,
    "missing_percentage": (
        df.isna().mean().values * 100
    ).round(2),
    "unique_values": df.nunique(dropna=True).values
})

overview.to_csv(OUTPUT_DIR / "eda_data_overview.csv", index=False)

print("\n--- Data Overview ---")
print(overview.to_string(index=False))

# Exclude identifiers from numerical analysis.
# fusion_key may look numeric but is an identifier, not a measurement.
id_columns = {
    "record_id",
    "fusion_key",
    "id",
}

numeric_columns = [
    col for col in df.select_dtypes(include="number").columns
    if col.lower() not in id_columns
]

if not numeric_columns:
    raise ValueError("No suitable numerical columns found.")

# ---------------------------------------------------
# 2. UNIVARIATE ANALYSIS
# ---------------------------------------------------

print("\n--- Univariate Numerical Statistics ---")

stats = df[numeric_columns].describe(
    percentiles=[0.25, 0.50, 0.75]
).T

stats = stats.rename(columns={
    "25%": "Q1",
    "50%": "Median",
    "75%": "Q3",
    "std": "Standard_Deviation",
    "min": "Minimum",
    "max": "Maximum",
    "mean": "Mean",
})

stats.to_csv(OUTPUT_DIR / "eda_numerical_statistics.csv")

print(stats.to_string())

# Select meaningful website features available in this dataset.
preferred_features = [
    "url_length",
    "num_dots",
    "num_subdirs",
    "num_params",
    "special_char_count",
    "digits_count",
    "entropy",
]

plot_features = [
    col for col in preferred_features
    if col in df.columns and col in numeric_columns
]

# Use available numeric features if none of the preferred columns exist.
if not plot_features:
    plot_features = numeric_columns[:6]

for col in plot_features:
    values = pd.to_numeric(df[col], errors="coerce").dropna()

    if values.empty:
        continue

    # Histogram
    plt.figure(figsize=(8, 5))
    plt.hist(values, bins=30, edgecolor="black")
    plt.title(f"Distribution of {col}")
    plt.xlabel(col)
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.savefig(
        OUTPUT_DIR / f"histogram_{col}.png",
        dpi=150
    )
    plt.close()

    # Boxplot
    plt.figure(figsize=(8, 4))
    plt.boxplot(values, vert=False)
    plt.title(f"Boxplot of {col}")
    plt.xlabel(col)
    plt.tight_layout()
    plt.savefig(
        OUTPUT_DIR / f"boxplot_{col}.png",
        dpi=150
    )
    plt.close()

print("\nUnivariate charts saved.")

# ---------------------------------------------------
# 3. BIVARIATE ANALYSIS
# ---------------------------------------------------

# A. Original label versus API match status
if "label" in df.columns and "api_match_status" in df.columns:

    cross_table = pd.crosstab(
        df["label"].fillna("Missing").astype(str),
        df["api_match_status"].fillna("Missing").astype(str)
    )

    cross_table.to_csv(
        OUTPUT_DIR / "label_vs_api_match_status.csv"
    )

    print("\n--- Label vs API Match Status ---")
    print(cross_table.to_string())

    ax = cross_table.plot(
        kind="bar",
        figsize=(9, 5)
    )
    ax.set_title("Original Label vs API Match Status")
    ax.set_xlabel("Original Dataset Label")
    ax.set_ylabel("Number of Records")
    plt.xticks(rotation=0)
    plt.legend(title="API Match Status")
    plt.tight_layout()
    plt.savefig(
        OUTPUT_DIR / "label_vs_api_match_status.png",
        dpi=150
    )
    plt.close()

# B. URL length versus entropy, colored by original label
if {"url_length", "entropy"}.issubset(df.columns):

    scatter_cols = ["url_length", "entropy"]
    if "label" in df.columns:
        scatter_cols.append("label")

    scatter_df = df[scatter_cols].copy()

    # Sample rows for faster plotting on a large dataset.
    scatter_df = scatter_df.dropna(
        subset=["url_length", "entropy"]
    )

    if len(scatter_df) > 5000:
        scatter_df = scatter_df.sample(
            n=5000,
            random_state=42
        )

    plt.figure(figsize=(8, 5))

    if "label" in scatter_df.columns:
        for label_value, group in scatter_df.groupby(
            "label", dropna=False
        ):
            plt.scatter(
                group["url_length"],
                group["entropy"],
                alpha=0.5,
                s=12,
                label=str(label_value)
            )
        plt.legend(title="Original Label")
    else:
        plt.scatter(
            scatter_df["url_length"],
            scatter_df["entropy"],
            alpha=0.5,
            s=12
        )

    plt.title("URL Length vs Entropy")
    plt.xlabel("URL Length")
    plt.ylabel("URL Entropy")
    plt.tight_layout()
    plt.savefig(
        OUTPUT_DIR / "url_length_vs_entropy.png",
        dpi=150
    )
    plt.close()

# C. API-provided status category distribution
api_status_col = next(
    (
        col for col in ["api_api_status", "api_status"]
        if col in df.columns
    ),
    None
)

if api_status_col:
    status_counts = (
        df[api_status_col]
        .fillna("Missing / Unmatched")
        .astype(str)
        .value_counts()
    )

    status_counts.to_csv(
        OUTPUT_DIR / "api_status_counts.csv",
        header=["record_count"]
    )

    plt.figure(figsize=(9, 5))
    status_counts.head(15).plot(kind="bar")
    plt.title("API Status Distribution in Fused Dataset")
    plt.xlabel("API Status")
    plt.ylabel("Number of Records")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(
        OUTPUT_DIR / "api_status_distribution.png",
        dpi=150
    )
    plt.close()

print("\nBivariate charts and tables saved.")

# ---------------------------------------------------
# 4. MULTIVARIATE ANALYSIS
# ---------------------------------------------------

# Correlation analysis for original numerical features.
# Exclude identifier columns and columns with no variation.
corr_columns = [
    col for col in numeric_columns
    if df[col].nunique(dropna=True) > 1
]

if len(corr_columns) >= 2:

    corr = df[corr_columns].corr()

    corr.to_csv(OUTPUT_DIR / "correlation_matrix.csv")

    # Draw correlation heatmap using matplotlib only.
    fig, ax = plt.subplots(figsize=(10, 8))

    image = ax.imshow(
        corr.values,
        aspect="auto",
        vmin=-1,
        vmax=1
    )

    ax.set_xticks(range(len(corr.columns)))
    ax.set_yticks(range(len(corr.index)))

    ax.set_xticklabels(
        corr.columns,
        rotation=90
    )
    ax.set_yticklabels(corr.index)

    ax.set_title("Correlation Heatmap of Numerical Features")

    fig.colorbar(
        image,
        ax=ax,
        label="Correlation Coefficient"
    )

    plt.tight_layout()
    plt.savefig(
        OUTPUT_DIR / "correlation_heatmap.png",
        dpi=150
    )
    plt.close()

    print("\n--- Correlation Matrix ---")
    print(corr.round(3).to_string())

# Group-wise numerical analysis by API match status.
if "api_match_status" in df.columns:

    available_group_features = [
        col for col in [
            "url_length",
            "num_dots",
            "num_subdirs",
            "num_params",
            "entropy",
        ]
        if col in df.columns
    ]

    if available_group_features:
        grouped = df.groupby(
            "api_match_status"
        )[available_group_features].agg(
            ["count", "mean", "median", "std"]
        )

        grouped.to_csv(
            OUTPUT_DIR / "api_match_group_analysis.csv"
        )

        print("\n--- Numerical Features by API Match Status ---")
        print(grouped.to_string())

        for col in available_group_features:
            group_data = []

            for group_name, group in df.groupby(
                "api_match_status"
            ):
                vals = pd.to_numeric(
                    group[col],
                    errors="coerce"
                ).dropna()

                if not vals.empty:
                    group_data.append((str(group_name), vals))

            if group_data:
                plt.figure(figsize=(9, 5))
                plt.boxplot(
                    [item[1] for item in group_data],
                    tick_labels=[item[0] for item in group_data]
                )
                plt.title(
                    f"{col} by API Match Status"
                )
                plt.xlabel("API Match Status")
                plt.ylabel(col)
                plt.xticks(rotation=20)
                plt.tight_layout()
                plt.savefig(
                    OUTPUT_DIR /
                    f"{col}_by_api_match_status.png",
                    dpi=150
                )
                plt.close()

# ---------------------------------------------------
# 5. FINAL SUMMARY
# ---------------------------------------------------

print("\n" + "=" * 60)
print("PART E EDA COMPLETED")
print("=" * 60)

print("Dataset shape:", df.shape)
print("Numerical features analyzed:", plot_features)
print("EDA output folder:", OUTPUT_DIR.resolve())

print("\nGenerated outputs include:")
print("- eda_data_overview.csv")
print("- eda_numerical_statistics.csv")
print("- histograms and boxplots")
print("- label_vs_api_match_status.png (when available)")
print("- url_length_vs_entropy.png (when available)")
print("- api_status_distribution.png (when available)")
print("- correlation_heatmap.png (when available)")
print("- api_match_group_analysis.csv (when available)")