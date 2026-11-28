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
INPUT_FILE = os.path.join(BASE_DIR, "csv", "fused", "fused_fred.csv")

EDA_DIR = os.path.join(BASE_DIR, "EDA", "FRED")
PLOTS_DIR = os.path.join(EDA_DIR, "plots")
REPORT_DIR = os.path.join(EDA_DIR, "reports")

os.makedirs(PLOTS_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(f"Missing fused CSV: {INPUT_FILE}")

df = pd.read_csv(INPUT_FILE, low_memory=False)
df.columns = df.columns.astype(str).str.strip()

fred_cols = [
    c for c in ["Year", "GDP (in billion USD)", "Inflation Rate (%)", "Unemployment Rate (%)", "Economic Growth (%)"]
    if c in df.columns
]
for c in fred_cols:
    df[c] = pd.to_numeric(df[c], errors="coerce")

if fred_cols:
    df[fred_cols].describe().T.round(4).to_csv(os.path.join(REPORT_DIR, "fred_summary_statistics.csv"))

# Graph 1: Unemployment Rate Histogram (Light Indigo)
if "Unemployment Rate (%)" in df.columns and df["Unemployment Rate (%)"].dropna().shape[0] > 0:
    plt.figure(figsize=(8, 4.5))
    plt.hist(df["Unemployment Rate (%)"].dropna(), bins=12, color="#818CF8", edgecolor="#4F46E5", alpha=0.85)
    plt.title("1. Unemployment Rate (%) Distribution", fontweight="bold")
    plt.xlabel("Unemployment Rate (%)")
    plt.ylabel("Frequency")
    plt.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.8)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "1_unemployment_histogram.png"), dpi=200)
    plt.close()

# Graph 2: Economic Growth Boxplot (Light Amber)
if "Economic Growth (%)" in df.columns and df["Economic Growth (%)"].dropna().shape[0] > 0:
    plt.figure(figsize=(8, 4.5))
    plt.boxplot(df["Economic Growth (%)"].dropna(), patch_artist=True, boxprops=dict(facecolor="#FDE68A", color="#D97706"), medianprops=dict(color="#92400E", linewidth=2))
    plt.title("2. Economic Growth (%) Spread", fontweight="bold")
    plt.ylabel("Economic Growth (%)")
    plt.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.8)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "2_growth_boxplot.png"), dpi=200)
    plt.close()

# Graph 3: Inflation vs Unemployment Scatter (Light Cyan)
if "Inflation Rate (%)" in df.columns and "Unemployment Rate (%)" in df.columns:
    pair = df[["Inflation Rate (%)", "Unemployment Rate (%)"]].dropna()
    if len(pair) > 1:
        plt.figure(figsize=(8, 4.5))
        plt.scatter(pair["Inflation Rate (%)"], pair["Unemployment Rate (%)"], color="#06B6D4", alpha=0.75, edgecolors="#FFFFFF", s=45)
        plt.title("3. Inflation Rate vs. Unemployment Rate", fontweight="bold")
        plt.xlabel("Inflation Rate (%)")
        plt.ylabel("Unemployment Rate (%)")
        plt.grid(True, color="#E2E8F0", linestyle="--", alpha=0.8)
        plt.tight_layout()
        plt.savefig(os.path.join(PLOTS_DIR, "3_inflation_vs_unemployment.png"), dpi=200)
        plt.close()

# Graph 4: Top Countries by Growth Bar Chart (Pastel Palette)
if "Country" in df.columns and "Economic Growth (%)" in df.columns:
    g_df = df[["Country", "Economic Growth (%)"]].dropna().groupby("Country", as_index=False)["Economic Growth (%)"].mean().sort_values("Economic Growth (%)", ascending=False).head(8)
    if not g_df.empty:
        colors = ["#93C5FD", "#A7F3D0", "#FDE68A", "#DDD6FE", "#FBCFE8", "#A5F3FC", "#C7D2FE", "#FED7AA"]
        plt.figure(figsize=(8, 4.5))
        plt.bar(g_df["Country"], g_df["Economic Growth (%)"], color=colors[:len(g_df)], edgecolor="#64748B")
        plt.title("4. Average Economic Growth by Country", fontweight="bold")
        plt.xlabel("Country")
        plt.ylabel("Avg Growth (%)")
        plt.xticks(rotation=25, ha="right")
        plt.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.8)
        plt.tight_layout()
        plt.savefig(os.path.join(PLOTS_DIR, "4_country_growth_bar.png"), dpi=200)
        plt.close()

print("FRED EDA complete. 4 light-themed charts saved in:", PLOTS_DIR)