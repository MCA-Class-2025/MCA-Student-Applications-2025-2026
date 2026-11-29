from pathlib import Path
import streamlit as st

# Run standalone:
#   streamlit run Dashboard/eda_dashboard.py
#
# Or import render_eda_dashboard() into your existing app.py page router.

st.set_page_config(
    page_title="IngredientCheck AI | EDA Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"

st.markdown(
    """
    <style>
    .stApp {
        background: #0b1020;
        color: #f4f6fb;
    }
    [data-testid="stHeader"] {
        background: rgba(11,16,32,0.95);
    }
    .dashboard-subtitle {
        color: #aab5ca;
        font-size: 0.95rem;
        margin-top: -0.55rem;
        margin-bottom: 1.15rem;
    }
    .kpi {
        background: linear-gradient(135deg, #151f38, #20264b);
        border: 1px solid #2b3858;
        border-radius: 12px;
        padding: 15px 17px;
        min-height: 90px;
    }
    .kpi-label {
        color: #aab5ca;
        font-size: 0.78rem;
        margin-bottom: 5px;
    }
    .kpi-value {
        color: #ffffff;
        font-size: 1.55rem;
        font-weight: 700;
    }
    .chart-card {
        background: #111a2e;
        border: 1px solid #273653;
        border-radius: 12px;
        padding: 12px;
        margin-bottom: 12px;
    }
    .chart-title {
        font-size: 1rem;
        font-weight: 650;
        color: #f4f6fb;
        margin: 0 0 8px 2px;
    }
    .insight {
        background: #15233a;
        border-left: 4px solid #38bdf8;
        border-radius: 8px;
        padding: 11px 14px;
        color: #dce7f8;
        margin: 7px 0 12px 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

def show_chart(title: str, filename: str, caption: str):
    path = ASSETS / filename
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.markdown(f'<div class="chart-title">{title}</div>', unsafe_allow_html=True)
    if path.exists():
        st.image(str(path), use_container_width=True)
    else:
        st.error(f"Chart image not found: {path}")
    st.caption(caption)
    st.markdown("</div>", unsafe_allow_html=True)

def render_eda_dashboard():
    st.title("📊 IngredientCheck AI — EDA Dashboard")
    st.markdown(
        '<div class="dashboard-subtitle">'
        'Food nutrition, pricing and dataset-fusion analysis'
        '</div>',
        unsafe_allow_html=True,
    )

    # These counts describe the combined dataset represented by the source labels
    # in the supplied charts. Update them if the underlying CSV changes.
    kpis = [
        ("TOTAL RECORDS", "5,811"),
        ("DATA GROUPS", "2"),
        ("DATA ATTRIBUTES", "83"),
        ("EDA VISUALIZATIONS", "6"),
    ]
    cols = st.columns(4)
    for col, (label, value) in zip(cols, kpis):
        col.markdown(
            f'<div class="kpi"><div class="kpi-label">{label}</div>'
            f'<div class="kpi-value">{value}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("")
    st.info(
        "Dataset scope: these supplied charts compare Phase1_Fused with "
        "Packaged_Foods_India. They represent the combined two-group dataset, "
        "not only the five-API Phase 1 dataset."
    )

    st.subheader("1. Nutrition and Source Comparison")
    left, right = st.columns(2, gap="large")
    with left:
        show_chart(
            "Calories Distribution by Data Source",
            "calories_by_source.png",
            "The boxplots compare calorie distributions and show high-value outliers "
            "in both source groups.",
        )
    with right:
        show_chart(
            "Average Nutrition by Data Source",
            "average_nutrition_by_source.png",
            "The supplied chart compares average energy, fat, sugar and protein. "
            "Because the measures use different units and scales, interpret the "
            "smaller bars carefully.",
        )

    st.subheader("2. Relationships and Correlations")
    left, right = st.columns(2, gap="large")
    with left:
        show_chart(
            "Calories vs Price (INR)",
            "calories_vs_price.png",
            "Most observations are clustered at lower calorie and price values; "
            "a small number of extreme observations stretch the axes.",
        )
    with right:
        show_chart(
            "Correlation Heatmap — Fused Dataset",
            "correlation_heatmap.png",
            "The displayed matrix shows a positive correlation between energy and "
            "fat (0.73), and between energy and carbohydrates (0.59). "
            "Correlation does not establish causation.",
        )

    st.subheader("3. Distribution and Outlier Analysis")
    left, right = st.columns(2, gap="large")
    with left:
        show_chart(
            "Distribution of Price (INR)",
            "price_distribution.png",
            "The price distribution is strongly right-skewed, with most observations "
            "concentrated around the lower-price range.",
        )
    with right:
        show_chart(
            "Serving Size Distribution (g)",
            "serving_size_distribution.png",
            "The boxplot shows many observations away from the central value. "
            "Check the underlying records and units before treating them as errors.",
        )

    st.subheader("4. Key Observations")
    observations = [
        "Energy and fat have a positive correlation of 0.73 in the supplied heatmap.",
        "Energy and carbohydrates have a positive correlation of 0.59.",
        "Price has weak correlations with the nutrition variables shown in the heatmap.",
        "Price values are right-skewed, so the median and quartiles should be reported alongside the mean.",
        "The calorie and serving-size charts contain extreme observations that should be checked against the source records.",
    ]
    for item in observations:
        st.markdown(f'<div class="insight">• {item}</div>', unsafe_allow_html=True)

    st.caption(
        "Prepared from the six EDA chart images supplied for IngredientCheck AI. "
        "For refreshed charts and live filtering, connect this page to the source CSV "
        "and regenerate the plots from the data."
    )

# Standalone page entry point.
render_eda_dashboard()
