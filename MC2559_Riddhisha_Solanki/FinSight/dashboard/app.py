import numpy as np
import joblib
import os
import html
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="FinSight | Market Intelligence",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# PREMIUM FINTECH THEME
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #080e1b;
    --panel: #101b2e;
    --panel2: #14223a;
    --border: #23334d;
    --blue: #4da3ff;
    --cyan: #35d6ed;
    --green: #20d69b;
    --red: #ff647c;
    --muted: #8ea1bb;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: var(--bg);
    color: #f1f5fb;
}

header[data-testid="stHeader"] {
    display: none !important;
}

[data-testid="stSidebar"] {
    background: #0c1526;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] > div {
    padding-top: 25px;
}

[data-testid="stSidebar"] * {
    color: #dce6f5;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 7px 5px;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1600px;
}

.brand {
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -1px;
    color: white;
}

.brand span {
    color: var(--blue);
}

.brand-sub {
    color: var(--muted);
    font-size: 11px;
    letter-spacing: 1.5px;
    margin-top: 5px;
}

.top-label {
    color: var(--muted);
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.7px;
    text-transform: uppercase;
}

.page-title {
    color: #f8fbff;
    font-size: 29px;
    font-weight: 800;
    letter-spacing: -1px;
    margin-bottom: 3px;
}

.page-subtitle {
    color: var(--muted);
    font-size: 13px;
    margin-bottom: 22px;
}

.section-heading {
    color: #eaf2ff;
    font-size: 17px;
    font-weight: 700;
    margin-top: 22px;
    margin-bottom: 12px;
}

