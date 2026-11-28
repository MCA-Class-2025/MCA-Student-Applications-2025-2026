
import os
import json
import ast
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# SCAMSHIELD AI - EXPLORATORY DATA ANALYSIS
# ==========================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

FILE = os.path.join(BASE_DIR, "data", "fused_dataset.csv")
OUTPUT = os.path.join(BASE_DIR, "outputs")

os.makedirs(OUTPUT, exist_ok=True)

df = pd.read_csv(FILE)

print("=" * 55)
print("SCAMSHIELD AI - EDA REPORT")
print("=" * 55)

print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate records:", df.duplicated().sum())


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def find_column(keyword):
    for col in df.columns:
        if keyword.lower() in col.lower():
            return col
    return None


def save_graph(filename):
    plt.tight_layout()
    plt.savefig(
        os.path.join(OUTPUT, filename),
        dpi=300,
        bbox_inches="tight"
    )
    plt.close()
    print("Created:", filename)


# ==========================================
# 1. SCAM VS LEGITIMATE
# ==========================================

classification_col = find_column("LLM_Classification")

if classification_col:

    counts = (
        df[classification_col]
        .fillna("Unavailable")
        .astype(str)
        .value_counts()
    )

    
# 1. SCAM VS LEGITIMATE CLASSIFICATION

classification_col = find_column("LLM_Classification")

if classification_col:
    classification_data = df[classification_col].astype(str).str.strip().str.lower()

    # Keep only actual classifications
    classification_data = classification_data[
        classification_data.isin(["scam", "legitimate"])
    ]

    if not classification_data.empty:
        counts = classification_data.value_counts().reindex(
            ["scam", "legitimate"], fill_value=0
        )

        plt.figure(figsize=(9, 5))
        bars = plt.bar(
            ["Scam", "Legitimate"],
            counts.values,
            color=["#e74c3c", "#2ecc71"],
            width=0.5
        )

        plt.title("Scam vs Legitimate Message Distribution",
                  fontsize=15, fontweight="bold")
        plt.xlabel("Message Classification")
        plt.ylabel("Number of Messages")

        for bar, value in zip(bars, counts.values):
            plt.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height(),
                f"{value}",
                ha="center",
                va="bottom",
                fontsize=12,
                fontweight="bold"
            )

        plt.ylim(0, max(counts.values) + 1)
        plt.tight_layout()
        save_graph("01_scam_classification.png")

    else:
        print("Graph 1 skipped: No Scam or Legitimate classifications found.")
else:
    print("Graph 1 skipped: Classification column not found.")


# ==========================================

# ==========================================
# 2. LLM RISK SCORE DISTRIBUTION
# ==========================================

risk_col = find_column("LLM_Risk_Score")
classification_col = find_column("LLM_Classification")

if risk_col and classification_col:

    # Keep only actual LLM classifications
    valid_records = df[
        df[classification_col]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin(["scam", "legitimate"])
    ]

    risk = pd.to_numeric(
        valid_records[risk_col],
        errors="coerce"
    ).dropna()

    if not risk.empty:

        plt.figure(figsize=(9, 5))

        plt.hist(
            risk,
            bins=10,
            color="#3498db",
            edgecolor="black",
            alpha=0.85
        )

        plt.title(
            "LLM Risk Score Distribution",
            fontsize=15,
            fontweight="bold"
        )
        plt.xlabel("Risk Score (0-100)")
        plt.ylabel("Number of Messages")
        plt.xlim(0, 100)
        plt.grid(axis="y", alpha=0.3)

        plt.tight_layout()
        save_graph("02_risk_distribution.png")

    else:
        print("Graph 2 skipped: No valid risk scores found.")

else:
    print("Graph 2 skipped: Required columns not found.")

# ==========================================
# 3. RISK CATEGORY DISTRIBUTION
# ==========================================


# ==========================================
# 3. RISK CATEGORY DISTRIBUTION
# ==========================================

risk_col = find_column("LLM_Risk_Score")
classification_col = find_column("LLM_Classification")

if risk_col and classification_col:

    valid_records = df[
        df[classification_col]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin(["scam", "legitimate"])
    ]

    risk = pd.to_numeric(
        valid_records[risk_col],
        errors="coerce"
    ).dropna()

    # Keep scores within the valid 0-100 range
    risk = risk[risk.between(0, 100)]

    if not risk.empty:

        categories = pd.cut(
            risk,
            bins=[-1, 30, 60, 100],
            labels=["Low", "Medium", "High"]
        )

        counts = categories.value_counts().reindex(
            ["Low", "Medium", "High"],
            fill_value=0
        )

        plt.figure(figsize=(9, 5))

        bars = plt.bar(
            counts.index,
            counts.values,
            color=["#2ecc71", "#f1c40f", "#e74c3c"],
            width=0.55
        )

        plt.title(
            "Risk Category Distribution",
            fontsize=15,
            fontweight="bold"
        )
        plt.xlabel("Risk Category")
        plt.ylabel("Number of Messages")

        for bar, value in zip(bars, counts.values):
            plt.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height(),
                str(value),
                ha="center",
                va="bottom",
                fontweight="bold"
            )

        plt.ylim(0, max(counts.values) + 1)
        plt.grid(axis="y", alpha=0.25)
        plt.tight_layout()

        save_graph("03_risk_categories.png")

    else:
        print("Graph 3 skipped: No valid risk scores found.")

