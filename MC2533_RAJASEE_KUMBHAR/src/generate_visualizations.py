"""Build reproducible notice-level and unique campus-date EDA for Parts A and D–G."""
from pathlib import Path
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


CHARTS = {
    "original": "06_eda_original_dataset.png",
    "distribution": "07_eda_univariate_distribution.png",
    "boxplot": "08_eda_univariate_boxplot.png",
    "weather": "09_eda_bivariate_rainfall_temperature.png",
    "category": "10_eda_bivariate_rainfall_by_category.png",
    "correlation": "11_eda_multivariate_correlation_heatmap.png",
    "fusion": "12_eda_fusion_aqi_by_category.png",
    "missing": "13_data_quality_missingness.png",
}
API_METRICS = {
    "Temperature_Max_C": "Max temp (°C)", "Temperature_Min_C": "Min temp (°C)",
    "Precipitation_mm": "Rain (mm)", "Wind_Speed_Max_kmh": "Wind (km/h)",
    "PM2_5_ug_m3": "PM2.5 (µg/m³)", "PM10_ug_m3": "PM10 (µg/m³)",
    "Air_Quality_Index_US_AQI": "US AQI",
}
NOTICE_METRICS = {"Page_Count": "PDF pages", "Word_Count": "Extracted words"}


def load_data():
    data = Path("data")
    return tuple(pd.read_csv(data / f"{kind}_dataset.csv") for kind in ("original", "api", "fused"))


def unique_environment(fused):
    return fused.dropna(subset=["API_Record_ID"]).drop_duplicates("API_Record_ID")


def descriptive_statistics(fused):
    samples = (
        fused[list(NOTICE_METRICS)].describe().T.assign(Unit_of_analysis="notice"),
        unique_environment(fused)[list(API_METRICS)].describe().T.assign(Unit_of_analysis="unique campus-date"),
    )
    return pd.concat(samples).rename(columns={"50%": "median"}).round(2)


def category_aqi(fused):
    values = fused.dropna(subset=["Air_Quality_Index_US_AQI"]).assign(
        above_100=lambda d: d["Air_Quality_Index_US_AQI"].gt(100)
    )
    return values.groupby("Category").agg(Matched=("Notice_ID", "size"), Above_100=("above_100", "sum")).assign(
        Percent=lambda d: (100 * d["Above_100"] / d["Matched"]).round(1)
    )


def correlation_tables(fused):
    columns = list(NOTICE_METRICS | API_METRICS)
    corr = pd.DataFrame(np.nan, index=columns, columns=columns)
    count = pd.DataFrame(0, index=columns, columns=columns)
    environment = unique_environment(fused)
    for a in columns:
        for b in columns:
            source = environment if a in API_METRICS and b in API_METRICS else fused
            pair = source[[a, b]].dropna()
            count.loc[a, b] = len(pair)
            if len(pair) >= 3:
                corr.loc[a, b] = pair.iloc[:, 0].corr(pair.iloc[:, 1])
    return corr, count


