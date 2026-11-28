import os
import re
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score, accuracy_score
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.svm import SVC


# ============================================================
# FUSED CSV CONFIGURATION (ALL 5 APIS)
# ============================================================

FUSED_DATASETS = {
    "Alpha Vantage (Stock & Technicals)": {
        "key": "alpha_vantage",
        "path": "csv/fused/fused_alpha_vantage.csv",
        "plots_dir": os.path.join("EDA", "Alpha_Vantage_Results", "plots"),
        "subtitle": "Fused Stock OHLC, Volume, Volatility, Technicals & Market Sentiment"
    },
    "Frankfurter (Global Macro & FX)": {
        "key": "frankfurter",
        "path": "csv/fused/fused_frankfurter.csv",
        "plots_dir": os.path.join("EDA", "Frankfurter", "plots"),
        "subtitle": "Fused Country GDP, Inflation, Unemployment, Growth & Exchange Rates"
    },
    "CoinGecko (Cryptocurrency Market)": {
        "key": "coingecko",
        "path": "csv/fused/fused_coingecko.csv",
        "plots_dir": os.path.join("EDA", "CoinGecko", "plots"),
        "subtitle": "Fused Crypto Prices, Market Cap, Supply, Volume & Live API Metrics"
    },
    "FRED (Federal Reserve Macro)": {
        "key": "fred",
        "path": "csv/fused/fused_fred.csv",
        "plots_dir": os.path.join("EDA", "FRED", "plots"),
        "subtitle": "Fused Historical Dataset vs. Federal Reserve Economic Data"
    },
    "Marketaux (Financial News)": {
        "key": "financial_news",
        "path": "csv/fused/fused_financial_news.csv",
        "plots_dir": None,
        "subtitle": "Fused Partner Headlines, Publishers, Tickers & Live News Coverage"
    }
}

LIGHT_PALETTE = [
    "#3B82F6",  # Sky Blue
    "#10B981",  # Emerald Mint
    "#F59E0B",  # Warm Amber
    "#8B5CF6",  # Soft Violet
    "#EC4899",  # Rose Pink
    "#06B6D4",  # Cyan
    "#6366F1",  # Indigo
    "#14B8A6",  # Teal
    "#F97316",  # Coral Orange
    "#84CC16"   # Lime
]


# ============================================================
# LIGHT THEME STYLING & HELPERS
# ============================================================

def _inject_light_dashboard_css():
    st.markdown(
        """
        <style>
        .fusion-header {
            background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%);
            border: 1px solid #DBEAFE;
            border-radius: 14px;
            padding: 18px 24px;
            margin-bottom: 18px;
        }
        .fusion-header h2 {
            color: #1E293B;
            margin: 0 0 4px 0;
            font-size: 1.55rem;
            font-weight: 700;
        }
        .fusion-header p {
            color: #64748B;
            margin: 0;
            font-size: 0.92rem;
        }
        .kpi-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 16px 20px;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            margin-bottom: 14px;
        }
        .kpi-title {
            color: #64748B;
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 6px;
        }
        .kpi-value {
            color: #0F172A;
            font-size: 1.5rem;
            font-weight: 700;
            line-height: 1.2;
        }
        .kpi-badge {
            display: inline-block;
            margin-top: 6px;
            padding: 2px 8px;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            background-color: #ECFDF5;
            color: #059669;
        }
        .chart-section-title {
            color: #1E293B;
            font-size: 1.12rem;
            font-weight: 700;
            margin: 18px 0 4px 0;
            padding-left: 4px;
        }
        .explanation-box {
            background-color: #F8FAFC;
            border-left: 3px solid #3B82F6;
            padding: 8px 14px;
            margin-bottom: 20px;
            border-radius: 0 8px 8px 0;
            color: #475569;
            font-size: 0.9rem;
            line-height: 1.4;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def _style_light_fig(fig, height=380):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        font=dict(color="#1E293B", family="Inter, sans-serif", size=12),
        height=height,
        margin=dict(l=35, r=25, t=35, b=35),
        legend=dict(
            bgcolor="rgba(255,255,255,0.9)",
            bordercolor="#E2E8F0",
            borderwidth=1,
            font=dict(color="#334155")
        ),
        xaxis=dict(gridcolor="#E2E8F0", zerolinecolor="#CBD5E1"),
        yaxis=dict(gridcolor="#E2E8F0", zerolinecolor="#CBD5E1")
    )
    return fig


def _render_kpi_card(col, title: str, value: str, badge: str = ""):
    badge_html = f'<div class="kpi-badge">{badge}</div>' if badge else ""
    col.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-title">{title}</div>
            <div class="kpi-value">{value}</div>
            {badge_html}
        </div>
        """,
        unsafe_allow_html=True
    )