else:
    print("Graph 3 skipped: Required columns not found.")


# ==========================================
# 4. API STATUS COMPARISON
# ==========================================

api_status_columns = [
    "SafeBrowsing_Status",
    "VirusTotal_Status",
    "AbuseIPDB_Status",
    "PhishTank_Status",
    "URLhaus_Status"
]

available_columns = [
    col for col in api_status_columns
    if col in df.columns
]

if available_columns:

    api_counts = {}

    for col in available_columns:

        api_name = col.replace("_Status", "")

        statuses = (
            df[col]
            .fillna("not_checked")
            .astype(str)
            .str.lower()
        )

        api_counts[api_name] = (
            statuses.isin(
                ["success", "found", "checked", "no_match",
                 "no_results"]
            ).sum()
        )

    
# ==========================================
# 4. SECURITY API RESPONSE COMPARISON
# ==========================================

api_names = [
    "SafeBrowsing",
    "VirusTotal",
    "AbuseIPDB",
    "PhishTank",
    "URLhaus"
]

api_series = pd.Series(api_counts).reindex(
    api_names, fill_value=0
)

plt.figure(figsize=(10, 6))

bars = plt.bar(
    api_series.index,
    api_series.values,
    color=["#3498db", "#9b59b6", "#e67e22", "#2ecc71", "#e74c3c"],
    width=0.6
)

plt.title(
    "Security API Usable Response Comparison",
    fontsize=15,
    fontweight="bold"
)
plt.xlabel("Security APIs")
plt.ylabel("Number of Usable Responses")
plt.xticks(rotation=20, ha="right")

for bar, value in zip(bars, api_series.values):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height(),
        str(value),
        ha="center",
        va="bottom",
        fontweight="bold"
    )

plt.ylim(0, max(api_series.values) + 1)
plt.grid(axis="y", alpha=0.25)
plt.tight_layout()

save_graph("04_api_comparison.png")


# ==========================================
# 5. MISSING VALUES ANALYSIS
# ==========================================

missing = df.isnull().sum()
missing = missing[missing > 0].sort_values(
    ascending=False
)

if not missing.empty:

    plt.figure(figsize=(10, 6))
    missing.plot(kind="bar")

    plt.title("Missing Values by Column")
    plt.xlabel("Dataset Columns")
    plt.ylabel("Missing Values")
    plt.xticks(rotation=75, ha="right")

    save_graph("05_missing_values.png")


# ==========================================
# 6. ABUSEIPDB SCORE
# ==========================================


# ==========================================
# 6. ABUSEIPDB CONFIDENCE SCORE
# ==========================================

abuse_col = find_column("AbuseIPDB_Score")

if abuse_col:

    abuse = pd.to_numeric(
        df[abuse_col],
        errors="coerce"
    ).dropna()

    # Valid AbuseIPDB confidence scores range from 0 to 100
    abuse = abuse[abuse.between(0, 100)]

    if not abuse.empty:

        plt.figure(figsize=(9, 5))

        plt.boxplot(
            abuse,
            patch_artist=True,
            boxprops=dict(facecolor="#3498db"),
            medianprops=dict(color="red", linewidth=2)
        )

        # Display individual observations
        plt.scatter(
            [1] * len(abuse),
            abuse,
            color="#e74c3c",
            zorder=3,
            label="Actual Scores"
        )

        plt.title(
            "AbuseIPDB Confidence Score Analysis",
            fontsize=15,
            fontweight="bold"
        )
        plt.ylabel("Abuse Confidence Score (0-100)")
        plt.xticks([1], ["AbuseIPDB"])
        plt.ylim(0, 105)
        plt.grid(axis="y", alpha=0.25)
        plt.legend()

        plt.text(
            1.15, 95,
            f"Records: {len(abuse)}",
            fontsize=10
        )

        plt.tight_layout()
        save_graph("06_abuseipdb_score.png")

    else:
        print("Graph 6 skipped: No valid AbuseIPDB scores found.")

else:
    print("Graph 6 skipped: AbuseIPDB score column not found.")



