"""EDA for the final combined food dataset. Saves figures in reports/eda."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

BASE_DIR=Path(__file__).resolve().parent
DATA_PATH=BASE_DIR/"data"/"new_fused_dataset.csv"
OUT=BASE_DIR/"reports"/"eda"
NUMERIC=["energy_kcal","fat_100g","sugars_100g","proteins_100g","carbohydrates_100g","sodium_mg","price_inr","serving_size_g"]


def save(fig,name):
    fig.tight_layout()
    fig.savefig(OUT/name,dpi=160,bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {OUT/name}")


def main():
    if not DATA_PATH.exists(): raise FileNotFoundError(DATA_PATH)
    OUT.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(DATA_PATH,low_memory=False)
    cols=[c for c in NUMERIC if c in df.columns]
    for c in cols: df[c]=pd.to_numeric(df[c],errors="coerce")
    print(f"Dataset: {df.shape[0]:,} rows × {df.shape[1]} columns")
    print("\nDescriptive statistics:")
    print(df[cols].describe().T.round(2).to_string())
    df[cols].describe().T.to_csv(OUT/"descriptive_statistics.csv")

    # Price distribution
    if "price_inr" in df:
        fig,ax=plt.subplots(figsize=(10,5)); x=df["price_inr"].dropna()
        ax.hist(x,bins=35,edgecolor="black"); ax.set(title="Distribution of Price (INR)",xlabel="Price (INR)",ylabel="Product count")
        save(fig,"price_distribution.png")

    # Serving size boxplot and histogram
    if "serving_size_g" in df:
        x=df["serving_size_g"].dropna()
        fig,ax=plt.subplots(figsize=(8,5)); ax.boxplot(x,vert=True); ax.set(title="Serving Size Boxplot",ylabel="Serving size (g)")
        save(fig,"serving_size_boxplot.png")
        fig,ax=plt.subplots(figsize=(9,5)); ax.hist(x,bins=35,edgecolor="black"); ax.set(title="Serving Size Distribution",xlabel="Serving size (g)",ylabel="Product count")
        save(fig,"serving_size_histogram.png")

    # Calories by source
    if {"data_source","energy_kcal"}.issubset(df.columns):
        groups=[g["energy_kcal"].dropna().values for _,g in df.groupby("data_source")]
        labels=[str(k) for k,_ in df.groupby("data_source")]
        fig,ax=plt.subplots(figsize=(9,5)); ax.boxplot(groups,labels=labels); ax.set(title="Calories Distribution by Data Source",xlabel="Data source",ylabel="Calories (kcal)"); ax.tick_params(axis="x",rotation=15)
        save(fig,"calories_by_source.png")

    # Calories vs price
    if {"energy_kcal","price_inr"}.issubset(df.columns):
        p=df[["energy_kcal","price_inr"]].dropna()
        fig,ax=plt.subplots(figsize=(9,5)); ax.scatter(p["energy_kcal"],p["price_inr"],alpha=.45); ax.set(title="Calories vs Price (INR)",xlabel="Calories (kcal)",ylabel="Price (INR)")
        save(fig,"calories_vs_price.png")

    # Separate average plots to avoid comparing different units on one scale
    nutrients=[c for c in ["energy_kcal","fat_100g","sugars_100g","proteins_100g"] if c in df.columns]
    if "data_source" in df.columns:
        means=df.groupby("data_source")[nutrients].mean()
        means.to_csv(OUT/"average_nutrition_by_source.csv")
        for col in nutrients:
            fig,ax=plt.subplots(figsize=(8,5)); means[col].plot(kind="bar",ax=ax); ax.set(title=f"Average {col} by Data Source",xlabel="Data source",ylabel=col); ax.tick_params(axis="x",rotation=15)
            save(fig,f"average_{col}_by_source.png")

    # Correlation heatmap using matplotlib
    corr_cols=[c for c in cols if df[c].notna().sum()>1]
    if len(corr_cols)>=2:
        corr=df[corr_cols].corr()
        fig,ax=plt.subplots(figsize=(11,8)); im=ax.imshow(corr.values,vmin=-1,vmax=1,aspect="auto")
        ax.set_xticks(range(len(corr.columns))); ax.set_xticklabels(corr.columns,rotation=45,ha="right")
        ax.set_yticks(range(len(corr.index))); ax.set_yticklabels(corr.index)
        for i in range(len(corr.index)):
            for j in range(len(corr.columns)): ax.text(j,i,f"{corr.iloc[i,j]:.2f}",ha="center",va="center",fontsize=8)
        fig.colorbar(im,ax=ax,label="Pearson correlation"); ax.set_title("Correlation Heatmap – Final Fused Dataset")
        save(fig,"correlation_heatmap.png")
        corr.to_csv(OUT/"correlation_matrix.csv")

    # Fusion-specific insight: API and original calorie values for matched rows
    if {"energy_kcal","api_calories"}.issubset(df.columns):
        df["api_calories"]=pd.to_numeric(df["api_calories"],errors="coerce")
        both=df[["energy_kcal","api_calories"]].dropna()
        if not both.empty:
            fig,ax=plt.subplots(figsize=(8,5)); ax.scatter(both["energy_kcal"],both["api_calories"],alpha=.6)
            lim=max(float(both.max().max()),1); ax.plot([0,lim],[0,lim],linestyle="--")
            ax.set(title=f"Original vs API Calories (n={len(both)})",xlabel="Original energy_kcal",ylabel="API calories")
            save(fig,"original_vs_api_calories.png")

    # Allergen frequency from declared allergens text (descriptive only)
    if "allergens" in df.columns:
        terms=["milk","peanut","nuts","soy","wheat","gluten","egg","fish","sesame","shellfish"]
        text=df["allergens"].fillna("").astype(str).str.lower()
        counts={t:int(text.str.contains(t,regex=False).sum()) for t in terms}
        counts={k:v for k,v in counts.items() if v>0}
        if counts:
            s=pd.Series(counts).sort_values(ascending=False)
            fig,ax=plt.subplots(figsize=(9,5)); s.plot(kind="bar",ax=ax); ax.set(title="Declared Allergen Term Frequency",xlabel="Allergen term",ylabel="Records containing term"); ax.tick_params(axis="x",rotation=30)
            save(fig,"allergen_term_frequency.png")

    print("EDA complete. Inspect extreme values before deciding whether they are errors or valid products.")

if __name__=="__main__": main()