def _render_graph_explanation(text: str):
    st.markdown(
        f'<div class="explanation-box"><b>What this graph shows:</b> {text}</div>',
        unsafe_allow_html=True
    )


def _render_eda_or_fallback_graph(
    title: str,
    explanation: str,
    plots_dir: str,
    png_filename: str,
    fallback_fig=None,
    height: int = 380
):
    st.markdown(f'<div class="chart-section-title">{title}</div>', unsafe_allow_html=True)
    png_path = os.path.join(plots_dir, png_filename) if plots_dir else None
    if png_path and os.path.exists(png_path):
        st.image(png_path, use_container_width=True)
        _render_graph_explanation(explanation)
    elif fallback_fig is not None:
        st.plotly_chart(_style_light_fig(fallback_fig, height=height), use_container_width=True)
        _render_graph_explanation(explanation)
    else:
        st.info(f"Run the EDA script to generate `{png_filename}`.")
        _render_graph_explanation(explanation)


def _norm_col(col):
    return re.sub(r"\s+", " ", str(col).replace("\ufeff", "").replace("\xa0", " ")).strip()


def _to_numeric_clean(series: pd.Series) -> pd.Series:
    if series is None or series.empty:
        return pd.Series(dtype=float)
    cleaned = (
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("$", "", regex=False)
        .str.replace("€", "", regex=False)
        .str.replace("₹", "", regex=False)
        .str.replace("%", "", regex=False)
        .str.strip()
    )
    cleaned = cleaned.replace({"null": None, "None": None, "nan": None, "NaN": None, "N/A": None, "": None})
    return pd.to_numeric(cleaned, errors="coerce")


