import os
import re
import pandas as pd
import streamlit as st
import plotly.express as px

# ---------------- PATHS ----------------
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "dataset")
FUSED = os.path.join(DATA, "final_fused_dataset.csv")
PREPARED = os.path.join(DATA, "Task2_Prepared_Dataset.csv")

COLORS = ["#6C4AB6", "#E58BAA", "#58A99B", "#E5B65D", "#7197CC", "#A78BFA"]


@st.cache_data
def load_csv(path):
    return pd.read_csv(path, low_memory=False)


def clean(df):
    if df is None:
        return None
    df = df.copy()

    for c in [
        "average_rating",
        "num_pages",
        "ratings_count",
        "published_year",
        "source_count",
    ]:
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce")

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

    if "rating_category" not in df and "average_rating" in df:
        df["rating_category"] = pd.cut(
            df["average_rating"],
            [-0.001, 2, 3, 4, 5.001],
            labels=["Low", "Fair", "Good", "High"],
            include_lowest=True,
        ).astype("object")

    return df


def split_values(value):
    if pd.isna(value):
        return []
    return [x.strip() for x in re.split(r"[;,|]", str(value)) if x.strip()]


def chart_style(fig, height=310, legend=False):
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=25, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="white",
        font=dict(family="Arial", color="#29243B", size=11),
        showlegend=legend,
        legend=dict(orientation="h", y=-0.2),
        hoverlabel=dict(bgcolor="#29234F", font_color="white"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#EEEAF2", zeroline=False)
    return fig


# ---------------- DESIGN ----------------
def apply_style():
    st.markdown(
        """
    <style>
    .bm-hero {
        background: linear-gradient(115deg,#29234F,#514080 58%,#7563A4);
        color:white;
        padding:24px 28px;
        border-radius:17px;
        margin-bottom:20px;
        box-shadow:0 7px 22px rgba(41,35,79,.13);
    }
    .bm-hero h2 {color:white!important;margin:0 0 5px;font-size:1.65rem}
    .bm-hero p {color:#EAE4F4!important;margin:0;font-size:.91rem}
    div[data-testid="stMetric"] {
        background:white;
        border:1px solid #E8E2EC;
        border-radius:13px;
        padding:12px 15px;
        box-shadow:0 3px 12px rgba(41,35,79,.05);
    }
    div[data-testid="stMetricLabel"] {color:#777184}
    div[data-testid="stMetricValue"] {color:#35265F;font-weight:650}
    </style>
    """,
        unsafe_allow_html=True,
    )


# ---------------- FILTERS ----------------
def apply_filters(df):
    result = df.copy()

    st.sidebar.markdown("### 🎛️ Dashboard Filters")
    st.sidebar.caption("Explore the collection using filters.")

    if "published_year" in result:
        years = result["published_year"].dropna()
        if not years.empty and int(years.min()) < int(years.max()):
            selected = st.sidebar.slider(
                "Publication year",
                int(years.min()),
                int(years.max()),
                (int(years.min()), int(years.max())),
                key="bm_year",
            )
            result = result[
                result["published_year"].between(*selected)
                | result["published_year"].isna()
            ]

    if "categories" in result:
        options = sorted(
            {x for value in result["categories"].dropna() for x in split_values(value)}
        )
        if options:
            selected = st.sidebar.multiselect(
                "Book categories", options, key="bm_categories"
            )
            if selected:
                result = result[
                    result["categories"].apply(
                        lambda v: (
                            bool(set(split_values(v)).intersection(selected))
                            if pd.notna(v)
                            else False
                        )
                    )
                ]

    if "rating_category" in result:
        options = sorted(result["rating_category"].dropna().astype(str).unique())
        if options:
            selected = st.sidebar.multiselect(
                "Rating category", options, key="bm_rating"
            )
            if selected:
                result = result[result["rating_category"].astype(str).isin(selected)]

    if "api_data_available" in result:
        choice = st.sidebar.selectbox(
            "API enrichment",
            ["All records", "Available", "Not available"],
            key="bm_api",
        )
        if choice == "Available":
            result = result[result["api_data_available"] == True]
        elif choice == "Not available":
            result = result[result["api_data_available"] == False]

    st.sidebar.divider()
    st.sidebar.caption(f"Showing {len(result):,} records")
    return result


# ---------------- KPI CARDS ----------------
def show_kpis(df, fused):
    avg = df["average_rating"].mean() if "average_rating" in df else float("nan")
    pages = df["num_pages"].mean() if "num_pages" in df else float("nan")

    api_count = 0
    api_pct = 0
    if fused is not None and "api_data_available" in fused:
        api_count = int(fused["api_data_available"].eq(True).sum())
        api_pct = api_count / len(fused) * 100 if len(fused) else 0

    st.markdown("### 📌 Collection at a glance")
    cols = st.columns(5)
    cols[0].metric("Book records", f"{len(df):,}")
    cols[1].metric(
        "Unique titles", f"{df['title'].nunique():,}" if "title" in df else "N/A"
    )
    cols[2].metric("Average rating", f"{avg:.2f}/5" if pd.notna(avg) else "N/A")
    cols[3].metric("Average pages", f"{pages:,.0f}" if pd.notna(pages) else "N/A")
    cols[4].metric("API enriched", f"{api_pct:.1f}%")
    st.caption(f"{api_count:,} API-enriched records in the fused dataset.")


# ---------------- CHART 1: DONUT ----------------
def rating_donut(df):
    st.markdown("**⭐ Rating Categories**")

    if "rating_category" not in df:
        st.info("Rating category data unavailable.")
        return

    counts = df["rating_category"].dropna().astype(str).value_counts()
    if counts.empty:
        st.info("No rating records available.")
        return

    fig = px.pie(
        names=counts.index,
        values=counts.values,
        hole=0.68,
        color_discrete_sequence=["#E58BAA", "#E5B65D", "#58A99B", "#6C4AB6"],
    )
    fig.update_traces(textinfo="percent", textposition="inside")
    fig.add_annotation(
        text=f"{counts.sum():,}<br><sup>rated books</sup>",
        x=0.5,
        y=0.5,
        showarrow=False,
    )
    st.plotly_chart(chart_style(fig, 300, True), use_container_width=True)


# ---------------- CHART 2: BUBBLE ----------------
def rating_bubble(df):
    st.markdown("**🫧 Rating, Reader Interest & Page Count**")

    required = {"average_rating", "ratings_count", "num_pages"}
    if not required.issubset(df.columns):
        st.info("Required columns are unavailable.")
        return

    data = df.dropna(subset=list(required)).copy()
    data = data[(data["num_pages"] > 0) & (data["ratings_count"] >= 0)]

    if data.empty:
        st.info("No complete records available.")
        return

    data["Bubble size"] = data["ratings_count"].clip(lower=1)

    fig = px.scatter(
        data,
        x="num_pages",
        y="average_rating",
        size="Bubble size",
        size_max=25,
        color="average_rating",
        color_continuous_scale=["#E58BAA", "#A78BFA", "#514080"],
        hover_name="title" if "title" in data else None,
        hover_data=[
            c for c in ["authors", "ratings_count", "published_year"] if c in data
        ],
        opacity=0.68,
    )
    fig.update_yaxes(range=[0, 5.1], title="Average rating")
    fig.update_xaxes(title="Number of pages")
    st.plotly_chart(chart_style(fig, 330), use_container_width=True)


# ---------------- CHART 3: AREA ----------------
def publication_area(df):
    st.markdown("**📅 Publication Trends by Decade**")

    if "published_year" not in df:
        st.info("Publication year unavailable.")
        return

    years = df["published_year"].dropna()
    if years.empty:
        st.info("Publication year unavailable.")
        return

    counts = (years // 10 * 10).astype(int).value_counts().sort_index()
    data = pd.DataFrame(
        {"Decade": [f"{x}s" for x in counts.index], "Books": counts.values}
    )

    fig = px.area(
        data, x="Decade", y="Books", markers=True, color_discrete_sequence=["#6C4AB6"]
    )
    fig.update_traces(
        line=dict(width=2.5),
        fillcolor="rgba(108,74,182,.17)",
        marker=dict(size=6, color="#E58BAA"),
    )
    st.plotly_chart(chart_style(fig, 300), use_container_width=True)


# ---------------- CHART 4: TREEMAP ----------------


def category_treemap(df):
    st.markdown("**🏆 Top Book Categories**")

    if "categories" not in df:
        st.info("Category data unavailable.")
        return

    values = [x for v in df["categories"].dropna() for x in split_values(v)]

    counts = (
        pd.Series(values).value_counts().head(12) if values else pd.Series(dtype=int)
    )

    if counts.empty:
        st.info("No category records available.")
        return

    data = pd.DataFrame({"Category": counts.index, "Records": counts.values})

    fig = px.treemap(
        data,
        path=["Category"],
        values="Records",
        color="Records",
        color_continuous_scale=["#EEE8F6", "#C7B7E8", "#8D78B8"],
    )

    fig.update_traces(
        texttemplate="<b>%{label}</b><br>%{value:,} books",
        textfont=dict(size=13, color="#35265F"),
        marker=dict(line=dict(color="white", width=3)),
        hovertemplate=("<b>%{label}</b><br>Book records: %{value:,}<extra></extra>"),
    )

    fig.update_layout(
        coloraxis_showscale=False,
        uniformtext=dict(minsize=10, mode="hide"),
    )

    st.plotly_chart(chart_style(fig, 420), use_container_width=True)


# ---------------- CHART 5: HORIZONTAL BAR ----------------
def author_chart(df):
    st.markdown("**✍️ Top 10 Authors by Book Records**")

    if "authors" not in df:
        st.info("Author data unavailable.")
        return

    values = [x for v in df["authors"].dropna() for x in split_values(v)]
    counts = (
        pd.Series(values).value_counts().head(10).sort_values()
        if values
        else pd.Series(dtype=int)
    )

    if counts.empty:
        st.info("No author records available.")
        return

    data = pd.DataFrame({"Author": counts.index, "Book records": counts.values})

    fig = px.bar(
        data,
        x="Book records",
        y="Author",
        orientation="h",
        text="Book records",
        color="Book records",
        color_continuous_scale=["#E8DFF3", "#8D73C5", "#514080"],
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(coloraxis_showscale=False)
    st.plotly_chart(chart_style(fig, 370), use_container_width=True)


# ---------------- CHART 6: HEATMAP ----------------


def rating_heatmap(df):
    st.markdown("**🌡️ Rating vs Publication Period**")

    required = {"published_year", "average_rating"}

    if not required.issubset(df.columns):
        st.info("Required columns unavailable.")
        return

    data = df.dropna(subset=["published_year", "average_rating"]).copy()

    if data.empty:
        st.info("No complete records available.")
        return

    data = data[data["average_rating"].between(0, 5)]

    start = (data["published_year"] // 20 * 20).astype(int)

    data["Period"] = start.astype(str) + "–" + (start + 19).astype(str)

    data["Rating band"] = pd.cut(
        data["average_rating"],
        [-0.001, 1, 2, 3, 4, 5.001],
        labels=["0–1", "1–2", "2–3", "3–4", "4–5"],
        include_lowest=True,
    )

    pivot = (
        data.pivot_table(
            index="Rating band",
            columns="Period",
            values="title" if "title" in data else "average_rating",
            aggfunc="count",
            observed=False,
        )
        .fillna(0)
        .astype(int)
    )

    pivot = pivot.reindex(["0–1", "1–2", "2–3", "3–4", "4–5"])

    if pivot.shape[1] > 12:
        pivot = pivot.iloc[:, -12:]

    fig = px.imshow(
        pivot,
        text_auto=True,
        aspect="auto",
        color_continuous_scale=["#F5F0F8", "#C4B5FD", "#514080"],
        labels={
            "x": "Publication period",
            "y": "Rating band",
            "color": "Book records",
        },
    )

    fig.update_traces(
        textfont=dict(size=11, color="#29243B"),
        hovertemplate=("Period: %{x}<br>Rating: %{y}<br>Records: %{z}<extra></extra>"),
    )

    fig.update_layout(
        coloraxis_colorbar=dict(title="Records"),
    )

    st.plotly_chart(chart_style(fig, 350), use_container_width=True)


# ---------------- CHART 7: API DONUT + BAR ----------------


def api_chart(df):
    st.markdown("### 🔗 API Data Fusion Insights")

    if df is None or "api_data_available" not in df.columns:
        st.info("API data unavailable.")
        return

    total = len(df)
    available = int(df["api_data_available"].eq(True).sum())
    unavailable = int(df["api_data_available"].eq(False).sum())
    unknown = total - available - unavailable

    rate = available / total * 100 if total else 0

    # -------- TOP METRICS --------
    c1, c2, c3 = st.columns(3)

    c1.metric("Total Book Records", f"{total:,}")
    c2.metric("API-Enriched Books", f"{available:,}")
    c3.metric("Enrichment Rate", f"{rate:.2f}%")

    st.divider()

    left, right = st.columns([0.9, 1.3], gap="large")

    # -------- LEFT: ENRICHMENT OVERVIEW --------
    with left:
        st.markdown("#### API Enrichment Overview")

        fig = px.pie(
            names=["Enriched", "Not enriched"],
            values=[available, unavailable],
            hole=0.72,
            color=["Enriched", "Not enriched"],
            color_discrete_map={
                "Enriched": "#299D89",
                "Not enriched": "#E6E0EE",
            },
        )

        fig.update_traces(
            textinfo="percent",
            textposition="outside",
            marker=dict(line=dict(color="white", width=3)),
            hovertemplate=(
                "%{label}<br>Books: %{value:,}<br>%{percent}<extra></extra>"
            ),
        )

        fig.add_annotation(
            text=(f"<b>{available:,}</b><br><sup>Enriched books</sup>"),
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=17, color="#35265F"),
        )

        fig.update_layout(
            height=330,
            showlegend=True,
            legend=dict(orientation="h", y=-0.10),
            margin=dict(l=35, r=35, t=25, b=30),
        )

        st.plotly_chart(fig, use_container_width=True)

        st.progress(rate / 100)

        st.caption(
            f"{available:,} enriched · "
            f"{unavailable:,} not enriched · "
            f"{unknown:,} unknown"
        )

    # -------- RIGHT: DISTRIBUTION AMONG ENRICHED BOOKS --------
    with right:
        st.markdown("#### Successful APIs per Enriched Book")

        if "source_count" not in df.columns:
            st.info("Source count information unavailable.")
        else:
            source_data = pd.to_numeric(df["source_count"], errors="coerce")

            source_data = source_data[source_data > 0]

            if source_data.empty:
                st.info("No enriched source records found.")
            else:
                distribution = (
                    source_data.value_counts()
                    .sort_index()
                    .rename_axis("API Sources")
                    .reset_index(name="Books")
                )

                distribution["API Sources"] = (
                    distribution["API Sources"].astype(int).astype(str) + " APIs"
                )

                fig = px.bar(
                    distribution,
                    x="API Sources",
                    y="Books",
                    text="Books",
                    color="API Sources",
                    color_discrete_sequence=[
                        "#B9A6DD",
                        "#8065B5",
                        "#514080",
                        "#299D89",
                        "#E5B65D",
                    ],
                )

                fig.update_traces(
                    texttemplate="%{text}",
                    textposition="outside",
                    cliponaxis=False,
                    marker_line_width=0,
                )

                fig.update_layout(
                    height=330,
                    showlegend=False,
                    yaxis_title="Number of books",
                    xaxis_title="Successful API contributions",
                    yaxis=dict(
                        rangemode="tozero",
                        dtick=5,
                    ),
                    margin=dict(l=20, r=25, t=35, b=20),
                )

                st.plotly_chart(fig, use_container_width=True)

                st.caption(
                    f"Distribution based on {len(source_data):,} "
                    "API-enriched book records only."
                )

    st.divider()

    st.caption(
        "API enrichment is based on source_count. "
        "Only records with at least one successful API contribution "
        "are included in the source distribution."
    )


# ---------------- CHART 8: SCATTER ----------------
def pages_rating_scatter(df):
    st.markdown("**📖 Page Count vs Average Rating**")

    if not {"num_pages", "average_rating"}.issubset(df.columns):
        st.info("Required columns unavailable.")
        return

    data = df.dropna(subset=["num_pages", "average_rating"])
    data = data[(data["num_pages"] > 0) & (data["num_pages"] < 2500)]

    if data.empty:
        st.info("No complete records available.")
        return

    fig = px.scatter(
        data,
        x="num_pages",
        y="average_rating",
        color="rating_category" if "rating_category" in data else None,
        color_discrete_sequence=COLORS,
        hover_name="title" if "title" in data else None,
        opacity=0.62,
    )
    fig.update_yaxes(range=[0, 5.1])
    st.plotly_chart(
        chart_style(fig, 330, "rating_category" in data), use_container_width=True
    )


# ---------------- DATA EXPLORER ----------------
def data_explorer(df):
    st.markdown("### 🔎 Search and Inspect Records")
    query = st.text_input("Search by title or author")

    data = df.copy()
    if query.strip():
        mask = pd.Series(False, index=data.index)
        for col in ["title", "authors"]:
            if col in data:
                mask |= (
                    data[col]
                    .fillna("")
                    .astype(str)
                    .str.contains(query, case=False, regex=False)
                )
        data = data[mask]

    st.caption(f"{len(data):,} matching records")
    st.dataframe(data.head(300), use_container_width=True, hide_index=True)
    st.download_button(
        "⬇️ Download filtered dataset",
        data=data.to_csv(index=False).encode("utf-8"),
        file_name="BookMuse_filtered_dataset.csv",
        mime="text/csv",
    )


# ---------------- DATASET DETAILS ----------------
def dataset_details(df):
    st.markdown("### 📋 Dataset Details")
    left, right = st.columns(2)

    with left:
        details = pd.DataFrame(
            {
                "Property": ["Rows", "Columns", "Duplicate rows", "Missing cells"],
                "Value": [
                    len(df),
                    len(df.columns),
                    int(df.duplicated().sum()),
                    int(df.isna().sum().sum()),
                ],
            }
        )
        st.dataframe(details, use_container_width=True, hide_index=True)

    with right:
        types = pd.DataFrame(
            {
                "Column": df.columns,
                "Data type": df.dtypes.astype(str).values,
                "Missing values": df.isna().sum().values,
            }
        )
        st.dataframe(types, use_container_width=True, hide_index=True, height=300)


# ---------------- MAIN DASHBOARD ----------------
def show_dsaa_dashboard():
    apply_style()

    st.markdown(
        """
    <div class="bm-hero">
      <h2>📚 BookMuse Analytics</h2>
      <p>Explore your book collection through data science, reading patterns and API fusion insights.</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    fused = clean(load_csv(FUSED)) if os.path.exists(FUSED) else None
    prepared = clean(load_csv(PREPARED)) if os.path.exists(PREPARED) else None

    if fused is None and prepared is None:
        st.error(
            "Dataset files not found. Expected files inside BookMuse_DSAA/dataset/"
        )
        return

    main_df = prepared if prepared is not None else fused
    st.caption(
        "Active dataset: "
        + ("Task2 Prepared Dataset" if prepared is not None else "Final Fused Dataset")
    )

    filtered = apply_filters(main_df)
    show_kpis(filtered, fused)
    st.divider()

    tabs = st.tabs(
        [
            "📚 Overview",
            "⭐ Ratings & Trends",
            "✍️ Authors",
            "🔗 API Fusion",
            "🔎 Data Explorer",
            "📋 Dataset Details",
        ]
    )

    with tabs[0]:
        st.markdown("### 📚 Book Collection Overview")
        a, b = st.columns(2, gap="large")
        with a:
            rating_donut(filtered)
        with b:
            publication_area(filtered)
        category_treemap(filtered)

    with tabs[1]:
        st.markdown("### ⭐ Ratings & Book Relationships")
        a, b = st.columns(2, gap="large")
        with a:
            rating_bubble(filtered)
        with b:
            pages_rating_scatter(filtered)
        rating_heatmap(filtered)

    with tabs[2]:
        st.markdown("### ✍️ Author Insights")
        author_chart(filtered)

    with tabs[3]:
        api_chart(fused)

    with tabs[4]:
        data_explorer(filtered)

    with tabs[5]:
        dataset_details(filtered)

    st.divider()
    st.markdown(
        "<center style='color:#898398'>BookMuse 2.0 · DSAA Project · MCA</center>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    st.set_page_config(page_title="BookMuse Analytics", page_icon="📚", layout="wide")
    show_dsaa_dashboard()
