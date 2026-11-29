import os
import re
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(
    page_title="BookMuse 2.0 | DSAA Dashboard", page_icon="📚", layout="wide"
)

# ---------------- PROJECT PATHS ----------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")

FUSED_PATH = os.path.join(DATASET_DIR, "final_fused_dataset.csv")
PREPARED_PATH = os.path.join(DATASET_DIR, "Task2_Prepared_Dataset.csv")

# ---------------- BOOKMUSE COLOUR THEME ----------------

COLORS = {
    "indigo": "#35216E",
    "violet": "#7954C7",
    "lavender": "#A98AE5",
    "teal": "#20A6A6",
    "blue": "#5489C7",
    "coral": "#E87991",
    "amber": "#F0A34A",
    "mint": "#65B99A",
    "ink": "#28213B",
}

PALETTE = [
    COLORS["violet"],
    COLORS["teal"],
    COLORS["coral"],
    COLORS["amber"],
    COLORS["blue"],
    COLORS["mint"],
    COLORS["lavender"],
]


# ---------------- PAGE DESIGN ----------------


def apply_style():

    st.markdown(
        """
    <style>

    .stApp {
        background: #F7F5FC;
        color: #28213B;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 1.2rem;
        padding-bottom: 2rem;
    }

    [data-testid="stSidebar"] {
        background: #EEE9FA;
        border-right: 1px solid #E2D9F2;
    }

    .bm-hero {
        background: linear-gradient(
            115deg,
            #211B50,
            #49309B 58%,
            #7652C7
        );
        color: white;
        border-radius: 18px;
        padding: 25px 30px;
        margin-bottom: 20px;
        box-shadow: 0 8px 24px rgba(45,30,100,.16);
    }

    .bm-hero h1 {
        color: white;
        font-size: 29px;
        margin: 0 0 5px;
    }

    .bm-hero p {
        color: #E9E1FF;
        margin: 0;
        font-size: 14px;
    }

    .bm-kpi {
        background: white;
        border: 1px solid #E8E1F7;
        border-top: 3px solid var(--accent);
        border-radius: 14px;
        padding: 15px 17px;
        min-height: 100px;
        box-shadow: 0 4px 14px rgba(40,25,90,.055);
    }

    .bm-label {
        color: #756D87;
        font-size: 12px;
        margin-bottom: 7px;
    }

    .bm-value {
        color: #35216E;
        font-size: 25px;
        font-weight: 700;
    }

    .bm-note {
        color: #8A8299;
        font-size: 11px;
        margin-top: 5px;
    }

    h1, h2, h3 {
        color: #35216E;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #E8E1F7;
        border-radius: 13px;
        padding: 12px 15px;
    }

    div[data-testid="stMetricValue"] {
        color: #35216E;
    }

    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #6B42C2;
        border-bottom-color: #8B55D5;
    }

    </style>
    """,
        unsafe_allow_html=True,
    )


# ---------------- DATA LOADING ----------------


@st.cache_data
def read_csv(path):
    return pd.read_csv(path, low_memory=False)


@st.cache_data
def load_data():

    fused = read_csv(FUSED_PATH) if os.path.exists(FUSED_PATH) else None

    prepared = read_csv(PREPARED_PATH) if os.path.exists(PREPARED_PATH) else None

    return fused, prepared


def clean_data(df):

    if df is None:
        return None

    df = df.copy()

    numeric_columns = [
        "average_rating",
        "num_pages",
        "ratings_count",
        "published_year",
        "first_publish_year",
        "download_count",
        "source_count",
    ]

    for col in numeric_columns:
        if col in df:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "api_data_available" in df:
        df["api_data_available"] = (
            df["api_data_available"]
            .astype(str)
            .str.lower()
            .str.strip()
            .map(
                {
                    "true": True,
                    "1": True,
                    "yes": True,
                    "false": False,
                    "0": False,
                    "no": False,
                }
            )
        )

    return df