def _load_fused_csv(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        return pd.DataFrame()
    try:
        df = pd.read_csv(path, low_memory=False, encoding="utf-8-sig")
        df.columns = [_norm_col(c) for c in df.columns]
        return df
    except Exception:
        return pd.DataFrame()


def _find_col(df: pd.DataFrame, *candidates):
    if df.empty:
        return None
    lookup = {c.lower(): c for c in df.columns}
    for cand in candidates:
        if cand.lower() in lookup:
            return lookup[cand.lower()]
    return None


# ============================================================
# MACHINE LEARNING MODULE FOR ALL 5 APIS (UNCHANGED)
# ============================================================

def _render_ml_analytics_for_api(df: pd.DataFrame, api_name: str):
    st.markdown("---")
    st.markdown(
        f"""
        <div class="fusion-header" style="margin-top: 20px;">
            <h2>Machine Learning Analytics ({api_name})</h2>
            <p>Training all 5 selected models (Regression & Classification) on fused dataset features</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if df.empty or len(df) < 5:
        st.info(f"Not enough records in {api_name} dataset to run ML modeling.")
        return

    numeric_cols = [c for c in df.columns if df[c].dtype in [np.float64, np.int64] or _to_numeric_clean(df[c]).notna().sum() > len(df) * 0.3]
    if len(numeric_cols) < 2:
        st.warning("Insufficient numeric features found for modeling.")
        return

    scaler = StandardScaler()

    if "alpha_vantage" in api_name.lower():
        target_reg = _find_col(df, "Close")
        target_clf = _find_col(df, "Market_Sentiment", "Sentiment")
        feature_candidates = ["Open", "High", "Low", "Volume", "Volatility", "SMA_10", "EMA_10"]
    elif "macro" in api_name.lower() or "fred" in api_name.lower() or "frankfurter" in api_name.lower():
        target_reg = _find_col(df, "GDP (in billion USD)", "GDP")
        target_clf = _find_col(df, "Country")
        feature_candidates = ["Inflation Rate (%)", "Unemployment Rate (%)", "Economic Growth (%)", "Inflation", "Unemployment"]
    elif "coingecko" in api_name.lower():
        target_reg = _find_col(df, "Market Cap (USD)", "Market Cap", "Market_Cap", "Price (USD)", "Price")
        target_clf = _find_col(df, "Name", "Coin", "Symbol")
        feature_candidates = ["Price (USD)", "Price", "24h Volume (USD)", "Volume"]
    else:
        target_reg = None
        target_clf = _find_col(df, "publisher", "source")
        feature_candidates = []

    feature_cols = [c for c in feature_candidates if c in df.columns]
    if not feature_cols:
        feature_cols = [c for c in numeric_cols if c != target_reg][:4]

    if not feature_cols:
        st.warning("Could not automatically map valid features for ML training.")
        return

    model_df = df.dropna(subset=feature_cols).copy()
    X = model_df[feature_cols].apply(_to_numeric_clean).fillna(0)

    # --- TRAIN REGRESSION MODELS (1, 2, 3) ---
    if target_reg and not model_df[target_reg].dropna().empty:
        y_reg = _to_numeric_clean(model_df[target_reg]).fillna(0)
        if len(y_reg.unique()) > 1:
            X_tr, X_te, y_tr, y_te = train_test_split(X, y_reg, test_size=0.2, random_state=42)
            X_tr_sc = scaler.fit_transform(X_tr)
            X_te_sc = scaler.transform(X_te)

            lr = LinearRegression().fit(X_tr_sc, y_tr)
            p_lr = lr.predict(X_te_sc)
            r2_lr, rmse_lr = r2_score(y_te, p_lr), np.sqrt(mean_squared_error(y_te, p_lr))

            dt = DecisionTreeRegressor(random_state=42).fit(X_tr, y_tr)
            p_dt = dt.predict(X_te)
            r2_dt, rmse_dt = r2_score(y_te, p_dt), np.sqrt(mean_squared_error(y_te, p_dt))

            rf = RandomForestRegressor(n_estimators=100, random_state=42).fit(X_tr, y_tr)
            p_rf = rf.predict(X_te)
            r2_rf, rmse_rf = r2_score(y_te, p_rf), np.sqrt(mean_squared_error(y_te, p_rf))

            st.markdown('<div class="chart-section-title">Regression Models (Target Prediction)</div>', unsafe_allow_html=True)
            rc1, rc2, rc3 = st.columns(3)
            _render_kpi_card(rc1, "1. Multiple Linear Reg.", f"R²: {r2_lr:.4f}", f"RMSE: {rmse_lr:.2f}")
            _render_kpi_card(rc2, "2. Decision Tree Reg.", f"R²: {r2_dt:.4f}", f"RMSE: {rmse_dt:.2f}")
            _render_kpi_card(rc3, "3. Random Forest Reg.", f"R²: {r2_rf:.4f}", f"RMSE: {rmse_rf:.2f}")

            st.markdown(f'<div class="chart-section-title">Actual vs Predicted Parity Plot (Random Forest)</div>', unsafe_allow_html=True)
            comp_df = pd.DataFrame({"Actual": y_te, "Predicted": p_rf})
            fig_p = px.scatter(comp_df, x="Actual", y="Predicted", color_discrete_sequence=["#3B82F6"], title=f"Model Fit for {api_name}")
            min_v, max_v = min(y_te.min(), p_rf.min()), max(y_te.max(), p_rf.max())
            fig_p.add_shape(type="line", x0=min_v, y0=min_v, x1=max_v, y1=max_v, line=dict(color="#10B981", dash="dash", width=2))
            st.plotly_chart(_style_light_fig(fig_p), use_container_width=True)
            st.markdown(
                '<div class="explanation-box">'
                '<b>What this shows:</b> Evaluates how closely machine learning predictions match actual target values along the green parity line.'
                '</div>',
                unsafe_allow_html=True
            )

    # --- TRAIN CLASSIFICATION MODELS (4, 5) ---
    if target_clf and not model_df[target_clf].dropna().empty:
        y_clf = model_df[target_clf].astype(str)
        if y_clf.nunique() > 1 and len(y_clf.unique()) <= 20:
            X_trc, X_tec, y_trc, y_tec = train_test_split(X, y_clf, test_size=0.2, random_state=42)
            X_trc_sc = scaler.fit_transform(X_trc)
            X_tec_sc = scaler.transform(X_tec)

            log_c = LogisticRegression(max_iter=1000).fit(X_trc_sc, y_trc)
            acc_log = accuracy_score(y_tec, log_c.predict(X_tec_sc))

            svm_c = SVC().fit(X_trc_sc, y_trc)
            acc_svm = accuracy_score(y_tec, svm_c.predict(X_tec_sc))

            st.markdown('<div class="chart-section-title">Classification Models (Category/Sentiment Prediction)</div>', unsafe_allow_html=True)
            cc1, cc2 = st.columns(2)
            _render_kpi_card(cc1, "4. Logistic Regression", f"Accuracy: {acc_log * 100:.2f}%", "Linear Classifier")
            _render_kpi_card(cc2, "5. Support Vector Machine", f"Accuracy: {acc_svm * 100:.2f}%", "Kernel Classifier")
            st.markdown(
                '<div class="explanation-box">'
                '<b>What this shows:</b> Measures classification accuracy for categorical targets like sentiment or classification tags.'
                '</div>',
                unsafe_allow_html=True
            )


# ============================================================
# UPDATED VISUALIZATION BUILDERS (4 GRAPHS + EXPLANATIONS)
# ============================================================

def _viz_alpha_vantage(df: pd.DataFrame, plots_dir: str):
    cat_col = _find_col(df, "Category", "Sector")
    sent_col = _find_col(df, "Market_Sentiment", "Market Sentiment")
    tag_col = _find_col(df, "News_Tag", "News Tag")
    close_col = _find_col(df, "Close")
    vol_col = _find_col(df, "Volume")
    volat_col = _find_col(df, "Volatility")

    f1, f2, f3 = st.columns([1.3, 1.3, 1])
    if cat_col:
        cats = sorted(df[cat_col].dropna().astype(str).unique().tolist())
        sel_cats = f1.multiselect("Category", cats, default=cats, key="av_cat_filter")
        if sel_cats: df = df[df[cat_col].astype(str).isin(sel_cats)]
    if sent_col:
        sents = sorted(df[sent_col].dropna().astype(str).unique().tolist())
        sel_sents = f2.multiselect("Market Sentiment", sents, default=sents, key="av_sent_filter")
        if sel_sents: df = df[df[sent_col].astype(str).isin(sel_sents)]
    if tag_col:
        tags = sorted(df[tag_col].dropna().astype(str).unique().tolist())
        sel_tags = f3.multiselect("News Tag", tags, default=tags, key="av_tag_filter")
        if sel_tags: df = df[df[tag_col].astype(str).isin(sel_tags)]

    if df.empty:
        st.info("No records match the selected filters.")
        return

    df = df.copy()
    if close_col: df["_close"] = _to_numeric_clean(df[close_col])
    if vol_col: df["_vol"] = _to_numeric_clean(df[vol_col])
    if volat_col: df["_volat"] = _to_numeric_clean(df[volat_col])

    c1, c2, c3, c4 = st.columns(4)
    _render_kpi_card(c1, "Latest Close Price", f"${df['_close'].dropna().iloc[-1]:,.2f}" if close_col and not df["_close"].dropna().empty else "$0.00", "Fused Stock Record")
    _render_kpi_card(c2, "Average Close", f"${df['_close'].mean():,.2f}" if close_col and not df["_close"].dropna().empty else "$0.00", f"{len(df)} Fused Rows")
    _render_kpi_card(c3, "Average Volatility", f"{df['_volat'].mean():,.4f}" if volat_col and not df["_volat"].dropna().empty else "0.0000", "Risk Indicator")
    _render_kpi_card(c4, "Fused Observations", f"{len(df):,}", "Alpha Vantage")

    col_l, col_r = st.columns(2)
    with col_l:
        fb1 = px.histogram(df.dropna(subset=["_close"]), x="_close", nbins=18, color_discrete_sequence=["#3B82F6"], title="1. Distribution of Stock Close Price") if close_col else None
        _render_eda_or_fallback_graph(
            "1. Stock Close Price Histogram",
            "Displays how stock closing prices are distributed across price ranges and where most observations cluster.",
            plots_dir,
            "1_close_histogram.png",
            fb1
        )
    with col_r:
        fb2 = px.box(df.dropna(subset=["_volat"]), y="_volat", color_discrete_sequence=["#10B981"], title="2. Volatility Spread & Outliers") if volat_col else None
        _render_eda_or_fallback_graph(
            "2. Volatility Boxplot",
            "Shows the median, interquartile range, and extreme outlier spikes in stock volatility.",
            plots_dir,
            "2_volatility_boxplot.png",
            fb2
        )

    col_l2, col_r2 = st.columns(2)
    with col_l2:
        fb3 = px.scatter(df.dropna(subset=["_vol", "_close"]), x="_vol", y="_close", color_discrete_sequence=["#8B5CF6"], title="3. Trading Volume vs. Close Price") if close_col and vol_col else None
        _render_eda_or_fallback_graph(
            "3. Volume vs. Close Price Scatter Plot",
            "Compares trading volume against closing price to show whether higher prices coincide with heavier trading activity.",
            plots_dir,
            "3_volume_vs_close.png",
            fb3
        )
    with col_r2:
        fb4 = None
        if sent_col:
            s_grp = df[sent_col].fillna("Unknown").astype(str).value_counts().reset_index()
            s_grp.columns = ["Sentiment", "Count"]
            fb4 = px.bar(s_grp, x="Sentiment", y="Count", color="Sentiment", color_discrete_sequence=LIGHT_PALETTE, title="4. Market Sentiment Breakdown")
        _render_eda_or_fallback_graph(
            "4. Market Sentiment Bar Chart",
            "Counts the number of fused records in each market sentiment category to show bullish, neutral, or bearish balance.",
            plots_dir,
            "4_sentiment_bar.png",
            fb4
        )

    _render_ml_analytics_for_api(df, "Alpha Vantage Stock Dataset")


def _viz_macro_economic(df: pd.DataFrame, api_label: str, key_prefix: str, plots_dir: str):
    country_col = _find_col(df, "Country")
    year_col = _find_col(df, "Year")
    gdp_col = _find_col(df, "GDP (in billion USD)", "GDP")
    inf_col = _find_col(df, "Inflation Rate (%)", "Inflation")
    unemp_col = _find_col(df, "Unemployment Rate (%)", "Unemployment")
    growth_col = _find_col(df, "Economic Growth (%)", "Economic Growth")

    f1, f2 = st.columns([1.6, 1])
    if country_col:
        countries = sorted(df[country_col].dropna().astype(str).unique().tolist())
        sel_countries = f1.multiselect("Country", countries, default=countries, key=f"{key_prefix}_country")
        if sel_countries: df = df[df[country_col].astype(str).isin(sel_countries)]
    if year_col:
        years = sorted(df[year_col].dropna().astype(str).unique().tolist())
        sel_years = f2.multiselect("Year", years, default=years, key=f"{key_prefix}_year")
        if sel_years: df = df[df[year_col].astype(str).isin(sel_years)]

    if df.empty:
        st.info("No fused macroeconomic records match the selected filters.")
        return

    df = df.copy()
    if gdp_col: df["_gdp"] = _to_numeric_clean(df[gdp_col])
    if inf_col: df["_inf"] = _to_numeric_clean(df[inf_col])
    if unemp_col: df["_unemp"] = _to_numeric_clean(df[unemp_col])
    if growth_col: df["_growth"] = _to_numeric_clean(df[growth_col])

    c1, c2, c3, c4 = st.columns(4)
    _render_kpi_card(c1, "Latest Fused GDP", f"${df['_gdp'].dropna().iloc[-1]:,.1f}B" if gdp_col and not df["_gdp"].dropna().empty else "$0B", "Macro GDP")
    _render_kpi_card(c2, "Average Inflation", f"{df['_inf'].mean():,.2f}%" if inf_col and not df["_inf"].dropna().empty else "0.00%", "Macro CPI")
    _render_kpi_card(c3, "Average Unemployment", f"{df['_unemp'].mean():,.2f}%" if unemp_col and not df["_unemp"].dropna().empty else "0.00%", "Labor Market")
    _render_kpi_card(c4, "Fused Observations", f"{len(df):,}", api_label)

    is_fred = api_label.lower() == "fred"
    col_l, col_r = st.columns(2)

    with col_l:
        if is_fred:
            fb1 = px.histogram(df.dropna(subset=["_unemp"]), x="_unemp", nbins=12, color_discrete_sequence=["#818CF8"], title="1. Unemployment Rate (%) Distribution") if unemp_col else None
            _render_eda_or_fallback_graph(
                "1. Unemployment Rate Histogram",
                "Shows how unemployment rates are distributed across observations in the fused FRED dataset.",
                plots_dir,
                "1_unemployment_histogram.png",
                fb1
            )
        else:
            fb1 = px.histogram(df.dropna(subset=["_gdp"]), x="_gdp", nbins=12, color_discrete_sequence=["#60A5FA"], title="1. GDP Distribution (Billion USD)") if gdp_col else None
            _render_eda_or_fallback_graph(
                "1. GDP Histogram",
                "Shows the frequency distribution of Gross Domestic Product (in billion USD) across fused records.",
                plots_dir,
                "1_gdp_histogram.png",
                fb1
            )

    with col_r:
        if is_fred:
            fb2 = px.box(df.dropna(subset=["_growth"]), y="_growth", color_discrete_sequence=["#F59E0B"], title="2. Economic Growth (%) Spread") if growth_col else None
            _render_eda_or_fallback_graph(
                "2. Economic Growth Boxplot",
                "Displays the median, spread, and outliers of economic growth percentages in FRED data.",
                plots_dir,
                "2_growth_boxplot.png",
                fb2
            )
        else:
            fb2 = px.box(df.dropna(subset=["_inf"]), y="_inf", color_discrete_sequence=["#EC4899"], title="2. Inflation Rate (%) Spread") if inf_col else None
            _render_eda_or_fallback_graph(
                "2. Inflation Rate Boxplot",
                "Displays the median, spread, and extreme values of inflation rates in Frankfurter macro data.",
                plots_dir,
                "2_inflation_boxplot.png",
                fb2
            )

    col_l2, col_r2 = st.columns(2)
    with col_l2:
        if is_fred:
            fb3 = px.scatter(df.dropna(subset=["_inf", "_unemp"]), x="_inf", y="_unemp", color_discrete_sequence=["#06B6D4"], title="3. Inflation Rate vs. Unemployment Rate") if inf_col and unemp_col else None
            _render_eda_or_fallback_graph(
                "3. Inflation vs. Unemployment Scatter Plot",
                "Plots inflation against unemployment to highlight macroeconomic trade-offs and clustering.",
                plots_dir,
                "3_inflation_vs_unemployment.png",
                fb3
            )
        else:
            fb3 = px.scatter(df.dropna(subset=["_inf", "_growth"]), x="_inf", y="_growth", color_discrete_sequence=["#10B981"], title="3. Inflation Rate vs. Economic Growth") if inf_col and growth_col else None
            _render_eda_or_fallback_graph(
                "3. Inflation vs. Economic Growth Scatter Plot",
                "Compares inflation rates against economic growth percentages to show how price changes align with output growth.",
                plots_dir,
                "3_inflation_vs_growth.png",
                fb3
            )

    with col_r2:
        if is_fred:
            fb4 = None
            if country_col and growth_col:
                g_grp = df.dropna(subset=["_growth"]).groupby(country_col, as_index=False)["_growth"].mean().sort_values("_growth", ascending=False).head(8)
                fb4 = px.bar(g_grp, x=country_col, y="_growth", color=country_col, color_discrete_sequence=LIGHT_PALETTE, title="4. Average Economic Growth by Country")
            _render_eda_or_fallback_graph(
                "4. Country Growth Bar Chart",
                "Ranks countries by average economic growth percentage so faster-growing economies stand out clearly.",
                plots_dir,
                "4_country_growth_bar.png",
                fb4
            )
        else:
            fb4 = None
            if country_col and gdp_col:
                c_grp = df.dropna(subset=["_gdp"]).groupby(country_col, as_index=False)["_gdp"].mean().sort_values("_gdp", ascending=False).head(8)
                fb4 = px.bar(c_grp, x=country_col, y="_gdp", color=country_col, color_discrete_sequence=LIGHT_PALETTE, title="4. Average GDP by Country")
            _render_eda_or_fallback_graph(
                "4. Country GDP Bar Chart",
                "Compares average GDP (in billion USD) across countries to highlight larger economies.",
                plots_dir,
                "4_country_gdp_bar.png",
                fb4
            )

    _render_ml_analytics_for_api(df, f"{api_label} Macro Dataset")


def _viz_coingecko(df: pd.DataFrame, plots_dir: str):
    name_col = _find_col(df, "Name", "Coin", "Symbol", "Cryptocurrency")
    price_col = _find_col(df, "Price Usd", "Price (USD)", "Price", "Current_Price", "Current Price")
    mcap_col = _find_col(df, "MarketCap", "Market Cap (USD)", "Market Cap", "Market_Cap", "Market Cap(USD)")
    vol_col = _find_col(df, "Volume24h", "24h Volume (USD)", "Volume", "Total_Volume", "24h Volume")
    chg_col = _find_col(df, "YtdPriceChangePercentage", "24h Change (%)", "Price_Change_24h", "24h Change")

    if name_col:
        coins = sorted(df[name_col].dropna().astype(str).unique().tolist())
        sel_coins = st.multiselect("Cryptocurrency", coins, default=coins, key="cg_coin_filter")
        if sel_coins: df = df[df[name_col].astype(str).isin(sel_coins)]

    if df.empty:
        st.info("No cryptocurrency records match the selected filters.")
        return

    df = df.copy()
    if price_col: df["_price"] = _to_numeric_clean(df[price_col])
    if mcap_col: df["_mcap"] = _to_numeric_clean(df[mcap_col])
    if vol_col: df["_vol"] = _to_numeric_clean(df[vol_col])
    if chg_col: df["_chg"] = _to_numeric_clean(df[chg_col])

    c1, c2, c3, c4 = st.columns(4)
    highest_price = f"${df['_price'].max():,.2f}" if price_col and not df["_price"].dropna().empty else "N/A"
    total_mcap = f"${df['_mcap'].sum() / 1e9:,.2f}B" if mcap_col and not df["_mcap"].dropna().empty else "N/A"
    avg_chg = f"{df['_chg'].mean():+.2f}%" if chg_col and not df["_chg"].dropna().empty else "0.00%"

    _render_kpi_card(c1, "Highest Asset Price", highest_price, "CoinGecko Fused")
    _render_kpi_card(c2, "Combined Market Cap", total_mcap, "Total Valuation")
    _render_kpi_card(c3, "Avg Change", avg_chg, "Momentum")
    _render_kpi_card(c4, "Fused Crypto Records", f"{len(df):,}", "CoinGecko")

    col_l, col_r = st.columns(2)
    with col_l:
        fb1 = px.histogram(df.dropna(subset=["_mcap"]), x="_mcap", nbins=15, color_discrete_sequence=["#F59E0B"], title="1. Market Cap Distribution") if mcap_col else None
        _render_eda_or_fallback_graph(
            "1. Market Cap Histogram",
            "Shows how cryptocurrency market capitalizations are distributed and how many assets sit in lower vs. higher valuation tiers.",
            plots_dir,
            "1_marketcap_histogram.png",
            fb1
        )
    with col_r:
        fb2 = px.box(df.dropna(subset=["_price"]), y="_price", color_discrete_sequence=["#3B82F6"], title="2. Crypto Price (USD) Spread") if price_col else None
        _render_eda_or_fallback_graph(
            "2. Crypto Price Boxplot",
            "Displays the median, range, and high-price outliers across cryptocurrency records in USD.",
            plots_dir,
            "2_price_boxplot.png",
            fb2
        )

    col_l2, col_r2 = st.columns(2)
    with col_l2:
        fb3 = px.scatter(df.dropna(subset=["_mcap", "_vol"]), x="_mcap", y="_vol", color_discrete_sequence=["#14B8A6"], title="3. Market Cap vs. 24h Trading Volume") if mcap_col and vol_col else None
        _render_eda_or_fallback_graph(
            "3. Market Cap vs. Volume Scatter Plot",
            "Plots market capitalization against trading volume to show how asset size relates to market liquidity.",
            plots_dir,
            "3_mcap_vs_volume.png",
            fb3
        )
    with col_r2:
        fb4 = None
        if name_col and mcap_col:
            top_c = df.dropna(subset=["_mcap"]).groupby(name_col, as_index=False)["_mcap"].mean().sort_values("_mcap", ascending=False).head(8)
            fb4 = px.bar(top_c, x=name_col, y="_mcap", color=name_col, color_discrete_sequence=LIGHT_PALETTE, title="4. Top Cryptocurrencies by Market Cap")
        _render_eda_or_fallback_graph(
            "4. Top Cryptocurrencies Bar Chart",
            "Ranks the leading cryptocurrencies by average market capitalization.",
            plots_dir,
            "4_top_coins_bar.png",
            fb4
        )

    _render_ml_analytics_for_api(df, "CoinGecko Crypto Dataset")


def _viz_financial_news(df: pd.DataFrame):
    stock_col = _find_col(df, "stock", "symbol", "ticker")
    pub_col = _find_col(df, "publisher", "source")
    date_col = _find_col(df, "date", "published_at")

    f1, f2 = st.columns(2)
    if stock_col:
        stocks = sorted(df[stock_col].dropna().astype(str).unique().tolist())
        sel_stocks = f1.multiselect("Stock Ticker", stocks, default=stocks, key="news_stock_filter")
        if sel_stocks: df = df[df[stock_col].astype(str).isin(sel_stocks)]
    if pub_col:
        pubs = sorted(df[pub_col].dropna().astype(str).unique().tolist())
        sel_pubs = f2.multiselect("Publisher", pubs, default=pubs, key="news_pub_filter")
        if sel_pubs: df = df[df[pub_col].astype(str).isin(sel_pubs)]

    if df.empty:
        st.info("No news records match the selected filters.")
        return

    df = df.copy()
    c1, c2, c3, c4 = st.columns(4)
    _render_kpi_card(c1, "Fused Articles", f"{len(df):,}", "Partner Headlines")
    _render_kpi_card(c2, "Distinct Publishers", f"{df[pub_col].nunique() if pub_col else 0}", "News Sources")
    _render_kpi_card(c3, "Tracked Tickers", f"{df[stock_col].nunique() if stock_col else 0}", "Equities")
    _render_kpi_card(c4, "Top Publisher", str(df[pub_col].value_counts().index[0])[:18] if pub_col and not df[pub_col].dropna().empty else "N/A", "Most Active")

    col_l, col_r = st.columns(2)
    with col_l:
        fb1 = None
        if pub_col:
            pub_counts = df[pub_col].astype(str).value_counts().reset_index()
            pub_counts.columns = ["Publisher", "Articles"]
            fb1 = px.bar(pub_counts.head(8), x="Publisher", y="Articles", color="Publisher", color_discrete_sequence=LIGHT_PALETTE, title="1. Top Publishers by Article Count")
        _render_eda_or_fallback_graph(
            "1. Top Publishers Bar Chart",
            "Ranks financial news publishers by article count to show which sources provide the most coverage.",
            None,
            "1_publishers_bar.png",
            fb1
        )
    with col_r:
        fb2 = None
        if stock_col:
            stk_counts = df[stock_col].astype(str).value_counts().reset_index()
            stk_counts.columns = ["Ticker", "Articles"]
            fb2 = px.bar(stk_counts.head(8), x="Ticker", y="Articles", color="Ticker", color_discrete_sequence=LIGHT_PALETTE, title="2. Most Covered Stock Tickers")
        _render_eda_or_fallback_graph(
            "2. Covered Tickers Bar Chart",
            "Shows which stock tickers receive the highest number of fused news mentions.",
            None,
            "2_tickers_bar.png",
            fb2
        )

    col_l2, col_r2 = st.columns(2)
    with col_l2:
        fb3 = None
        if date_col:
            df["_date_only"] = df[date_col].astype(str).str.slice(0, 10)
            t_grp = df.groupby("_date_only", as_index=False).size().rename(columns={"size": "Articles"})
            fb3 = px.histogram(t_grp, x="_date_only", y="Articles", color_discrete_sequence=["#8B5CF6"], title="3. Headline Volume Distribution by Date")
        _render_eda_or_fallback_graph(
            "3. Headline Date Distribution",
            "Illustrates how news headline volume is spread across recorded dates.",
            None,
            "3_headlines_date_hist.png",
            fb3
        )
    with col_r2:
        fb4 = None
        if date_col and pub_col:
            df["_date_only"] = df[date_col].astype(str).str.slice(0, 10)
            p_grp = df.groupby(["_date_only", pub_col], as_index=False).size().rename(columns={"size": "Articles"})
            fb4 = px.scatter(p_grp, x="_date_only", y="Articles", color=pub_col, color_discrete_sequence=LIGHT_PALETTE, title="4. Daily Articles by Publisher")
        _render_eda_or_fallback_graph(
            "4. Daily Articles vs. Publisher Scatter",
            "Compares daily article counts across publishers to spot active reporting days.",
            None,
            "4_daily_publisher_scatter.png",
            fb4
        )

    _render_ml_analytics_for_api(df, "Marketaux Financial News Dataset")


# ============================================================
# MAIN ENTRY POINT CALLED BY app.py
# ============================================================

def render_data_fusion():
    """Renders the clean light-themed visualization diagrams + ML analytics for all 5 fused APIs."""
    _inject_light_dashboard_css()

    st.markdown(
        """
        <div class="fusion-header">
            <h2>API Data Fusion Visualizations</h2>
            <p>Interactive light-theme visual analytics across all 5 fused API datasets</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    selected_label = st.selectbox(
        "Select Fused API Dataset",
        options=list(FUSED_DATASETS.keys()),
        index=0,
        key="fusion_api_selector"
    )

    meta = FUSED_DATASETS[selected_label]
    csv_path = meta["path"]
    api_key = meta["key"]
    plots_dir = meta.get("plots_dir")

    st.caption(f"Source: `{csv_path}` — {meta['subtitle']}")

    df = _load_fused_csv(csv_path)
    if df.empty:
        st.info(
            f"No fused records found yet in `{csv_path}`. "
            f"Ask a question in the Chat tab to fuse data for **{selected_label}**, then view the charts here."
        )
        return

    if api_key == "alpha_vantage":
        _viz_alpha_vantage(df, plots_dir)
    elif api_key == "frankfurter":
        _viz_macro_economic(df, api_label="Frankfurter", key_prefix="ff", plots_dir=plots_dir)
    elif api_key == "fred":
        _viz_macro_economic(df, api_label="FRED", key_prefix="fred", plots_dir=plots_dir)
    elif api_key == "coingecko":
        _viz_coingecko(df, plots_dir)
    elif api_key == "financial_news":
        _viz_financial_news(df)