# ==========================================
# 7. VIRUSTOTAL DETECTIONS
# ==========================================

# ==========================================
# 7. VIRUSTOTAL MALICIOUS DETECTIONS
# ==========================================

virus_col = find_column("VirusTotal_Detections")

if virus_col:

    def extract_detections(value):

        if pd.isna(value):
            return None

        try:
            if isinstance(value, (int, float)):
                return float(value)

            data = json.loads(str(value))

            if isinstance(data, dict):

                for key in ["malicious", "malicious_count", "detections"]:
                    if key in data:
                        return float(data[key])

                if isinstance(data.get("last_analysis_stats"), dict):
                    return float(
                        data["last_analysis_stats"].get("malicious", 0)
                    )

        except (ValueError, TypeError, AttributeError):
            pass

        return pd.to_numeric(value, errors="coerce")

    virus = df[virus_col].apply(extract_detections).dropna()

    # Detection counts cannot be negative
    virus = virus[virus >= 0]

    if not virus.empty:

        detection_counts = virus.value_counts().sort_index()

        plt.figure(figsize=(9, 5))

        bars = plt.bar(
            detection_counts.index.astype(str),
            detection_counts.values,
            color="#8e44ad",
            edgecolor="black",
            width=0.6
        )

        plt.title(
            "VirusTotal Malicious Detection Analysis",
            fontsize=15,
            fontweight="bold"
        )
        plt.xlabel("Number of Malicious Detections")
        plt.ylabel("Number of Records")

        for bar, value in zip(bars, detection_counts.values):
            plt.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height(),
                str(value),
                ha="center",
                va="bottom",
                fontweight="bold"
            )

        plt.grid(axis="y", alpha=0.25)
        plt.tight_layout()

        save_graph("07_virustotal_detections.png")

    else:
        print("Graph 7 skipped: No valid VirusTotal detection counts found.")

else:
    print("Graph 7 skipped: VirusTotal column not found.")


# ==========================================
# 8. CORRELATION HEATMAP
# ==========================================


# ==========================================
# 8. CORRELATION HEATMAP
# ==========================================

# Select meaningful numeric columns only
important_columns = [
    "LLM_Risk_Score",
    "AbuseIPDB_Score",
    "AbuseIPDB_Reports",
    "VirusTotal_Detections",
    "APIs_Checked_Count",
    "APIs_With_Usable_Response"
]

available_columns = [
    col for col in important_columns if col in df.columns
]

if len(available_columns) >= 2:

    numeric_df = df[available_columns].apply(
        pd.to_numeric,
        errors="coerce"
    )

    # Remove columns with insufficient data or no variation
    numeric_df = numeric_df.dropna(axis=1, how="all")
    numeric_df = numeric_df.loc[:, numeric_df.nunique() > 1]

    if numeric_df.shape[1] >= 2:

        correlation = numeric_df.corr(min_periods=3)

        if correlation.notna().sum().sum() >= 2:

            plt.figure(figsize=(10, 7))

            plt.imshow(
                correlation,
                cmap="coolwarm",
                vmin=-1,
                vmax=1
            )

            plt.colorbar(label="Pearson Correlation")

            plt.xticks(
                range(len(correlation.columns)),
                correlation.columns,
                rotation=40,
                ha="right"
            )

            plt.yticks(
                range(len(correlation.columns)),
                correlation.columns
            )

            # Display correlation values
            for i in range(len(correlation.columns)):
                for j in range(len(correlation.columns)):
                    value = correlation.iloc[i, j]

                    if pd.notna(value):
                        plt.text(
                            j, i, f"{value:.2f}",
                            ha="center",
                            va="center",
                            fontsize=9
                        )

            plt.title(
                "Correlation Heatmap - ScamShield AI",
                fontsize=15,
                fontweight="bold"
            )

            plt.tight_layout()
            save_graph("08_correlation_heatmap.png")

        else:
            print("Graph 8 skipped: Insufficient correlation data.")

    else:
        print("Graph 8 skipped: Not enough varying numeric columns.")

else:
    print("Graph 8 skipped: Required numeric columns not found.")

# ==========================================
# FINAL EDA SUMMARY
# ==========================================

print("\n" + "=" * 55)
print("EDA COMPLETED SUCCESSFULLY")
print("=" * 55)

print("Dataset shape:", df.shape)
print("Duplicate records:", df.duplicated().sum())

print("\nGenerated visualizations:")

for file in sorted(os.listdir(OUTPUT)):
    if file.endswith(".png"):
        print("-", file)

print("\nOutput folder:", OUTPUT)

if len(df) < 30:
    print(
        "\nNOTE: Small dataset. Visualizations are descriptive "
        "and should not be treated as statistically representative."
    )
