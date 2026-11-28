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
INPUT_FILE = os.path.join(BASE_DIR, "csv", "fused", "fused_frankfurter.csv")

EDA_DIR = os.path.join(BASE_DIR, "EDA", "Frankfurter")
PLOTS_DIR = os.path.join(EDA_DIR, "plots")
REPORT_DIR = os.path.join(EDA_DIR, "reports")

os.makedirs(PLOTS_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(f"Missing fused CSV: {INPUT_FILE}")

df = pd.read_csv(INPUT_FILE, low_memory=False)
df.columns = df.columns.astype(str).str.strip()

econ_cols = [
    c for c in ["GDP (in billion USD)", "Inflation Rate (%)", "Unemployment Rate (%)", "Economic Growth (%)"]
    if c in df.columns
]
for c in econ_cols:
    df[c] = pd.to_numeric(df[c], errors="coerce")

if econ_cols:
    df[econ_cols].describe().T.round(4).to_csv(os.path.join(REPORT_DIR, "frankfurter_summary_statistics.csv"))

# Graph 1: GDP Histogram (Light Blue)
if "GDP (in billion USD)" in df.columns and df["GDP (in billion USD)"].dropna().shape[0] > 0:
    plt.figure(figsize=(8, 4.5))
    plt.hist(df["GDP (in billion USD)"].dropna(), bins=12, color="#60A5FA", edgecolor="#2563EB", alpha=0.85)
    plt.title("1. GDP Distribution (Billion USD)", fontweight="bold")
    plt.xlabel("GDP (in billion USD)")
    plt.ylabel("Frequency")
    plt.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.8)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "1_gdp_histogram.png"), dpi=200)
    plt.close()

# Graph 2: Inflation Boxplot (Light Rose)
if "Inflation Rate (%)" in df.columns and df["Inflation Rate (%)"].dropna().shape[0] > 0:
    plt.figure(figsize=(8, 4.5))
    plt.boxplot(df["Inflation Rate (%)"].dropna(), patch_artist=True, boxprops=dict(facecolor="#FBCFE8", color="#DB2777"), medianprops=dict(color="#9D174D", linewidth=2))
    plt.title("2. Inflation Rate (%) Spread", fontweight="bold")
    plt.ylabel("Inflation Rate (%)")
    plt.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.8)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "2_inflation_boxplot.png"), dpi=200)
    plt.close()

# Graph 3: Inflation vs Economic Growth Scatter (Light Emerald)
if "Inflation Rate (%)" in df.columns and "Economic Growth (%)" in df.columns:
    pair = df[["Inflation Rate (%)", "Economic Growth (%)"]].dropna()
    if len(pair) > 1:
        plt.figure(figsize=(8, 4.5))
        plt.scatter(pair["Inflation Rate (%)"], pair["Economic Growth (%)"], color="#10B981", alpha=0.75, edgecolors="#FFFFFF", s=45)
        plt.title("3. Inflation Rate vs. Economic Growth", fontweight="bold")
        plt.xlabel("Inflation Rate (%)")
        plt.ylabel("Economic Growth (%)")
        plt.grid(True, color="#E2E8F0", linestyle="--", alpha=0.8)
        plt.tight_layout()
        plt.savefig(os.path.join(PLOTS_DIR, "3_inflation_vs_growth.png"), dpi=200)
        plt.close()

# Graph 4: Country Average GDP Bar Chart (Pastel Palette)
if "Country" in df.columns and "GDP (in billion USD)" in df.columns:
    c_df = df[["Country", "GDP (in billion USD)"]].dropna().groupby("Country", as_index=False)["GDP (in billion USD)"].mean().sort_values("GDP (in billion USD)", ascending=False).head(8)
    if not c_df.empty:
        colors = ["#93C5FD", "#A7F3D0", "#FDE68A", "#DDD6FE", "#FBCFE8", "#A5F3FC", "#C7D2FE", "#FED7AA"]
        plt.figure(figsize=(8, 4.5))
        plt.bar(c_df["Country"], c_df["GDP (in billion USD)"], color=colors[:len(c_df)], edgecolor="#64748B")
        plt.title("4. Average GDP by Country", fontweight="bold")
        plt.xlabel("Country")
        plt.ylabel("Avg GDP (Billion USD)")
        plt.xticks(rotation=25, ha="right")
        plt.grid(axis="y", color="#E2E8F0", linestyle="--", alpha=0.8)
        plt.tight_layout()
        plt.savefig(os.path.join(PLOTS_DIR, "4_country_gdp_bar.png"), dpi=200)
        plt.close()

print("Frankfurter EDA complete. 4 light-themed charts saved in:", PLOTS_DIR)