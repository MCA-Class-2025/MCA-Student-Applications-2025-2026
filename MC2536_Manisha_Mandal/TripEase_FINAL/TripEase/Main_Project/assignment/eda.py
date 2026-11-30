from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from assignment.common import (
    DATA, FINAL_FILE, GEO_FUSED_FILE, ORIGINAL_FILE, REPORTS, VISUALIZATIONS,
    WEATHER_FUSED_FILE, ensure_dirs, read_csv_safely,
)


def numeric(df: pd.DataFrame, column: str) -> pd.Series:
    return pd.to_numeric(df[column], errors="coerce")


def save_plot(name: str) -> None:
    plt.tight_layout()
    plt.savefig(VISUALIZATIONS / name, dpi=170, bbox_inches="tight")
    plt.close()


def main() -> int:
    ensure_dirs()
    original = read_csv_safely(ORIGINAL_FILE)
    original = original.loc[:, ~original.columns.astype(str).str.match(r"^Unnamed:")].copy()
    fused_path = WEATHER_FUSED_FILE if WEATHER_FUSED_FILE.exists() else (GEO_FUSED_FILE if GEO_FUSED_FILE.exists() else FINAL_FILE)
    fused = read_csv_safely(fused_path)

    numeric_candidates = [c for c in ["Establishment Year", "time needed to visit in hrs", "Google review rating", "Entrance Fee in INR", "Number of google review in lakhs"] if c in original.columns]
    numeric_df = original[numeric_candidates].apply(pd.to_numeric, errors="coerce")
    numeric_df.describe().T.to_csv(REPORTS / "original_numeric_descriptive_stats.csv", encoding="utf-8-sig")
    if "Type" in original.columns:
        original["Type"].value_counts(dropna=False).rename_axis("Type").reset_index(name="count").to_csv(REPORTS / "attraction_type_counts.csv", index=False, encoding="utf-8-sig")
    if "Best Time to visit" in original.columns:
        original["Best Time to visit"].value_counts(dropna=False).rename_axis("Best Time to visit").reset_index(name="count").to_csv(REPORTS / "best_time_counts.csv", index=False, encoding="utf-8-sig")

    if "Google review rating" in original.columns:
        rating_values = numeric(original, "Google review rating").dropna()
        plt.figure(figsize=(8, 5))
        plt.hist(rating_values, bins=15, edgecolor="black", alpha=0.8)
        plt.title("Distribution of Google Review Ratings")
        plt.xlabel("Google review rating (out of 5)")
        plt.ylabel("Number of attractions")
        save_plot("01b_google_rating_distribution.png")

    if "Entrance Fee in INR" in original.columns:
        fee_values = numeric(original, "Entrance Fee in INR").dropna()
        plt.figure(figsize=(8, 5))
        plt.hist(fee_values, bins=30, edgecolor="black", alpha=0.8)
        plt.title("Distribution of Attraction Entrance Fees")
        plt.xlabel("Entrance fee (INR)")
        plt.ylabel("Number of attractions")
        save_plot("01_entrance_fee_distribution.png")

        plt.figure(figsize=(8, 4.5))
        plt.boxplot(fee_values, vert=False)
        plt.title("Entrance Fee Outlier Review (IQR Context)")
        plt.xlabel("Entrance fee (INR)")
        save_plot("02_entrance_fee_boxplot.png")

    if {"Entrance Fee in INR", "Google review rating"}.issubset(original.columns):
        pair = original[["Entrance Fee in INR", "Google review rating"]].apply(pd.to_numeric, errors="coerce").dropna()
        plt.figure(figsize=(7, 5))
        plt.scatter(pair["Entrance Fee in INR"], pair["Google review rating"], alpha=0.7)
        plt.title("Entrance Fee vs Google Review Rating")
        save_plot("03_relationship_fee_vs_rating.png")

    if {"time needed to visit in hrs", "Google review rating"}.issubset(original.columns):
        pair = original[["time needed to visit in hrs", "Google review rating"]].apply(pd.to_numeric, errors="coerce").dropna()
        plt.figure(figsize=(7, 5))
        plt.scatter(pair["time needed to visit in hrs"], pair["Google review rating"], alpha=0.6)
        if len(pair) > 1 and pair["time needed to visit in hrs"].nunique() > 1:
            coeff = np.polyfit(pair["time needed to visit in hrs"], pair["Google review rating"], 1)
            xline = np.linspace(pair["time needed to visit in hrs"].min(), pair["time needed to visit in hrs"].max(), 100)
            plt.plot(xline, coeff[0] * xline + coeff[1])
        plt.title("Visit Duration vs Google Review Rating")
        save_plot("04_relationship_duration_vs_rating.png")

    if len(numeric_df.columns) >= 2:
        corr = numeric_df.corr(numeric_only=True)
        plt.figure(figsize=(9, 7))
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="vlag", center=0, square=False)
        plt.title("Correlation Heatmap – Original Attraction Dataset")
        save_plot("05_original_correlation_heatmap.png")
        corr.to_csv(REPORTS / "original_numeric_correlations.csv", encoding="utf-8-sig")

    # Visualise what the existing Geoapify fusion added, or weather match coverage once collected.
    if WEATHER_FUSED_FILE.exists() and "weather_api_matched" in fused.columns:
        matched = int(fused["weather_api_matched"].fillna(False).astype(bool).sum())
        total = len(fused)
        labels, values = ["Weather matched", "No weather match"], [matched, total - matched]
        title = "Weather API Match Coverage After City-Level Fusion"
        fname = "06_fusion_weather_coverage.png"
    else:
        if "lat" in fused.columns and "lon" in fused.columns:
            coverage = fused[["lat", "lon"]].notna().all(axis=1)
            matched, total = int(coverage.sum()), int(len(fused))
            labels, values = ["Coordinates available", "Coordinates missing"], [matched, total - matched]
            title = "Geoapify Coordinate Coverage in the Existing Fused Dataset"
            fname = "06_fusion_geoapify_coverage.png"
        else:
            labels, values, title, fname = ["Original records"], [len(original)], "Dataset Record Count", "06_fusion_record_count.png"
    plt.figure(figsize=(7, 4.5))
    plt.bar(labels, values)
    plt.title(title)
    plt.ylabel("Attraction records")
    save_plot(fname)

    # Weather-focused analysis appears only after a real OpenWeatherMap file exists.
    if WEATHER_FUSED_FILE.exists():
        weather_cols = [c for c in ["temperature_c", "feels_like_c", "humidity_pct", "pressure_hpa", "wind_speed_mps", "cloudiness_pct", "rain_1h_mm", "Google review rating", "Entrance Fee in INR"] if c in fused.columns]
        if weather_cols:
            fused[weather_cols].apply(pd.to_numeric, errors="coerce").describe().T.to_csv(REPORTS / "weather_fused_numeric_stats.csv", encoding="utf-8-sig")
        if {"temperature_c", "Google review rating"}.issubset(fused.columns):
            pair = fused[["temperature_c", "Google review rating"]].apply(pd.to_numeric, errors="coerce").dropna()
            plt.figure(figsize=(7, 5))
            plt.scatter(pair["temperature_c"], pair["Google review rating"], alpha=0.6)
            plt.title("City Temperature vs Attraction Review Rating")
            save_plot("07_weather_temperature_vs_rating.png")
        weather_numeric = fused[weather_cols].apply(pd.to_numeric, errors="coerce") if weather_cols else pd.DataFrame()
        if weather_numeric.shape[1] >= 2:
            plt.figure(figsize=(9, 7))
            sns.heatmap(weather_numeric.corr(), annot=True, fmt=".2f", cmap="vlag", center=0)
            plt.title("Correlation Heatmap – Weather and Attraction Variables")
            save_plot("08_weather_attraction_correlation.png")

    print(f"EDA complete. Charts: {VISUALIZATIONS}")
    print(f"Selected fused source: {fused_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