def split_values(value):

    if pd.isna(value):
        return []

    return [x.strip() for x in re.split(r"[;,|]", str(value)) if x.strip()]


# ---------------- CHART FORMATTING ----------------


def format_chart(fig, height=320, legend=False):

    fig.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=25, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="white",
        font=dict(family="Arial", color=COLORS["ink"], size=12),
        showlegend=legend,
        hoverlabel=dict(bgcolor="#2D2450", font_color="white"),
    )

    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#E8E3F0")

    fig.update_yaxes(gridcolor="#EEEAF5", zeroline=False)

    return fig


# ---------------- KPI CARDS ----------------


def show_kpis(df, fused):

    total = len(df)

    titles = df["title"].nunique() if "title" in df else total

    rating = df["average_rating"].mean() if "average_rating" in df else float("nan")

    pages = df["num_pages"].mean() if "num_pages" in df else float("nan")

    api_count = (
        int(fused["api_data_available"].eq(True).sum())
        if fused is not None and "api_data_available" in fused
        else 0
    )

    api_percent = (
        api_count / len(fused) * 100 if fused is not None and len(fused) else 0
    )

    cards = [
        ("Total Records", f"{total:,}", "Books in selected view", COLORS["violet"]),
        ("Unique Titles", f"{titles:,}", "Distinct book titles", COLORS["teal"]),
        (
            "Average Rating",
            f"{rating:.2f}/5" if pd.notna(rating) else "N/A",
            "Mean book rating",
            COLORS["amber"],
        ),
        (
            "Average Pages",
            f"{pages:.0f}" if pd.notna(pages) else "N/A",
            "Mean page count",
            COLORS["coral"],
        ),
        (
            "API Enriched",
            f"{api_percent:.1f}%",
            f"{api_count:,} records",
            COLORS["blue"],
        ),
    ]

    cols = st.columns(5)

    for col, card in zip(cols, cards):
        label, value, note, accent = card

        with col:
            st.markdown(
                f"""
            <div class="bm-kpi" style="--accent:{accent}">
                <div class="bm-label">{label}</div>
                <div class="bm-value">{value}</div>
                <div class="bm-note">{note}</div>
            </div>
            """,
                unsafe_allow_html=True,
            )


# ---------------- SIDEBAR FILTERS ----------------


def apply_filters(df):

    result = df.copy()

    st.sidebar.markdown("## 🎛️ Dashboard Filters")

    if "published_year" in result:
        years = result["published_year"].dropna()
        years = years[(years >= 0) & (years <= 2026)]

        if not years.empty and years.min() < years.max():
            low = int(years.min())
            high = int(years.max())

            selected = st.sidebar.slider("Publication Year", low, high, (low, high))

            result = result[
                result["published_year"].between(*selected)
                | result["published_year"].isna()
            ]

    if "categories" in result:
        categories = sorted(
            {
                item
                for value in result["categories"].dropna()
                for item in split_values(value)
            }
        )

        if categories:
            selected = st.sidebar.multiselect("Book Categories", categories)

            if selected:
                pattern = "|".join(re.escape(x) for x in selected)

                result = result[
                    result["categories"]
                    .fillna("")
                    .str.contains(pattern, case=False, regex=True)
                ]

    if "rating_category" in result:
        options = sorted(result["rating_category"].dropna().astype(str).unique())

        selected = st.sidebar.multiselect("Rating Group", options)

        if selected:
            result = result[result["rating_category"].astype(str).isin(selected)]

    if "api_data_available" in result:
        choice = st.sidebar.selectbox(
            "API Enrichment", ["All Records", "API Available", "API Not Available"]
        )

        if choice == "API Available":
            result = result[result["api_data_available"].eq(True)]

        elif choice == "API Not Available":
            result = result[result["api_data_available"].eq(False)]

    st.sidebar.divider()

    st.sidebar.caption(f"Showing {len(result):,} records")

    return result


