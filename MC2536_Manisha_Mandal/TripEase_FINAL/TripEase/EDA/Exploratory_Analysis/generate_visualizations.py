"""Generate the final TripEase PNG charts from bundled datasets."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
DATA = ROOT / "Main_Project" / "data"
OUT = ROOT / "Dashboard"
OUT.mkdir(parents=True, exist_ok=True)
sns.set_theme(style="whitegrid", context="notebook")

def read(path):
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try: return pd.read_csv(path, encoding=enc)
        except UnicodeDecodeError: pass
    raise UnicodeError(path)

raw = read(DATA / "Top Indian Places to Visit.csv")
raw.columns = [str(c).strip() for c in raw.columns]
raw = raw.loc[:, ~pd.Index(raw.columns).str.startswith("Unnamed:")]
for col in ["Entrance Fee in INR", "Google review rating", "time needed to visit in hrs",
            "Establishment Year", "Number of google review in lakhs"]:
    if col in raw: raw[col] = pd.to_numeric(raw[col], errors="coerce")
fee = raw["Entrance Fee in INR"].dropna().clip(lower=0)
rating = raw["Google review rating"].dropna()
duration = raw["time needed to visit in hrs"].dropna()
valid_rating = raw.loc[raw["Google review rating"].between(0,5)]
fused = read(DATA / "fused_dataset_geoapify.csv")
lat = pd.to_numeric(fused.get("lat"), errors="coerce")
lon = pd.to_numeric(fused.get("lon"), errors="coerce")
coord_valid = lat.between(6,38) & lon.between(68,98)
# Keep one consistent 16:9 output size at 1280 x 720 pixels.
def save(fig, name):
    fig.set_size_inches(12.8, 7.2)
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=100, facecolor="white", bbox_inches=None)
    plt.close(fig)

fig, ax = plt.subplots()
positive = fee[fee > 0]
ax.hist(np.log1p(positive), bins=24, edgecolor="white")
ax.set_title("Entrance Fee Distribution (Positive Fees; log1p scale)", weight="bold", fontsize=17)
ax.set_xlabel("log(1 + entrance fee in INR)")
ax.set_ylabel("Number of attractions")
ax.text(.99,.96,f"Records: {len(fee)} | Free/zero-fee: {(fee==0).sum()}",
        transform=ax.transAxes,ha="right",va="top",fontsize=10)
save(fig,"01_entrance_fee_distribution.png")

fig, ax = plt.subplots()
ax.hist(rating, bins=np.arange(0,5.26,.25), edgecolor="white")
ax.set_title("Google Review Rating Distribution", weight="bold", fontsize=17)
ax.set_xlabel("Google review rating (0–5)")
ax.set_ylabel("Number of attractions")
ax.set_xlim(0,5)
save(fig,"01b_google_rating_distribution.png")

fig, ax = plt.subplots()
ax.boxplot(np.log1p(fee), vert=False, showfliers=True, patch_artist=True,
           boxprops={"facecolor":"#8db7d8"}, medianprops={"color":"#202020","linewidth":2})
ax.set_title("Entrance Fee Spread (log1p INR; Outliers Shown)", weight="bold", fontsize=17)
ax.set_xlabel("log(1 + entrance fee in INR)")
ax.set_yticks([])
save(fig,"02_entrance_fee_boxplot.png")

plot_df = raw[["Entrance Fee in INR","Google review rating"]].dropna()
plot_df = plot_df[(plot_df["Entrance Fee in INR"]>=0)&plot_df["Google review rating"].between(0,5)].copy()
plot_df["log_fee"] = np.log1p(plot_df["Entrance Fee in INR"])
fig, ax = plt.subplots()
sns.regplot(data=plot_df,x="log_fee",y="Google review rating",lowess=True,
            scatter_kws={"alpha":.65,"s":34},line_kws={"color":"#c44e52"},ax=ax)
ax.set_title("Entrance Fee vs Google Review Rating",weight="bold",fontsize=17)
ax.set_xlabel("log(1 + entrance fee in INR)")
ax.set_ylabel("Google review rating (0–5)")
ax.text(.99,.03,"Association only; does not imply causation",transform=ax.transAxes,ha="right",fontsize=9)
save(fig,"03_relationship_fee_vs_rating.png")

plot_df = raw[["time needed to visit in hrs","Google review rating"]].dropna()
plot_df = plot_df[plot_df["time needed to visit in hrs"]>=0]
fig, ax = plt.subplots()
sns.regplot(data=plot_df,x="time needed to visit in hrs",y="Google review rating",lowess=True,
            scatter_kws={"alpha":.65,"s":34},line_kws={"color":"#c44e52"},ax=ax)
ax.set_title("Visit Duration vs Google Review Rating",weight="bold",fontsize=17)
ax.set_xlabel("Estimated visit duration (hours)")
ax.set_ylabel("Google review rating (0–5)")
ax.text(.99,.03,"Association only; does not imply causation",transform=ax.transAxes,ha="right",fontsize=9)
save(fig,"04_relationship_duration_vs_rating.png")

numeric = raw.select_dtypes(include="number")
corr = numeric.corr()
fig, ax = plt.subplots()
sns.heatmap(corr,annot=True,fmt=".2f",cmap="vlag",center=0,square=False,
            linewidths=.5,cbar_kws={"shrink":.8},ax=ax)
ax.set_title("Correlation Heatmap – Original Attraction Dataset",weight="bold",fontsize=17)
save(fig,"05_original_correlation_heatmap.png")

fig, ax = plt.subplots()
counts = [int(coord_valid.sum()), int((~coord_valid).sum())]
bars=ax.bar(["Valid India-range coordinates","Missing / out-of-range"],counts,
            color=["#4c9f70","#d98282"])
ax.bar_label(bars,padding=4)
ax.set_title("Coordinate Quality in Geoapify-Enriched Dataset",weight="bold",fontsize=17)
ax.set_ylabel("Attraction records")
ax.set_ylim(0,max(counts+[1])*1.15)
ax.text(.99,.96,f"Valid bounds: latitude 6–38°N, longitude 68–98°E",
        transform=ax.transAxes,ha="right",va="top",fontsize=10)
save(fig,"06_fusion_geoapify_coverage.png")

group_col = "State" if "State" in raw.columns else "Zone"
top = raw[group_col].fillna("Unknown").value_counts().head(10).sort_values()
fig, ax = plt.subplots()
bars=ax.barh(top.index.astype(str),top.values,color="#6a9ec4")
ax.bar_label(bars,padding=3)
ax.set_title(f"Top 10 {group_col} Areas by Attraction Records",weight="bold",fontsize=17)
ax.set_xlabel("Number of attractions")
save(fig,"07_destination_area_counts.png")

if "Type" in raw.columns:
    top_type=raw["Type"].fillna("Unknown").value_counts().head(10).sort_values()
    fig,ax=plt.subplots()
    bars=ax.barh(top_type.index.astype(str),top_type.values,color="#9b87bd")
    ax.bar_label(bars,padding=3)
    ax.set_title("Most Common Attraction Types",weight="bold",fontsize=17)
    ax.set_xlabel("Number of attractions")
    save(fig,"08_attraction_type_counts.png")

print(f"Generated {len(list(OUT.glob('*.png')))} PNG charts in {OUT}")
print(f"Geo coordinates valid: {int(coord_valid.sum())}; missing/out-of-range: {int((~coord_valid).sum())}")