def make_chart(name, original, fused):
    sns.set_theme(style="whitegrid", palette="colorblind")
    env = unique_environment(fused)
    power = "Air_Quality_Index_US_AQI"
    if name == "original":
        fig, axes = plt.subplots(1, 2, figsize=(11, 4))
        for field, ax in zip(("Category", "Institution_Name"), axes):
            counts = original[field].value_counts().sort_values()
            counts.plot.barh(ax=ax, color="#197278")
            ax.bar_label(ax.containers[0], padding=2)
            ax.set(xlabel="Notices", title=f"Notices by {'institution' if field == 'Institution_Name' else 'category'}")
            ax.margins(x=.15)
    elif name == "distribution":
        fig, axes = plt.subplots(1, 2, figsize=(10, 4))
        for values, ax, x, unit in (
            (env["Temperature_Max_C"], axes[0], "Maximum temperature (°C)", "Campus-dates"),
            (fused["Word_Count"], axes[1], "Extracted words (up to 10 pages)", "Notices"),
        ):
            values = values.dropna()
            sns.histplot(values, bins=8, ax=ax, color="#197278")
            ax.set(xlabel=x, ylabel=unit, title=f"{x} · n={len(values)}")
    elif name == "boxplot":
        df = env.dropna(subset=[power]).copy()
        labels = df.groupby("Campus").size().to_dict()
        df["Campus sample"] = df["Campus"].map(lambda c: f"{c}\n(n={labels[c]})")
        fig, ax = plt.subplots(figsize=(10, 4))
        sns.boxplot(data=df, x="Campus sample", y=power, color="#84b9b5", ax=ax)
        sns.stripplot(data=df, x="Campus sample", y=power, color="#23404a", ax=ax, jitter=False)
        ax.set(xlabel="", ylabel="Daily modeled US AQI", title="Air quality by campus · unique campus-dates")
    elif name == "weather":
        df = env.dropna(subset=["Precipitation_mm", "Temperature_Max_C"])
        fig, ax = plt.subplots(figsize=(8, 4.8))
        sns.scatterplot(data=df, x="Precipitation_mm", y="Temperature_Max_C", hue="Campus", ax=ax)
        r = df["Precipitation_mm"].corr(df["Temperature_Max_C"])
        ax.set(xlabel="Precipitation (mm)", ylabel="Maximum temperature (°C)",
               title=f"Rainfall and maximum temperature · n={len(df)}, Pearson r={r:.2f}")
    elif name == "category":
        df = fused.dropna(subset=["Precipitation_mm"]).copy()
        counts = df["Category"].value_counts()
        df["Category sample"] = df["Category"].map(lambda c: f"{c} (n={counts[c]})")
        fig, ax = plt.subplots(figsize=(8, 4.8))
        sns.stripplot(data=df, x="Precipitation_mm", y="Category sample", jitter=False, ax=ax, color="#197278")
        ax.set(xlabel="Precipitation (mm)", ylabel="", title="Rainfall across original notice categories")
    elif name == "correlation":
        corr, n = correlation_tables(fused)
        names = NOTICE_METRICS | API_METRICS
        labels = corr.map(lambda v: f"{v:.2f}" if pd.notna(v) else "")
        for row in corr.index:
            for col in corr.columns:
                if labels.loc[row, col]:
                    labels.loc[row, col] += f"\n({n.loc[row, col]})"
        fig, ax = plt.subplots(figsize=(10, 7.2))
        sns.heatmap(corr.rename(index=names, columns=names), annot=labels, fmt="", cmap="vlag", center=0,
                    vmin=-1, vmax=1, ax=ax, annot_kws={"size": 8}, cbar_kws={"shrink": .72})
        ax.set_title("Pearson correlation · pairwise n in parentheses")
        ax.tick_params(axis="x", labelrotation=30)
        plt.setp(ax.get_xticklabels(), ha="right")
    elif name == "fusion":
        view = category_aqi(fused).sort_values(["Percent", "Matched"])
        fig, ax = plt.subplots(figsize=(8, 4.8))
        ax.barh(view.index, view["Percent"], color="#197278")
        ax.bar_label(ax.containers[0], [f"{r.Above_100}/{r.Matched}" for r in view.itertuples()], padding=5)
        ax.set(xlim=(0, 115), xlabel="Share of matched notices with modeled US AQI > 100 (%)",
               title="API-derived air quality linked to original notice category")
    elif name == "missing":
        missing = (fused.isna().mean() * 100).sort_values().tail(16)
        fig, ax = plt.subplots(figsize=(9, 5.5))
        missing.plot.barh(ax=ax, color="#ba6d28")
        ax.set(xlim=(0, 105), xlabel="Missing cells in attribute (%)", title="Fused dataset · 16 highest missing percentages")
    else:
        raise ValueError(f"Unknown chart: {name}")
    fig.tight_layout()
    return fig


