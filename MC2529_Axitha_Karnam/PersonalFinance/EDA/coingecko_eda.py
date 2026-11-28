import os
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["figure.facecolor"] = "#FFFFFF"
plt.rcParams["axes.facecolor"] = "#F8FAFC"
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.labelcolor"] = "#1E293B"
plt.rcParams["xtick.color"] = "#334155"
plt.rcParams["ytick.color"] = "#334155"
plt.rcParams["text.color"] = "#1E293B"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_FILE = os.path.join(BASE_DIR, "csv", "fused", "fused_coingecko.csv")

EDA_DIR = os.path.join(BASE_DIR, "EDA", "CoinGecko")
PLOTS_DIR = os.path.join(EDA_DIR, "plots")
REPORT_DIR = os.path.join(EDA_DIR, "reports")

os.makedirs(PLOTS_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(f"Missing fused CSV: {INPUT_FILE}")

df = pd.read_csv(INPUT_FILE, low_memory=False)
df.columns = df.columns.astype(str).str.strip()

crypto_cols = [
    c for c in ["Price Usd", "Volume24h", "MarketCap", "Dominance", "YtdPriceChangePercentage", "circulatingSupply"]
    if c in df.columns
]
for c in crypto_cols:
    df[c] = pd.to_numeric(df[c], errors="coerce")

if crypto_cols:
    df[crypto_cols].describe().T.round(4).to_csv(os.path.join(REPORT_DIR, "coingecko_summary_statistics.csv"))

# Graph 1: Market Cap Histogram (Light Amber)
if "MarketCap" in df.columns and df["MarketCap"].dropna().shape[0] > 0:
    plt.figure(figsize=(8, 4.5))
    plt.hist(df["MarketCap"].dropna(), bins=15, color="#FBBF24", edgecolor="#D97706", alpha=0.85)
    plt.title("1. Market Cap Distribution", fontweight="bold")
    plt.xlabel("Market Cap")
    plt.ylabel("Frequency")
    plt.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.8)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "1_marketcap_histogram.png"), dpi=200)
    plt.close()

# Graph 2: Price Usd Boxplot (Light Sky Blue)
if "Price Usd" in df.columns and df["Price Usd"].dropna().shape[0] > 0:
    plt.figure(figsize=(8, 4.5))
    plt.boxplot(df["Price Usd"].dropna(), patch_artist=True, boxprops=dict(facecolor="#BAE6FD", color="#0284C7"), medianprops=dict(color="#0369A1", linewidth=2))
    plt.title("2. Crypto Price (USD) Spread", fontweight="bold")
    plt.ylabel("Price Usd")
    plt.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.8)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "2_price_boxplot.png"), dpi=200)
    plt.close()

# Graph 3: Market Cap vs 24h Volume Scatter (Light Teal)
if "MarketCap" in df.columns and "Volume24h" in df.columns:
    pair = df[["MarketCap", "Volume24h"]].dropna()
    if len(pair) > 1:
        plt.figure(figsize=(8, 4.5))
        plt.scatter(pair["MarketCap"], pair["Volume24h"], color="#14B8A6", alpha=0.75, edgecolors="#FFFFFF", s=45)
        plt.title("3. Market Cap vs. 24h Trading Volume", fontweight="bold")
        plt.xlabel("Market Cap")
        plt.ylabel("24h Volume")
        plt.grid(True, color="#E2E8F0", linestyle="--", alpha=0.8)
        plt.tight_layout()
        plt.savefig(os.path.join(PLOTS_DIR, "3_mcap_vs_volume.png"), dpi=200)
        plt.close()

# Graph 4: Top Coins by Market Cap Bar Chart (Pastel Palette)
if "Name" in df.columns and "MarketCap" in df.columns:
    top_df = df[["Name", "MarketCap"]].dropna().groupby("Name", as_index=False)["MarketCap"].mean().sort_values("MarketCap", ascending=False).head(8)
    if not top_df.empty:
        colors = ["#93C5FD", "#A7F3D0", "#FDE68A", "#DDD6FE", "#FBCFE8", "#A5F3FC", "#C7D2FE", "#FED7AA"]
        plt.figure(figsize=(8, 4.5))
        plt.bar(top_df["Name"], top_df["MarketCap"], color=colors[:len(top_df)], edgecolor="#64748B")
        plt.title("4. Top Cryptocurrencies by Market Cap", fontweight="bold")
        plt.xlabel("Cryptocurrency")
        plt.ylabel("Market Cap")
        plt.xticks(rotation=25, ha="right")
        plt.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.8)
        plt.tight_layout()
        plt.savefig(os.path.join(PLOTS_DIR, "4_top_coins_bar.png"), dpi=200)
        plt.close()

print("CoinGecko EDA complete. 4 light-themed charts saved in:", PLOTS_DIR)