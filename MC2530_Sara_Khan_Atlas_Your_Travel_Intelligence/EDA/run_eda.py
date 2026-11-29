from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REPORTS = ROOT / "reports"
REPORTS.mkdir(exist_ok=True)

def load_data():
    for p in [DATA/"travel_attractions_enriched.csv", DATA/"travel_attractions_1500.csv"]:
        if p.exists():
            return pd.read_csv(p, low_memory=False)
    x = DATA/"travel_attractions_master.xlsx"
    if x.exists():
        try: return pd.read_excel(x, sheet_name="Attractions")
        except Exception: return pd.read_excel(x)
    raise FileNotFoundError("No dataset found in data/.")

def main():
    df = load_data()
    lines = [
        "ATLAS — EXPLORATORY DATA ANALYSIS",
        "=" * 42,
        f"Rows: {len(df):,}",
        f"Columns: {len(df.columns)}",
        f"Countries: {df['country_en'].nunique() if 'country_en' in df else 'N/A'}",
        f"Country-city pairs: {df[['country_en','city_en']].dropna().drop_duplicates().shape[0] if {'country_en','city_en'}.issubset(df.columns) else 'N/A'}",
        f"Categories: {df['category'].nunique() if 'category' in df else 'N/A'}",
        "",
        "MISSING VALUES",
        df.isna().sum().sort_values(ascending=False).to_string(),
        "",
    ]
    if "country_en" in df:
        df.country_en.value_counts().rename_axis("country").reset_index(name="records").to_csv(REPORTS/"country_distribution.csv",index=False)
        lines += ["TOP COUNTRIES", df.country_en.value_counts().head(20).to_string(), ""]
    if "category" in df:
        df.category.value_counts().rename_axis("category").reset_index(name="records").to_csv(REPORTS/"category_distribution.csv",index=False)
        lines += ["TOP CATEGORIES", df.category.value_counts().head(20).to_string(), ""]
    if {"country_en","city_en"}.issubset(df.columns):
        city = df.groupby(["country_en","city_en"]).size().sort_values(ascending=False).head(50)
        city.rename("records").reset_index().to_csv(REPORTS/"city_distribution.csv",index=False)
        lines += ["TOP COUNTRY-CITY PAIRS", city.to_string(), ""]
    (REPORTS/"eda_summary.txt").write_text("\n".join(lines),encoding="utf-8")
    print("\n".join(lines[:10]))
    print(f"\nEDA outputs saved to {REPORTS}")

if __name__ == "__main__":
    main()