.metric-card {
    background: linear-gradient(145deg, #14243d, #101a2c);
    border: 1px solid #263954;
    border-radius: 15px;
    padding: 19px 20px;
    min-height: 115px;
}

.metric-label {
    color: #91a4bd;
    font-size: 12px;
    font-weight: 600;
}

.metric-value {
    color: #f5f8ff;
    font-size: 26px;
    font-weight: 800;
    margin-top: 10px;
    letter-spacing: -0.8px;
}

.metric-note {
    color: #8ea1bb;
    font-size: 11px;
    margin-top: 5px;
}

.positive {
    color: var(--green);
    font-weight: 700;
}

.negative {
    color: var(--red);
    font-weight: 700;
}

.panel {
    background: #101b2e;
    border: 1px solid #253650;
    border-radius: 15px;
    padding: 18px;
}

.stock-pill {
    display: inline-block;
    background: #142a48;
    color: #7dbbff;
    border: 1px solid #24466f;
    border-radius: 7px;
    padding: 5px 9px;
    font-size: 11px;
    font-weight: 700;
}

div[data-testid="stMetric"] {
    background: #101d32;
    border: 1px solid #273a55;
    border-radius: 13px;
    padding: 15px;
}

div[data-testid="stMetricLabel"] {
    color: #92a5bf;
}

div[data-testid="stMetricValue"] {
    color: white;
}

.stSelectbox label, .stMultiSelect label,
.stTextInput label, .stTextArea label {
    color: #c9d6e8 !important;
}

.stButton > button {
    background: linear-gradient(90deg, #2677d7, #269bdc);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 700;
    padding: 9px 18px;
}

.stButton > button:hover {
    border: 1px solid #65b6ff;
    color: white;
}

div[data-testid="stDownloadButton"] button {
    background: #152943;
    color: #dcecff;
    border: 1px solid #315071;
    border-radius: 9px;
}

hr {
    border-color: #253650;
}

[data-testid="stDataFrame"] {
    border: 1px solid #253650;
    border-radius: 10px;
}

footer {
    visibility: hidden;
}
/* Remove unwanted empty bordered Streamlit blocks */
div[data-testid="stVerticalBlockBorderWrapper"]:empty {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# LOAD DATA
# =====================================================

@st.cache_data
def load_csv(path):
    if not os.path.exists(path):
        return pd.DataFrame()
    return pd.read_csv(path)

df = load_csv("data/processed/master_financial_dataset.csv")
features = load_csv("data/processed/financial_features.csv")
models = load_csv("data/processed/model_comparison.csv")
news = load_csv("data/processed/cleaned_financial_news.csv")
clustered = load_csv("data/processed/clustered_financial_data.csv")

if not df.empty:
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["ticker", "date"])

if not features.empty:
    features["date"] = pd.to_datetime(features["date"])

if not clustered.empty:
    clustered["date"] = pd.to_datetime(clustered["date"])


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def metric_card(label, value, note=""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


def page_header(title, subtitle):
    st.markdown(f'<div class="page-title">{title}</div>',
                unsafe_allow_html=True)
    st.markdown(f'<div class="page-subtitle">{subtitle}</div>',
                unsafe_allow_html=True)


def chart_layout(fig, height=390):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#101b2e",
        font=dict(family="Inter", color="#dbe7f7", size=11),
        height=height,
        margin=dict(l=15, r=15, t=45, b=15),
        legend=dict(
            orientation="h",
            y=1.12,
            x=0
        ),
        xaxis=dict(
            showgrid=False,
            linecolor="#263954"
        ),
        yaxis=dict(
            gridcolor="#24344b",
            zerolinecolor="#24344b"
        )
    )
    return fig


# =====================================================
# AI STOCK PREDICTION ENGINE
# =====================================================

NUMERIC_FEATURES = [
    "daily_return",
    "SMA_20",
    "SMA_50",
    "RSI_14",
    "volatility_20",
    "sharpe_ratio_20",
    "high_low_pct",
    "open_close_pct",
    "volume_change"
]


def calculate_latest_stock_features(stock):

    stock = stock.sort_values("date").copy()

    close = stock["close"]
    high = stock["high"]
    low = stock["low"]
    open_price = stock["open"]
    volume = stock["volume"]

    daily_return = close.pct_change()

    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(14).mean().iloc[-1]
    avg_loss = loss.rolling(14).mean().iloc[-1]

    if avg_loss == 0 and avg_gain > 0:
        rsi = 100
    elif avg_gain == 0 and avg_loss > 0:
        rsi = 0
    elif avg_gain == 0 and avg_loss == 0:
        rsi = 50
    else:
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

    rolling_volatility = daily_return.rolling(20).std().iloc[-1]
    rolling_mean = daily_return.rolling(20).mean().iloc[-1]

    sharpe = (
        rolling_mean / rolling_volatility
        if rolling_volatility != 0 else 0
    )

    values = {
        "daily_return": daily_return.iloc[-1],
        "SMA_20": close.rolling(20).mean().iloc[-1],
        "SMA_50": close.rolling(50).mean().iloc[-1],
        "RSI_14": rsi,
        "volatility_20": rolling_volatility,
        "sharpe_ratio_20": sharpe,
        "high_low_pct": (high.iloc[-1] - low.iloc[-1]) / close.iloc[-1],
        "open_close_pct": (
            (close.iloc[-1] - open_price.iloc[-1]) / open_price.iloc[-1]
        ),
        "volume_change": volume.pct_change().iloc[-1]
    }

    if not np.isfinite(list(values.values())).all():
        raise ValueError("Unable to calculate all latest indicators.")

    return values


@st.cache_resource
def load_prediction_models():

    return {
        "random_forest": joblib.load("models/random_forest.pkl"),
        "xgboost": joblib.load("models/xgboost.pkl"),
        "linear": joblib.load("models/linear_regression.pkl"),
        "kmeans": joblib.load("models/kmeans.pkl"),
        "cluster_scaler": joblib.load("models/cluster_scaler.pkl"),
        "metadata": joblib.load("models/model_features.pkl")
    }


def predict_all_stocks():

    if df.empty:
        raise ValueError("Financial dataset is unavailable.")

    trained = load_prediction_models()

    feature_columns = trained["metadata"]["feature_columns"]

    results = []

    for ticker in sorted(df["ticker"].unique()):

        stock = df[df["ticker"] == ticker].sort_values("date")

        indicators = calculate_latest_stock_features(stock)

        # Reconstruct the exact feature columns used during training
        model_input = {column: 0 for column in feature_columns}

        for column, value in indicators.items():
            model_input[column] = value

        ticker_column = f"ticker_{ticker}"

        if ticker_column in model_input:
            model_input[ticker_column] = 1

        X = pd.DataFrame(
            [model_input],
            columns=feature_columns
        )

        # Random Forest direction prediction
        direction = int(
            trained["random_forest"].predict(X)[0]
        )

        # Regression predictions
        xgb_return = float(
            trained["xgboost"].predict(X)[0]
        )

        linear_return = float(
            trained["linear"].predict(X)[0]
        )

        # K-Means market cluster
        cluster_input = pd.DataFrame(
            [[indicators[column] for column in NUMERIC_FEATURES]],
            columns=NUMERIC_FEATURES
        )

        scaled_input = trained["cluster_scaler"].transform(
            cluster_input
        )

        cluster = int(
            trained["kmeans"].predict(scaled_input)[0]
        )

        results.append({
            "Ticker": ticker,
            "Direction": "UP" if direction == 1 else "DOWN",
            "XGBoost Return (%)": xgb_return * 100,
            "Linear Regression Return (%)": linear_return * 100,
            "Market Cluster": cluster,
            "Latest Data Date": stock.iloc[-1]["date"]
        })

    return pd.DataFrame(results)

# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("""
    <div class="brand">Fin<span>Sight</span> ✦</div>
    <div class="brand-sub">FINANCIAL INTELLIGENCE PLATFORM</div>
    """, unsafe_allow_html=True)

    st.write("")
    st.divider()

    st.markdown('<div class="top-label">WORKSPACE</div>',
                unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        [
            "Market Overview",
            "Data Explorer",
            "Visual Analytics",
            "ML Studio",
            "News & Sentiment",
            "FinSight AI",
            "Reports & Export"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown('<div class="top-label">CONNECTED DATA SOURCES</div>',
                unsafe_allow_html=True)

    sources = [
        "Alpha Vantage",
        "Finnhub",
        "FRED",
        "NewsAPI",
        "Frankfurter"
    ]

    for source in sources:
        st.markdown(
            f'<div style="padding:7px 0;color:#bdcce0;font-size:12px;">'
            f'<span style="color:#20d69b;">●</span>&nbsp;&nbsp;'
            f'{source}</div>',
            unsafe_allow_html=True
        )

    st.divider()

    st.markdown(
        '<div style="color:#71849e;font-size:11px;">'
        'FinSight v1.0<br>MCA Financial Analytics Project'
        '</div>',
        unsafe_allow_html=True
    )


# =====================================================
# TOP HEADER
# =====================================================

col_title, col_status = st.columns([3, 1])

with col_title:
    st.markdown(
        '<div class="top-label">MARKET INTELLIGENCE / DASHBOARD</div>',
        unsafe_allow_html=True
    )

with col_status:
    st.markdown(
        '<div style="text-align:right;color:#20d69b;'
        'font-size:12px;font-weight:700;">● DATASET LOADED</div>',
        unsafe_allow_html=True
    )

st.write("")


# =====================================================
# MARKET OVERVIEW
# =====================================================

if page == "Market Overview":

    page_header(
        "Market Overview",
        "Monitor your selected equities and explore historical market performance."
    )

    if df.empty:
        st.error("Financial dataset not found. Run preprocessing first.")
        st.stop()

    tickers = sorted(df["ticker"].dropna().unique())

    # Watchlist
    st.markdown('<div class="section-heading">✦ Market Watchlist</div>',
                unsafe_allow_html=True)

    watch_data = []

    for ticker in tickers:
        s = df[df["ticker"] == ticker].sort_values("date")

        if len(s) >= 2:
            last = s.iloc[-1]
            prev = s.iloc[-2]

            change = last["close"] - prev["close"]
            pct = change / prev["close"] * 100 if prev["close"] else 0

            watch_data.append({
                "Ticker": ticker,
                "Latest Close (USD)": round(last["close"], 2),
                "Change (%)": round(pct, 2),
                "Volume": int(last["volume"]),
                "Date": last["date"].strftime("%d %b %Y")
            })

    watch_df = pd.DataFrame(watch_data)

    if not watch_df.empty:
        st.dataframe(
            watch_df.style.format({
                "Latest Close (USD)": "${:.2f}",
                "Change (%)": "{:+.2f}%"
            }),
            use_container_width=True,
            hide_index=True
        )

    st.markdown('<div class="section-heading">✦ Stock Intelligence</div>',
                unsafe_allow_html=True)

    selected = st.selectbox("Select company", tickers)

    stock = df[df["ticker"] == selected].sort_values("date")
    latest = stock.iloc[-1]
    previous = stock.iloc[-2] if len(stock) > 1 else latest

    change = latest["close"] - previous["close"]
    pct = change / previous["close"] * 100 if previous["close"] else 0

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("LATEST STORED CLOSE",
                    f"${latest['close']:,.2f}",
                    "USD · Historical dataset")

    with c2:
        metric_card("PRICE CHANGE",
                    f"{change:+.2f}",
                    f"{pct:+.2f}% between observations")

    with c3:
        metric_card("TRADING VOLUME",
                    f"{latest['volume']:,.0f}",
                    "Latest available observation")

    with c4:
        metric_card("OBSERVATIONS",
                    f"{len(stock)}",
                    "Stored historical records")

    st.markdown('<div class="section-heading">✦ Price Performance</div>',
                unsafe_allow_html=True)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=stock["date"],
        y=stock["close"],
        mode="lines",
        name=selected,
        line=dict(color="#4da3ff", width=3),
        fill="tozeroy",
        fillcolor="rgba(77,163,255,0.08)"
    ))

    fig.update_layout(
        title=f"{selected} · Historical Closing Price",
        yaxis_title="Price (USD)"
    )

    st.plotly_chart(chart_layout(fig, 420),
                    use_container_width=True)

    left, right = st.columns([1.5, 1])

    with left:
        volume_fig = px.bar(
            stock,
            x="date",
            y="volume",
            title="Trading Volume"
        )
        volume_fig.update_traces(marker_color="#35d6ed")
        st.plotly_chart(chart_layout(volume_fig, 320),
                        use_container_width=True)

    with right:
        st.markdown('<div class="section-heading">Latest Trading Details</div>',
                    unsafe_allow_html=True)

        details = pd.DataFrame({
            "Metric": ["Open", "High", "Low", "Close", "Volume"],
            "Value": [
                f"${latest['open']:.2f}",
                f"${latest['high']:.2f}",
                f"${latest['low']:.2f}",
                f"${latest['close']:.2f}",
                f"{latest['volume']:,.0f}"
            ]
        })

        st.dataframe(details, hide_index=True, use_container_width=True)

    st.caption(
        f"Data source: Alpha Vantage · Latest stored observation: "
        f"{latest['date'].date()}. This is historical dataset information, "
        f"not a live market quote."
    )


# =====================================================
# DATA EXPLORER
# =====================================================

elif page == "Data Explorer":

    page_header(
        "Data Explorer",
        "Explore, filter and download the integrated financial dataset."
    )

    if df.empty:
        st.warning("Master dataset unavailable.")
        st.stop()

    tickers = sorted(df["ticker"].unique())

    selected = st.multiselect(
        "Filter by ticker",
        tickers,
        default=tickers
    )

    filtered = df[df["ticker"].isin(selected)]

    a, b, c = st.columns(3)
    a.metric("Total Records", len(filtered))
    b.metric("Companies", filtered["ticker"].nunique())
    c.metric("Data Columns", len(filtered.columns))

    st.markdown('<div class="section-heading">Financial Records</div>',
                unsafe_allow_html=True)

    st.dataframe(filtered, use_container_width=True, height=480)

    st.download_button(
        "Download Filtered Dataset",
        filtered.to_csv(index=False),
        "FinSight_Data_Explorer.csv",
        "text/csv"
    )


# =====================================================
# VISUAL ANALYTICS
# =====================================================

elif page == "Visual Analytics":

    page_header(
        "Visual Analytics",
        "Compare stock performance, returns and financial indicators."
    )

    if df.empty:
        st.warning("Dataset unavailable.")
        st.stop()

    pivot = df.pivot_table(
        index="date",
        columns="ticker",
        values="close"
    ).sort_index()

    normalized = pivot.div(pivot.iloc[0]).mul(100)

    fig = px.line(
        normalized,
        title="Relative Stock Performance · Base 100"
    )

    st.plotly_chart(chart_layout(fig, 430),
                    use_container_width=True)

    if not features.empty:

        left, right = st.columns(2)

        with left:
            returns = px.box(
                features,
                x="ticker",
                y="daily_return",
                color="ticker",
                title="Daily Return Distribution"
            )
            st.plotly_chart(chart_layout(returns, 360),
                            use_container_width=True)

        with right:
            rsi = px.line(
                features,
                x="date",
                y="RSI_14",
                color="ticker",
                title="Relative Strength Index (RSI)"
            )
            rsi.add_hline(y=70, line_dash="dash",
                          line_color="#ff647c")
            rsi.add_hline(y=30, line_dash="dash",
                          line_color="#20d69b")
            st.plotly_chart(chart_layout(rsi, 360),
                            use_container_width=True)

        volatility = px.line(
            features,
            x="date",
            y="volatility_20",
            color="ticker",
            title="20-Observation Rolling Volatility"
        )

        st.plotly_chart(chart_layout(volatility, 360),
                        use_container_width=True)


# =====================================================
# ML STUDIO
# =====================================================


# =====================================================
# ML STUDIO
# =====================================================

elif page == "ML Studio":

    page_header(
        "AI Stock Prediction Studio",
        "Multi-stock predictions powered by trained machine learning models."
    )

    st.markdown(
        '<div class="section-heading">✦ AI Prediction Engine</div>',
        unsafe_allow_html=True
    )

    if st.button("Generate Stock Predictions", type="primary"):

        try:
            predictions = predict_all_stocks()

            st.session_state["stock_predictions"] = predictions

        except Exception as error:
            st.error(f"Prediction failed: {error}")

    if "stock_predictions" in st.session_state:

        predictions = st.session_state["stock_predictions"]

        st.success("Predictions generated using trained FinSight models.")

        st.markdown(
            '<div class="section-heading">✦ Five-Stock Prediction Board</div>',
            unsafe_allow_html=True
        )

        cols = st.columns(5)

        for col, (_, result) in zip(cols, predictions.iterrows()):

            direction = result["Direction"]

            with col:
                with st.container(border=True):

                    st.caption(f"STOCK · {result['Ticker']}")

                    if direction == "UP":
                        st.success("UP ↑")
                    else:
                        st.error("DOWN ↓")

                    st.caption("Random Forest Prediction")

                    st.metric(
                        "XGBoost Return",
                        f"{result['XGBoost Return (%)']:+.3f}%"
                    )

                    st.metric(
                        "Linear Regression",
                        f"{result['Linear Regression Return (%)']:+.3f}%"
                    )

                    st.caption(
                        f"K-Means Cluster {result['Market Cluster']}"
                    )

        st.markdown(
            '<div class="section-heading">✦ Prediction Comparison</div>',
            unsafe_allow_html=True
        )

        st.dataframe(
            predictions,
            use_container_width=True,
            hide_index=True
        )

        fig = px.bar(
            predictions,
            x="Ticker",
            y=[
                "XGBoost Return (%)",
                "Linear Regression Return (%)"
            ],
            barmode="group",
            title="Predicted Return Comparison"
        )

        st.plotly_chart(
            chart_layout(fig, 380),
            use_container_width=True
        )

        st.caption(
            "Prediction inputs use each stock's latest stored observation. "
            "Returns are estimates for the next observed trading session, "
            "not guaranteed outcomes."
        )

    else:
        st.info(
            "Click Generate Stock Predictions to run all four trained models."
        )

    st.divider()


    st.markdown(
        '<div class="section-heading">✦ Model Performance</div>',
        unsafe_allow_html=True
    )

    if not models.empty:

        rf = models[models["Model"] == "Random Forest"]
        xgb = models[models["Model"] == "XGBoost"]
        linear = models[models["Model"] == "Linear Regression"]

        c1, c2, c3 = st.columns(3)

        with c1:
            accuracy = rf["Accuracy"].iloc[0] * 100 if not rf.empty else 0
            st.metric("Random Forest Accuracy", f"{accuracy:.1f}%")

        with c2:
            mae = xgb["MAE"].iloc[0] if not xgb.empty else 0
            st.metric("XGBoost MAE", f"{mae:.5f}")

        with c3:
            r2 = linear["R2"].iloc[0] if not linear.empty else 0
            st.metric("Linear Regression R²", f"{r2:.4f}")

        st.markdown("### Model Comparison")

        st.dataframe(
            models,
            use_container_width=True,
            hide_index=True
        )

        regression = models.dropna(subset=["MAE"]).copy()

        if not regression.empty:

            fig = px.bar(
                regression,
                x="Model",
                y="MAE",
                color="Model",
                text="MAE",
                title="Regression Models — Mean Absolute Error",
                template="plotly_dark"
            )

            fig.update_traces(texttemplate="%{text:.5f}", textposition="outside")

            st.plotly_chart(
                chart_layout(fig, 380),
                use_container_width=True
            )

        st.caption(
            "Lower MAE and RMSE indicate smaller prediction errors. "
            "R² values closer to 1 indicate better fit."
        )

    st.warning(
        "Experimental predictions only. Models use a limited historical "
        "dataset and are not financial advice."
    )


# =====================================================
# NEWS AND SENTIMENT
# =====================================================

elif page == "News & Sentiment":

    page_header(
        "News & Sentiment",
        "Explore collected financial headlines and news coverage."
    )

    if news.empty:
        st.warning("News dataset unavailable.")
        st.stop()

    st.metric("Collected Articles", len(news))

    search = st.text_input("Search news headlines")

    display_news = news.copy()

    if "title" in display_news.columns and search:
        display_news = display_news[
            display_news["title"].astype(str).str.contains(
                search, case=False, na=False
            )
        ]

    for _, article in display_news.iterrows():

        title = html.escape(str(article.get("title", "Untitled")))
        description = article.get("description", "")
        source = html.escape(str(article.get("source", "News source")))
        url = article.get("url", "")

        with st.container(border=True):

            st.markdown(f"**{title}**")
            st.caption(source)

            if pd.notna(description):
                st.write(description)

            if pd.notna(url) and str(url).startswith("http"):
                st.markdown(f"[Read full article]({url})")


# =====================================================
# FINSIGHT AI
# =====================================================

elif page == "FinSight AI":

    page_header(
        "FinSight AI",
        "AI-powered financial research and educational assistant."
    )

    st.markdown("""
    <div class="panel">
    <div style="color:#4da3ff;font-size:12px;font-weight:700;">
    FINSIGHT INTELLIGENCE ENGINE
    </div>
    <h3 style="color:white;">Ask. Explore. Understand.</h3>
    <p style="color:#91a4bd;">
    Ask questions about financial indicators, market analytics,
    stock performance and machine learning concepts.
    </p>
    </div>
    """, unsafe_allow_html=True)

    question = st.text_area(
        "Your question",
        placeholder="Example: Explain the RSI indicator..."
    )

    if st.button("Ask FinSight AI"):

        if not question.strip():
            st.warning("Please enter a question.")

        else:
            try:
                from google import genai
                from dotenv import load_dotenv

                load_dotenv()

                api_key = os.getenv("GEMINI_API_KEY")

                if not api_key:
                    st.error("Gemini API key not configured.")

                else:
                    client = genai.Client(api_key=api_key)

                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=(
                            "You are FinSight AI, a financial analytics "
                            "and educational assistant. Explain clearly. "
                            "Do not give personalized investment advice.\n\n"
                            + question
                        )
                    )

                    st.markdown("### AI Response")
                    st.write(response.text)

            except Exception as error:
                st.error(f"AI request failed: {error}")


# =====================================================
# REPORTS AND EXPORT
# =====================================================

elif page == "Reports & Export":

    page_header(
        "Reports & Export",
        "Download datasets and review your FinSight project results."
    )

    if df.empty:
        st.warning("Dataset unavailable.")
        st.stop()

    st.markdown('<div class="section-heading">Dataset Summary</div>',
                unsafe_allow_html=True)

    a, b, c = st.columns(3)

    a.metric("Stock Records", len(df))
    b.metric("Companies", df["ticker"].nunique())
    c.metric("Data Fields", len(df.columns))

    summary = df.groupby("ticker")["close"].agg(
        Records="count",
        Average="mean",
        Minimum="min",
        Maximum="max"
    )

    st.dataframe(summary, use_container_width=True)

    st.download_button(
        "Download Complete Financial Dataset",
        df.to_csv(index=False),
        "FinSight_Complete_Dataset.csv",
        "text/csv"
    )

    if not features.empty:
        st.download_button(
            "Download Engineered Features",
            features.to_csv(index=False),
            "FinSight_Features.csv",
            "text/csv"
        )

    if not models.empty:
        st.download_button(
            "Download ML Results",
            models.to_csv(index=False),
            "FinSight_Model_Results.csv",
            "text/csv"
        )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:12px;color:#71849e;font-size:11px;">
    <b style="color:#9bb8d9;">FinSight</b> · Financial Market Intelligence Platform
    <br><br>
    Master of Computer Applications · Experimental Financial Analytics
</div>
""", unsafe_allow_html=True)