def build_analysis(original, api, fused):
    env = unique_environment(fused)
    weather = env.dropna(subset=["Temperature_Max_C", "Precipitation_mm"])
    aq = env.dropna(subset=["Air_Quality_Index_US_AQI", "PM2_5_ug_m3"])
    comp = category_aqi(fused)
    coverage = fused["Weather_API_Status"].eq("ok").groupby(fused["Institution_Name"]).agg(["sum", "size"])
    best = comp.sort_values(["Percent", "Matched"], ascending=False).iloc[0]
    api_fields = [c for c in api.columns if c not in {"Campus", "Institution_Name", "Date", "API_Record_ID"}
                  and not c.endswith(("_Status", "_Source"))]
    usable = {field: int(api[field].notna().sum()) for field in api_fields}
    date_types = fused.loc[fused["Temperature_Max_C"].notna(), "Analysis_Date_Kind"].value_counts()
    rain_r = weather["Temperature_Max_C"].corr(weather["Precipitation_mm"])
    aq_r = aq["Air_Quality_Index_US_AQI"].corr(aq["PM2_5_ug_m3"])
    findings = [
        ("The join provides environmental coverage for a subset of source notices.",
         f"{len(weather)}/{len(original)} notices have both weather measures. By institution: " +
         ", ".join(f"{i}: {int(row['sum'])}/{int(row['size'])}" for i, row in coverage.iterrows()) + ".",
         "Compare the matched subset with the source corpus before making broad claims about all circulars."),
        ("Wetter campus-dates tended to have lower daily maximum temperatures in this sample.",
         f"Across {len(weather)} unique campus-dates, rainfall and maximum temperature have Pearson r={rain_r:.2f}.",
         "These are archived environmental conditions on selected dates; the association does not establish a causal or seasonal mechanism."),
        ("Higher modeled PM2.5 accompanies higher modeled air-quality index values in this sample.",
         f"Across {len(aq)} unique campus-dates, daily mean PM2.5 and US AQI have Pearson r={aq_r:.2f}.",
         "The two API metrics provide related environmental context. AQI itself incorporates pollutant-based indices."),
        ("Linking notice categories to AQI reveals uneven counts of higher-AQI days.",
         f"{best.name} has {int(best.Above_100)}/{int(best.Matched)} matched notices above US AQI 100. "
         + "Matched counts by category: " + ", ".join(f"{c} {int(r.Above_100)}/{int(r.Matched)}" for c, r in comp.iterrows()) + ".",
         "The figure identifies which notice groups coincide with elevated model values. Small and selected samples do not establish an institutional ranking."),
        ("The enrichment can describe a verified event day as well as source issue dates.",
         f"Weather-linked date types: {', '.join(f'{k} {v}' for k, v in date_types.items())}. "
         f"The Pune test on 2025-07-21 links to {fused.set_index('Notice_ID').at['NOT_SNDT_003', 'Temperature_Max_C']:.1f} °C maximum temperature.",
         "The original event venue and day make the model output interpretable. Issuing-office dates describe a different kind of context."),
    ]
    before_after = [
        ("New attributes", f"{len(fused.columns)-len(original.columns)} additional fields including provider values, status and evidence fields, and derived notice duration."),
        ("New usable information", ", ".join(f"{key} ({count}/{len(api)})" for key, count in usable.items() if count)),
        ("New analysis", f"Compare source category to AQI and examine environmental context across {len(weather)} verified campus-dates."),
        ("New quality problems", f"{int(api['Hipo_API_Status'].ne('ok').sum())} API rows lack a Hipo entry and {int(api['Nominatim_API_Status'].ne('ok').sum())} lack a verified geocode. "
         "REST Countries returned no usable values in the earlier experiment."),
        ("New relationships", f"Rain vs temperature r={rain_r:.2f}, PM2.5 vs AQI r={aq_r:.2f}. Chart 12 supports a notice-category comparison."),
        ("More useful original variables", "Campus selects the provider location. The date role tells readers whether the environment refers to issue or event time. Category makes coverage comparable by notice type."),
    ]
    return {"findings": [{"Finding": a, "Evidence": b, "Interpretation": c} for a, b, c in findings],
            "before_after": [{"Question": a, "Result": b} for a, b in before_after],
            "usable_api_fields": usable}


def generate_all_eda_charts():
    original, api, fused = load_data()
    for name, filename in CHARTS.items():
        fig = make_chart(name, original, fused)
        for folder in (Path("SCREENSHOTS"), Path("assets/screenshots")):
            folder.mkdir(parents=True, exist_ok=True)
            fig.savefig(folder / filename, dpi=180, bbox_inches="tight", facecolor="white")
        plt.close(fig)
    descriptive_statistics(fused).to_csv("report/data_quality/eda_statistics.csv", index_label="Attribute")
    category_aqi(fused).to_csv("report/data_quality/aqi_by_category.csv")
    analysis = build_analysis(original, api, fused)
    Path("report/data_quality/analysis_summary.json").write_text(json.dumps(analysis, indent=2, ensure_ascii=False) + "\n",
                                                               encoding="utf-8")
    evaluation = Path("report/llm_evaluation_results.csv")
    if evaluation.is_file():
        results = pd.read_csv(evaluation)
        if "Correctness" in results and len(results) == 20:
            outcomes = ["Correct", "Partial", "Incorrect", "Appropriate abstention"]
            counts = pd.crosstab(results["System"], results["Correctness"]).reindex(
                index=["Original-only", "Fused"], columns=outcomes, fill_value=0
            )
            ax = counts.plot.barh(stacked=True, figsize=(8, 3), color=["#197278", "#d39e2f", "#ae4445", "#627b94"])
            for container in ax.containers:
                labels = [str(int(bar.get_width())) if bar.get_width() else "" for bar in container]
                ax.bar_label(container, labels=labels, label_type="center", color="white")
            ax.set(xlim=(0, 10), xlabel="Questions reviewed (n=10 per system)", ylabel="", title="Paired LLM evaluation")
            ax.legend(loc="lower center", bbox_to_anchor=(.5, -0.48), ncol=4, frameon=False)
            ax.figure.savefig("SCREENSHOTS/18_llm_evaluation_outcomes.png", dpi=180, bbox_inches="tight", facecolor="white")
            plt.close(ax.figure)


if __name__ == "__main__":
    generate_all_eda_charts()
