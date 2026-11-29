import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Fused Data Science Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

FILE = Path(__file__).parent / "fused-price-prediction-dataset (1).csv"

# ---------------------------------------------------------
# LIGHT BLUE UI THEME
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #f3f8ff;
        color: #24364b;
    }

    [data-testid="stHeader"] {
        background: rgba(243, 248, 255, 0.92);
    }

    [data-testid="stSidebar"] {
        background: #e5f1ff;
        border-right: 1px solid #cbdff5;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.2rem;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #163e68;
        font-weight: 700;
    }

    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p {
        color: #304b67 !important;
        font-size: 0.9rem !important;
        font-weight: 500;
    }

    h1 {
        color: #153e68 !important;
        font-size: 2rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.03em;
        padding-bottom: 0.15rem;
    }

    h2 {
        color: #1d4f7c !important;
        font-size: 1.35rem !important;
        font-weight: 700 !important;
        margin-top: 0.8rem !important;
    }

    h3 {
        color: #28577f !important;
        font-size: 1.05rem !important;
        font-weight: 700 !important;
    }

    p, li, label, .stMarkdown {
        font-size: 0.93rem;
        line-height: 1.55;
    }

    .page-subtitle {
        color: #5c7189;
        font-size: 0.98rem;
        margin-top: -0.45rem;
        margin-bottom: 1.35rem;
    }

    .section-label {
        color: #58718d;
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.35rem;
    }

    div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #d5e6f8;
        border-radius: 14px;
        padding: 17px 18px;
        box-shadow: 0 3px 12px rgba(42, 93, 145, 0.06);
        min-height: 115px;
    }

    div[data-testid="stMetricLabel"] {
        color: #5d7187 !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
    }

    div[data-testid="stMetricValue"] {
        color: #174a78 !important;
        font-size: 1.55rem !important;
        font-weight: 800 !important;
    }

    div[data-testid="stPlotlyChart"] {
        background: #ffffff;
        border: 1px solid #d8e7f6;
        border-radius: 14px;
        padding: 8px 8px 0 8px;
        box-shadow: 0 3px 12px rgba(42, 93, 145, 0.05);
    }

    div[data-testid="stTabs"] button {
        font-size: 0.92rem;
        font-weight: 600;
    }

    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #1769aa;
    }

    div[data-testid="stAlert"] {
        border-radius: 12px;
    }

    .filter-note {
        background: #f5faff;
        border: 1px solid #cfe2f6;
        border-radius: 10px;
        padding: 10px 12px;
        color: #526b84;
        font-size: 0.82rem;
        line-height: 1.45;
    }

    .stDownloadButton button {
        background: #1769aa;
        color: white;
        border: 0;
        border-radius: 9px;
        font-weight: 600;
        padding: 0.55rem 1rem;
    }

    .stDownloadButton button:hover {
        background: #12568e;
        color: white;
    }

    hr {
        border-color: #d9e7f5;
    }

    @media (max-width: 768px) {
        h1 { font-size: 1.55rem !important; }
        div[data-testid="stMetricValue"] { font-size: 1.2rem !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# LOAD AND PREPARE DATA
# ---------------------------------------------------------
@st.cache_data(show_spinner="Loading and preparing your dataset...")
def load_data(path_string):
    data = pd.read_csv(path_string, low_memory=False)

    # Normalize column names and clean common fields.
    data.columns = data.columns.str.strip()
    if "date" in data.columns:
        data["date"] = pd.to_datetime(data["date"], errors="coerce")

    for col in ["category", "data_source", "api_source", "quarter"]:
        if col in data.columns:
            data[col] = data[col].astype("string").str.strip()

    for col in [
        "price", "category_expense", "quantity", "budget", "savings",
        "monthly_income", "monthly_expense", "inflation_rate",
        "exchange_rate", "demand_index", "api_price", "price_change",
        "rolling_avg_price", "future_price"
    ]:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    if "is_weekend" in data.columns:
        if data["is_weekend"].dtype == object:
            data["is_weekend"] = (
                data["is_weekend"].astype("string").str.lower()
                .map({"true": True, "false": False, "1": True, "0": False,
                      "yes": True, "no": False})
            )
        else:
            data["is_weekend"] = data["is_weekend"].astype("boolean")

    return data


if not FILE.exists():
    st.error(
        "CSV file not found. Put 'fused-price-prediction-dataset (1).csv' "
        "in the same folder as app.py."
    )
    st.stop()

try:
    df = load_data(str(FILE))
except Exception as exc:
    st.error(f"Could not read the CSV file: {exc}")
    st.stop()

if df.empty:
    st.error("The CSV file has no rows.")
    st.stop()

required_for_dashboard = ["date", "category", "price"]
missing_required = [c for c in required_for_dashboard if c not in df.columns]
if missing_required:
    st.error("Required column(s) not found: " + ", ".join(missing_required))
    st.write("Columns available in your file:", df.columns.tolist())
    st.stop()

# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------
header_left, header_right = st.columns([5, 1])
with header_left:
    st.title("Fused Dataset Analytics")
    st.markdown(
        '<div class="page-subtitle">Exploratory data analysis, price trends, '
        'expense patterns and data-source comparison.</div>',
        unsafe_allow_html=True,
    )
with header_right:
    st.markdown(
        '<div style="text-align:right;padding-top:1.15rem;color:#6a8199;'
        'font-size:0.82rem;font-weight:600;">PYTHON · EDA</div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------
# FILTER SIDEBAR
# ---------------------------------------------------------
st.sidebar.markdown("## 🎛️ Dashboard Filters")
st.sidebar.caption("Change a filter to update the charts and summary cards.")

if "date" in df.columns and df["date"].notna().any():
    min_date = df["date"].min().date()
    max_date = df["date"].max().date()
    date_range = st.sidebar.date_input(
        "📅 Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        help="Choose the start and end date for analysis.",
    )
else:
    min_date, max_date = None, None
    date_range = ()

category_options = sorted(df["category"].dropna().astype(str).unique().tolist())
selected_categories = st.sidebar.multiselect(
    "🗂️ Category",
    options=category_options,
    default=category_options,
    help="Select one or more categories.",
)

if "data_source" in df.columns:
    source_options = sorted(df["data_source"].dropna().astype(str).unique().tolist())
else:
    source_options = []
selected_sources = st.sidebar.multiselect(
    "🔌 Data source",
    options=source_options,
    default=source_options,
    help="Filter records by where the data came from.",
) if source_options else []

if "api_source" in df.columns:
    api_options = sorted(df["api_source"].dropna().astype(str).unique().tolist())
else:
    api_options = []
selected_api_sources = st.sidebar.multiselect(
    "🌐 API source",
    options=api_options,
    default=api_options,
    help="Optional filter for API provider.",
) if api_options else []

if "quarter" in df.columns:
    quarter_options = sorted(df["quarter"].dropna().astype(str).unique().tolist())
else:
    quarter_options = []
selected_quarters = st.sidebar.multiselect(
    "📆 Quarter",
    options=quarter_options,
    default=quarter_options,
) if quarter_options else []

day_type = st.sidebar.selectbox(
    "🗓️ Day type",
    ["All days", "Weekdays", "Weekends"],
    index=0,
)

valid_prices = df["price"].dropna()
if not valid_prices.empty:
    price_min = float(valid_prices.min())
    price_max = float(valid_prices.max())
    if price_min < price_max:
        selected_price_range = st.sidebar.slider(
            "💰 Price range",
            min_value=price_min,
            max_value=price_max,
            value=(price_min, price_max),
            help="Limit the dataset to a price range.",
        )
    else:
        selected_price_range = (price_min, price_max)
        st.sidebar.caption(f"All available prices are {price_min:,.2f}.")
else:
    selected_price_range = (0.0, 0.0)

st.sidebar.markdown("---")
if st.sidebar.button("↻ Reset all filters", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

st.sidebar.markdown(
    '<div class="filter-note">Filters apply to the charts below. '
    'If a graph has no usable values, the dashboard will explain why.</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# APPLY FILTERS
# ---------------------------------------------------------
filtered = df.copy()

if isinstance(date_range, (tuple, list)) and len(date_range) == 2 and "date" in filtered:
    start_date, end_date = date_range
    filtered = filtered[
        filtered["date"].notna()
        & (filtered["date"].dt.date >= start_date)
        & (filtered["date"].dt.date <= end_date)
    ]

filtered = filtered[filtered["category"].astype("string").isin(selected_categories)]

if source_options and "data_source" in filtered:
    filtered = filtered[filtered["data_source"].astype("string").isin(selected_sources)]

if api_options and "api_source" in filtered:
    filtered = filtered[filtered["api_source"].astype("string").isin(selected_api_sources)]

if quarter_options and "quarter" in filtered:
    filtered = filtered[filtered["quarter"].astype("string").isin(selected_quarters)]

if "price" in filtered and filtered["price"].notna().any():
    filtered = filtered[
        filtered["price"].isna()
        | filtered["price"].between(selected_price_range[0], selected_price_range[1])
    ]

if day_type != "All days" and "is_weekend" in filtered.columns:
    weekend_values = filtered["is_weekend"]
    if day_type == "Weekdays":
        filtered = filtered[weekend_values != True]  # noqa: E712
    else:
        filtered = filtered[weekend_values == True]  # noqa: E712

if filtered.empty:
    st.warning("No records match the selected filters. Adjust the filters in the sidebar.")
    st.stop()

# ---------------------------------------------------------
# COMMON CHART STYLING AND HELPERS
# ---------------------------------------------------------
CHART_COLORS = [
    "#2F80ED", "#56CCF2", "#27AE60", "#F2C94C",
    "#9B51E0", "#F2994A", "#EB5757", "#2D9CDB"
]

def style(fig, height=370):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=22, r=22, t=62, b=30),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(family="Inter, Arial, sans-serif", size=12, color="#38516b"),
        title=dict(font=dict(size=16, color="#194a76"), x=0.02, xanchor="left"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=10),
        ),
        colorway=CHART_COLORS,
        hoverlabel=dict(bgcolor="#ffffff", font_size=12, font_family="Inter"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#eaf1f8", zerolinecolor="#d9e5f1")
    fig.update_yaxes(showgrid=True, gridcolor="#eaf1f8", zerolinecolor="#d9e5f1")
    return fig

def show_chart(fig, title, explanation):
    st.markdown(f"### {title}")
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})
    st.caption(explanation)

def show_empty(message):
    st.info(message)

expenses = (
    filtered.dropna(subset=["category_expense"]).copy()
    if "category_expense" in filtered.columns
    else pd.DataFrame()
)

# ---------------------------------------------------------
# SUMMARY CARDS
# ---------------------------------------------------------
st.markdown("## Dataset Overview")
m1, m2, m3, m4 = st.columns(4, gap="medium")

price_series = filtered["price"].dropna()
m1.metric("Filtered Records", f"{len(filtered):,}")
m2.metric(
    "Average Price",
    f"₹{price_series.mean():,.2f}" if not price_series.empty else "N/A",
)
m3.metric(
    "Total Price Values",
    f"₹{price_series.sum():,.2f}" if not price_series.empty else "N/A",
)
m4.metric("Categories", f"{filtered['category'].nunique():,}")

st.markdown("---")

# ---------------------------------------------------------
# ALL 10 GRAPHS ON ONE PAGE (NO TABS)
# Two-column layout keeps charts aligned and all graphs visible
# ---------------------------------------------------------

# GRAPH 1: Category-wise expense
row1_left, row1_right = st.columns(2, gap="large")
with row1_left:
    if not expenses.empty:
        agg = (
            expenses.groupby("category", dropna=True)["category_expense"]
            .sum().sort_values(ascending=True).reset_index()
        )
        fig = px.bar(
            agg, x="category_expense", y="category", orientation="h",
            color="category_expense", color_continuous_scale=["#bfe8ff", "#2378c8"],
            labels={"category_expense": "Recorded expense (₹)", "category": "Category"},
            title="Recorded Expense by Category",
        )
        fig.update_layout(coloraxis_showscale=False)
        show_chart(style(fig), "1. Category-wise Expense Analysis",
                   "Compares recorded category expense totals. Missing values are excluded.")
    else:
        show_empty("Graph 1: No category expense values are available for these filters.")

# GRAPH 2: Expense trend over time
with row1_right:
    if not expenses.empty:
        daily = expenses.groupby(expenses["date"].dt.date)["category_expense"].sum().reset_index()
        daily.columns = ["date", "expense"]
        fig = px.line(
            daily, x="date", y="expense", markers=True,
            labels={"date": "Date", "expense": "Recorded expense (₹)"},
            title="Recorded Expense Over Time",
        )
        fig.update_traces(line=dict(color="#2F80ED", width=3), marker=dict(size=6))
        show_chart(style(fig), "2. Expense Trend Over Time",
                   "Daily totals include records with an available category_expense value.")
    else:
        show_empty("Graph 2: No expense values are available for these filters.")

# GRAPH 3: Expense distribution
row2_left, row2_right = st.columns(2, gap="large")
with row2_left:
    if not expenses.empty:
        agg = expenses.groupby("category")["category_expense"].sum()
        agg = agg[agg > 0].reset_index()
        if not agg.empty:
            fig = px.pie(agg, names="category", values="category_expense", hole=0.52,
                         color_discrete_sequence=CHART_COLORS, title="Expense Share by Category")
            fig.update_traces(textposition="inside", textinfo="percent")
            show_chart(style(fig), "3. Expense Distribution",
                       "Shows each category's percentage of positive recorded expenses.")
        else:
            show_empty("Graph 3: No positive category expense values are available.")
    else:
        show_empty("Graph 3: No expense values are available.")

# GRAPH 4: Price distribution
with row2_right:
    price_data = filtered.dropna(subset=["price"])
    if not price_data.empty:
        fig = px.histogram(price_data, x="price", nbins=30, marginal="box",
                           color_discrete_sequence=["#2F80ED"],
                           labels={"price": "Price (₹)"}, title="Distribution of Recorded Prices")
        show_chart(style(fig), "4. Price Distribution",
                   "Shows common price ranges and the shape of the price distribution.")
    else:
        show_empty("Graph 4: No valid price values are available.")

# GRAPH 5: Price outlier detection
row3_left, row3_right = st.columns(2, gap="large")
with row3_left:
    price_data = filtered.dropna(subset=["price", "category"])
    if not price_data.empty:
        fig = px.box(price_data, x="category", y="price", points="outliers",
                     color_discrete_sequence=["#56CCF2"],
                     labels={"category": "Category", "price": "Price (₹)"},
                     title="Price Distribution by Category")
        show_chart(style(fig), "5. Price Outlier Detection",
                   "Potential outliers need investigation; they are not automatically errors.")
    else:
        show_empty("Graph 5: No valid price and category values are available.")

# GRAPH 6: Monthly spending
with row3_right:
    if not expenses.empty:
        monthly = expenses.copy()
        monthly["month_date"] = monthly["date"].dt.to_period("M").astype(str)
        monthly = monthly.groupby("month_date", as_index=False)["category_expense"].sum()
        fig = px.bar(monthly, x="month_date", y="category_expense",
                     color_discrete_sequence=["#56CCF2"],
                     labels={"month_date": "Month", "category_expense": "Recorded expense (₹)"},
                     title="Monthly Recorded Expenses")
        show_chart(style(fig), "6. Monthly Spending Pattern",
                   "Compares monthly totals from records with available expense values.")
    else:
        show_empty("Graph 6: No expense values are available.")

# GRAPH 7: Data-source comparison
row4_left, row4_right = st.columns(2, gap="large")
with row4_left:
    if "data_source" in filtered.columns:
        source_stats = filtered.groupby("data_source", dropna=False).agg(
            record_count=("price", "size"), average_price=("price", "mean")
        ).reset_index()
        source_stats["data_source"] = source_stats["data_source"].fillna("Unknown").astype(str)
        fig = px.bar(source_stats, x="data_source", y="record_count",
                     color="data_source", color_discrete_sequence=CHART_COLORS,
                     labels={"data_source": "Data source", "record_count": "Records"},
                     title="Record Count by Data Source")
        show_chart(style(fig), "7. Data-source Comparison",
                   "Shows how many filtered records are attributed to each data source.")
    else:
        show_empty("Graph 7: The dataset does not contain a data_source column.")

# GRAPH 8: Month and weekday heatmap
with row4_right:
    if not expenses.empty:
        heat = expenses.copy()
        heat["month_name"] = heat["date"].dt.strftime("%b")
        heat["weekday"] = heat["date"].dt.day_name()
        pivot = heat.pivot_table(index="weekday", columns="month_name",
                                 values="category_expense", aggfunc="sum")
        weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        pivot = pivot.reindex(index=weekday_order,
                              columns=[m for m in month_order if m in pivot.columns])
        if not pivot.empty:
            fig = px.imshow(pivot, aspect="auto", color_continuous_scale="Blues",
                            labels={"x": "Month", "y": "Weekday", "color": "Expense (₹)"},
                            title="Weekday and Month Expense Heatmap")
            show_chart(style(fig), "8. Day-of-Week Spending Heatmap",
                       "Blank cells indicate no recorded expense value for that combination.")
        else:
            show_empty("Graph 8: Not enough weekday/month expense data is available.")
    else:
        show_empty("Graph 8: No expense values are available.")

# GRAPH 9: Price versus expense
row5_left, row5_right = st.columns(2, gap="large")
with row5_left:
    scatter_data = filtered.dropna(subset=["price", "category_expense"])
    if not scatter_data.empty:
        fig = px.scatter(scatter_data, x="price", y="category_expense", color="category",
                         hover_data=["date"], color_discrete_sequence=CHART_COLORS,
                         labels={"price": "Price (₹)", "category_expense": "Category expense (₹)",
                                 "category": "Category"},
                         title="Price versus Recorded Category Expense")
        show_chart(style(fig), "9. Price versus Category Expense",
                   "Explores the association between two recorded numerical fields.")
    else:
        show_empty("Graph 9: Not enough paired price and expense values are available.")

# GRAPH 10: Quarterly category comparison
with row5_right:
    if not expenses.empty and "quarter" in expenses.columns:
        quarter_data = expenses.groupby(["quarter", "category"], as_index=False)["category_expense"].sum()
        if not quarter_data.empty:
            fig = px.bar(quarter_data, x="quarter", y="category_expense", color="category",
                         barmode="stack", color_discrete_sequence=CHART_COLORS,
                         labels={"quarter": "Quarter", "category_expense": "Recorded expense (₹)",
                                 "category": "Category"},
                         title="Category Expenses by Quarter")
            show_chart(style(fig), "10. Quarterly Category Comparison",
                       "Compares category expense totals across the available quarters.")
        else:
            show_empty("Graph 10: No quarterly expense values are available.")
    else:
        show_empty("Graph 10: Quarter or category expense data is not available.")

# ---------------------------------------------------------
# DATA QUALITY AND DOWNLOAD
# ---------------------------------------------------------
st.markdown("---")
with st.expander("🔎 View data quality report"):
    quality = pd.DataFrame({
        "Missing values": filtered.isna().sum(),
        "Missing percentage": (filtered.isna().mean() * 100).round(2),
        "Unique values": filtered.nunique(),
    })
    st.dataframe(quality, use_container_width=True, height=360)
    st.write("Filtered rows:", f"{len(filtered):,}")
    if "date" in filtered and filtered["date"].notna().any():
        st.write(
            "Filtered date range:",
            filtered["date"].min().strftime("%d %b %Y"),
            "to",
            filtered["date"].max().strftime("%d %b %Y"),
        )
    empty_columns = filtered.columns[filtered.isna().all()].tolist()
    st.write("Completely empty columns:", empty_columns if empty_columns else "None")

csv_data = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download Filtered Dataset",
    data=csv_data,
    file_name="filtered_fused_dataset.csv",
    mime="text/csv",
)
st.caption("Dashboard charts and summaries use the current filter selections.")
