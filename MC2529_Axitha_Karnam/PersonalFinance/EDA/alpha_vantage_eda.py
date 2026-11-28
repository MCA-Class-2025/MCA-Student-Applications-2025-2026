import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams["figure.facecolor"] = "#FFFFFF"
plt.rcParams["axes.facecolor"] = "#F8FAFC"
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.labelcolor"] = "#1E293B"
plt.rcParams["xtick.color"] = "#334155"
plt.rcParams["ytick.color"] = "#334155"
plt.rcParams["text.color"] = "#1E293B"

EDA_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(EDA_DIR)
FUSED_ALPHA_CSV = os.path.join(PROJECT_ROOT, "csv", "fused", "fused_alpha_vantage.csv")

OUTPUT_DIR = os.path.join(EDA_DIR, "Alpha_Vantage_Results")
STATISTICS_DIR = os.path.join(OUTPUT_DIR, "statistics")
PLOTS_DIR = os.path.join(OUTPUT_DIR, "plots")

os.makedirs(STATISTICS_DIR, exist_ok=True)
os.makedirs(PLOTS_DIR, exist_ok=True)

if not os.path.exists(FUSED_ALPHA_CSV):
    raise FileNotFoundError(f"Missing fused CSV: {FUSED_ALPHA_CSV}")

df = pd.read_csv(FUSED_ALPHA_CSV, low_memory=False)
df.columns = df.columns.astype(str).str.strip()

num_cols = [
    c for c in ["Open", "High", "Low", "Close", "Volume", "SMA_10", "EMA_10", "Volatility", "Economic_Score", "Close_Next"]
    if c in df.columns
]
for c in num_cols:
    df[c] = pd.to_numeric(df[c], errors="coerce")

if num_cols:
    df[num_cols].describe().T.round(4).to_csv(os.path.join(STATISTICS_DIR, "alpha_summary_statistics.csv"))

# Graph 1: Close Price Histogram (Light Blue)
if "Close" in df.columns and df["Close"].dropna().shape[0] > 0:
    plt.figure(figsize=(8, 4.5))
    plt.hist(df["Close"].dropna(), bins=18, color="#3B82F6", edgecolor="#1D4ED8", alpha=0.85)
    plt.title("1. Distribution of Stock Close Price", fontweight="bold")
    plt.xlabel("Close Price")
    plt.ylabel("Frequency")
    plt.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.8)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "1_close_histogram.png"), dpi=200)
    plt.close()

# Graph 2: Volatility Boxplot (Light Mint)
if "Volatility" in df.columns and df["Volatility"].dropna().shape[0] > 0:
    plt.figure(figsize=(8, 4.5))
    plt.boxplot(df["Volatility"].dropna(), patch_artist=True, boxprops=dict(facecolor="#A7F3D0", color="#059669"), medianprops=dict(color="#065F46", linewidth=2))
    plt.title("2. Volatility Spread & Outliers", fontweight="bold")
    plt.ylabel("Volatility")
    plt.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.8)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "2_volatility_boxplot.png"), dpi=200)
    plt.close()

# Graph 3: Volume vs Close Scatter (Light Violet)
if "Volume" in df.columns and "Close" in df.columns:
    pair = df[["Volume", "Close"]].dropna()
    if len(pair) > 1:
        plt.figure(figsize=(8, 4.5))
        plt.scatter(pair["Volume"], pair["Close"], color="#8B5CF6", alpha=0.75, edgecolors="#FFFFFF", s=45)
        plt.title("3. Trading Volume vs. Close Price", fontweight="bold")
        plt.xlabel("Volume")
        plt.ylabel("Close")
        plt.grid(True, color="#E2E8F0", linestyle="--", alpha=0.8)
        plt.tight_layout()
        plt.savefig(os.path.join(PLOTS_DIR, "3_volume_vs_close.png"), dpi=200)
        plt.close()

# Graph 4: Market Sentiment Bar Chart (Light Pastel Palette)
if "Market_Sentiment" in df.columns and df["Market_Sentiment"].dropna().shape[0] > 0:
    counts = df["Market_Sentiment"].fillna("Unknown").astype(str).value_counts().head(8)
    colors = ["#93C5FD", "#A7F3D0", "#FDE68A", "#DDD6FE", "#FBCFE8", "#A5F3FC", "#C7D2FE", "#FED7AA"]
    plt.figure(figsize=(8, 4.5))
    plt.bar(counts.index, counts.values, color=colors[:len(counts)], edgecolor="#64748B")
    plt.title("4. Market Sentiment Breakdown", fontweight="bold")
    plt.xlabel("Market Sentiment")
    plt.ylabel("Count")
    plt.xticks(rotation=25, ha="right")
    plt.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.8)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "4_sentiment_bar.png"), dpi=200)
    plt.close()

print("Alpha Vantage EDA complete. 4 light-themed charts saved in:", PLOTS_DIR)