# ---------------- CATEGORY DISTRIBUTION ----------------


def category_counts(df, limit=8):

    values = []

    if "categories" in df:
        for value in df["categories"].dropna():
            values.extend(split_values(value))

    return pd.Series(values).value_counts().head(limit)


# ---------------- OVERVIEW TAB ----------------


def show_overview(df, fused):

    st.markdown("## 📚 Book Collection Overview")

    left, right = st.columns(2, gap="large")

    categories = category_counts(df, 7)

    with left:
        st.markdown("#### 🧩 Category Distribution")

        if not categories.empty:
            fig = px.pie(
                names=categories.index,
                values=categories.values,
                hole=0.58,
                color_discrete_sequence=PALETTE,
            )

            fig.update_traces(
                textinfo="percent",
                hovertemplate="<b>%{label}</b><br>%{value:,} books<br>%{percent}<extra></extra>",
            )

            st.plotly_chart(
                format_chart(fig, 320, True),
                use_container_width=True,
                config={"displayModeBar": False},
            )

        else:
            st.info("Category information unavailable.")

    with right:
        st.markdown("#### ⭐ Rating Distribution")

        if "average_rating" in df:
            ratings = df["average_rating"].dropna()

            if not ratings.empty:
                fig = px.histogram(
                    ratings, nbins=20, color_discrete_sequence=[COLORS["coral"]]
                )

                fig.update_layout(
                    xaxis_title="Average Rating", yaxis_title="Number of Books"
                )

                st.plotly_chart(
                    format_chart(fig, 320),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )

    st.divider()

    st.markdown("#### 📅 Publication Timeline")

    if "published_year" in df:
        years = df["published_year"].dropna()
        years = years[(years >= 0) & (years <= 2026)]

        if not years.empty:
            trend = (
                years.astype(int)
                .value_counts()
                .sort_index()
                .rename_axis("Year")
                .reset_index(name="Books")
            )

            fig = px.area(
                trend, x="Year", y="Books", color_discrete_sequence=[COLORS["teal"]]
            )

            fig.update_traces(line=dict(width=2.5), fillcolor="rgba(32,166,166,.18)")

            st.plotly_chart(
                format_chart(fig, 290),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    if fused is not None and "api_data_available" in fused:
        st.divider()

        st.markdown("#### 🔗 API Enrichment Snapshot")

        status = (
            fused["api_data_available"]
            .map({True: "Available", False: "Not Available"})
            .fillna("Unknown")
            .value_counts()
        )

        fig = px.pie(
            names=status.index,
            values=status.values,
            hole=0.62,
            color_discrete_sequence=[COLORS["teal"], COLORS["coral"], COLORS["amber"]],
        )

        fig.update_traces(textinfo="percent+label")

        st.plotly_chart(
            format_chart(fig, 270),
            use_container_width=True,
            config={"displayModeBar": False},
        )


# ---------------- RATINGS TAB ----------------


def show_ratings(df):

    st.markdown("## ⭐ Ratings & Trends")

    if "average_rating" not in df:
        st.info("Rating column unavailable.")
        return

    ratings = df["average_rating"].dropna()

    if ratings.empty:
        st.info("No rating values available.")
        return

    a, b, c = st.columns(3)

    a.metric("Mean Rating", f"{ratings.mean():.2f}/5")
    b.metric("Median Rating", f"{ratings.median():.2f}/5")
    c.metric("Standard Deviation", f"{ratings.std():.2f}")

    left, right = st.columns(2, gap="large")

    with left:
        st.markdown("#### Rating Histogram")

        fig = px.histogram(
            ratings, nbins=24, color_discrete_sequence=[COLORS["violet"]]
        )

        fig.update_layout(xaxis_title="Average Rating", yaxis_title="Book Records")

        st.plotly_chart(
            format_chart(fig, 320),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    with right:
        st.markdown("#### Rating Group Composition")

        if "rating_category" in df:
            groups = df["rating_category"].dropna().astype(str).value_counts()

            fig = px.pie(
                names=groups.index,
                values=groups.values,
                hole=0.55,
                color_discrete_sequence=[
                    COLORS["teal"],
                    COLORS["amber"],
                    COLORS["coral"],
                    COLORS["blue"],
                ],
            )

            fig.update_traces(textinfo="percent+label")

            st.plotly_chart(
                format_chart(fig, 320),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    if "ratings_count" in df:
        st.markdown("#### Rating vs Number of User Ratings")

        points = df[["average_rating", "ratings_count"]].dropna()

        points = points[points["ratings_count"] >= 0]

        if len(points) > 1:
            fig = px.scatter(
                points,
                x="ratings_count",
                y="average_rating",
                opacity=0.5,
                color="average_rating",
                color_continuous_scale=["#E87991", "#F0A34A", "#20A6A6", "#7954C7"],
            )

            fig.update_layout(
                xaxis_title="Number of User Ratings", yaxis_title="Average Rating"
            )

            fig.update_traces(marker=dict(size=7))

            st.plotly_chart(
                format_chart(fig, 350),
                use_container_width=True,
                config={"displayModeBar": False},
            )


# ---------------- AUTHOR TAB ----------------


def show_authors(df):

    st.markdown("## ✍️ Author Analysis")

    if "authors" not in df:
        st.info("Author information unavailable.")
        return

    names = []

    for value in df["authors"].dropna():
        names.extend(split_values(value))

    if not names:
        st.info("No author records found.")
        return

    counts = pd.Series(names).value_counts().head(12).sort_values()

    st.markdown("#### Top Authors by Book Records")

    fig = px.bar(
        x=counts.values,
        y=counts.index,
        orientation="h",
        color=counts.values,
        color_continuous_scale=["#A98AE5", "#7954C7", "#35216E"],
    )

    fig.update_layout(
        xaxis_title="Book Records", yaxis_title="Author", coloraxis_showscale=False
    )

    st.plotly_chart(
        format_chart(fig, 410),
        use_container_width=True,
        config={"displayModeBar": False},
    )

    if "average_rating" in df:
        temp = df[["authors", "average_rating"]].dropna().copy()

        temp["Author"] = temp["authors"].apply(
            lambda x: split_values(x)[0] if split_values(x) else None
        )

        avg = (
            temp.dropna(subset=["Author"])
            .groupby("Author")["average_rating"]
            .agg(["mean", "count"])
        )

        avg = avg[avg["count"] >= 2].sort_values("mean").tail(10)

        if not avg.empty:
            st.markdown("#### Highest Average-Rated Authors")

            fig = px.bar(
                avg,
                x="mean",
                y=avg.index,
                orientation="h",
                color="mean",
                color_continuous_scale=["#F0A34A", "#E87991", "#7954C7"],
            )

            fig.update_layout(
                xaxis_title="Average Rating",
                yaxis_title="Author",
                xaxis_range=[0, 5],
                coloraxis_showscale=False,
            )

            st.plotly_chart(
                format_chart(fig, 350),
                use_container_width=True,
                config={"displayModeBar": False},
            )


# ---------------- API FUSION TAB ----------------


def show_api_fusion(df):

    st.markdown("## 🔗 API Data Fusion")

    if df is None:
        st.warning("Final fused dataset could not be loaded.")
        return

    if "api_data_available" in df:
        available = int(df["api_data_available"].eq(True).sum())
        unavailable = int(df["api_data_available"].eq(False).sum())
        unknown = len(df) - available - unavailable

        a, b, c = st.columns(3)

        a.metric("API Enriched", f"{available:,}")
        b.metric("Not Enriched", f"{unavailable:,}")
        c.metric("Unknown", f"{unknown:,}")

        status = (
            df["api_data_available"]
            .map({True: "Available", False: "Not Available"})
            .fillna("Unknown")
            .value_counts()
        )

        left, right = st.columns(2, gap="large")

        with left:
            st.markdown("#### API Availability")

            fig = px.pie(
                names=status.index,
                values=status.values,
                hole=0.6,
                color_discrete_sequence=[
                    COLORS["teal"],
                    COLORS["coral"],
                    COLORS["amber"],
                ],
            )

            fig.update_traces(textinfo="percent+label")

            st.plotly_chart(
                format_chart(fig, 320),
                use_container_width=True,
                config={"displayModeBar": False},
            )

        with right:
            st.markdown("#### Records by Source Count")

            if "source_count" in df:
                source = df["source_count"].dropna().value_counts().sort_index()

                if not source.empty:
                    source_df = source.rename_axis("Sources").reset_index(
                        name="Records"
                    )

                    fig = px.bar(
                        source_df,
                        x="Sources",
                        y="Records",
                        color="Sources",
                        color_continuous_scale=["#A98AE5", "#20A6A6", "#F0A34A"],
                    )

                    fig.update_layout(coloraxis_showscale=False)

                    st.plotly_chart(
                        format_chart(fig, 320),
                        use_container_width=True,
                        config={"displayModeBar": False},
                    )

    source_cols = [col for col in df.columns if col.endswith("_source")]

    if source_cols:
        st.markdown("#### Source Field Coverage")

        rows = [
            {"Source Field": col, "Available": int(df[col].notna().sum())}
            for col in source_cols
        ]

        source_df = pd.DataFrame(rows).sort_values("Available").tail(12)

        fig = px.bar(
            source_df,
            x="Available",
            y="Source Field",
            orientation="h",
            color="Available",
            color_continuous_scale=["#A98AE5", "#5489C7", "#20A6A6"],
        )

        fig.update_layout(coloraxis_showscale=False)

        st.plotly_chart(
            format_chart(fig, 380),
            use_container_width=True,
            config={"displayModeBar": False},
        )


# ---------------- DATA EXPLORER TAB ----------------


def show_explorer(df):

    st.markdown("## 🔍 Dataset Explorer")

    query = st.text_input(
        "Search by Title or Author", placeholder="Type a book title or author name..."
    )

    result = df.copy()

    if query.strip():
        mask = pd.Series(False, index=result.index)

        for col in ["title", "authors"]:
            if col in result:
                mask |= (
                    result[col]
                    .fillna("")
                    .astype(str)
                    .str.contains(query, case=False, regex=False)
                )

        result = result[mask]

    st.caption(f"{len(result):,} matching records")

    st.dataframe(result.head(300), use_container_width=True, hide_index=True)

    if len(result) > 300:
        st.caption("Preview limited to the first 300 records.")

    st.download_button(
        "⬇️ Download Filtered Dataset",
        result.to_csv(index=False).encode("utf-8"),
        "BookMuse_Filtered_Dataset.csv",
        "text/csv",
    )


# ---------------- DATASET DETAILS TAB ----------------


def show_dataset_details(df):

    st.markdown("## 📋 Dataset Details")

    missing_total = int(df.isna().sum().sum())

    completeness = (
        100 * (1 - missing_total / (len(df) * len(df.columns)))
        if len(df) and len(df.columns)
        else 0
    )

    a, b, c, d = st.columns(4)

    a.metric("Rows", f"{len(df):,}")
    b.metric("Columns", f"{len(df.columns):,}")
    c.metric("Duplicate Rows", f"{int(df.duplicated().sum()):,}")
    d.metric("Cell Completeness", f"{completeness:.1f}%")

    left, right = st.columns(2, gap="large")

    with left:
        st.markdown("#### Column Data Types")

        dtype = pd.DataFrame(
            {
                "Column": df.columns,
                "Data Type": df.dtypes.astype(str).values,
                "Missing": df.isna().sum().values,
            }
        )

        st.dataframe(dtype, use_container_width=True, hide_index=True, height=340)

    with right:
        st.markdown("#### Missing Values by Column")

        missing = df.isna().sum().sort_values(ascending=False)

        missing = missing[missing > 0].head(15).sort_values()

        if not missing.empty:
            mdf = missing.rename_axis("Column").reset_index(name="Missing Values")

            fig = px.bar(
                mdf,
                x="Missing Values",
                y="Column",
                orientation="h",
                color="Missing Values",
                color_continuous_scale=["#F0A34A", "#E87991", "#7954C7"],
            )

            fig.update_layout(coloraxis_showscale=False)

            st.plotly_chart(
                format_chart(fig, 340),
                use_container_width=True,
                config={"displayModeBar": False},
            )

        else:
            st.success("No missing values found.")

    st.divider()

    st.markdown("#### Missing Value Pattern")

    cols = df.isna().sum().sort_values(ascending=False)

    cols = cols[cols > 0].head(18).index.tolist()

    if cols:
        sample = df[cols].head(100).isna().astype(int)

        fig = px.imshow(
            sample.T,
            aspect="auto",
            color_continuous_scale=["#F4F0FC", "#35216E"],
            labels={"x": "Sample Record", "y": "Dataset Column", "color": "Missing"},
        )

        fig.update_layout(coloraxis_showscale=False)

        st.plotly_chart(
            format_chart(fig, 330),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    numeric = df.select_dtypes(include="number")

    if len(numeric.columns) >= 2:
        st.markdown("#### Numerical Feature Correlation")

        corr = numeric.corr(numeric_only=True)

        fig = px.imshow(
            corr,
            text_auto=".2f",
            aspect="auto",
            zmin=-1,
            zmax=1,
            color_continuous_scale=["#E87991", "#F7F5FC", "#35216E"],
        )

        st.plotly_chart(
            format_chart(fig, 430),
            use_container_width=True,
            config={"displayModeBar": False},
        )


# ---------------- MAIN DASHBOARD ----------------


def main():

    apply_style()

    st.markdown(
        """
    <div class="bm-hero">
        <h1>📚 BookMuse 2.0 — DSAA Dashboard</h1>
        <p>
            Explore the book collection through data analytics,
            rating patterns and API data fusion.
        </p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    fused, prepared = load_data()

    if fused is None and prepared is None:
        st.error("Dataset files not found.")

        st.code(
            "BookMuse_DSAA/dataset/final_fused_dataset.csv\n"
            "BookMuse_DSAA/dataset/Task2_Prepared_Dataset.csv"
        )

        return

    fused = clean_data(fused)
    prepared = clean_data(prepared)

    main_df = prepared if prepared is not None else fused

    st.caption(
        "Active Dataset: "
        + ("Task2 Prepared Dataset" if prepared is not None else "Final Fused Dataset")
    )

    filtered_df = apply_filters(main_df)

    show_kpis(filtered_df, fused)

    st.divider()

    overview_tab, ratings_tab, authors_tab, api_tab, explorer_tab, details_tab = (
        st.tabs(
            [
                "📊 Overview",
                "⭐ Ratings & Trends",
                "✍️ Authors",
                "🔗 API Fusion",
                "🔍 Data Explorer",
                "📋 Dataset Details",
            ]
        )
    )

    with overview_tab:
        show_overview(filtered_df, fused)

    with ratings_tab:
        show_ratings(filtered_df)

    with authors_tab:
        show_authors(filtered_df)

    with api_tab:
        show_api_fusion(fused)

    with explorer_tab:
        show_explorer(filtered_df)

    with details_tab:
        show_dataset_details(filtered_df)

    st.divider()

    st.markdown(
        "<div style='text-align:center;color:#756D87;font-size:12px'>"
        "📚 BookMuse 2.0 | DSAA Project | MCA"
        "</div>",
        unsafe_allow_html=True,
    )


main()
