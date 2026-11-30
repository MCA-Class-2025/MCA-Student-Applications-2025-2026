
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


@st.cache_data
def load_data():
    fused_path = DATA_DIR / "fused_weather_dataset.csv"
    original_path = DATA_DIR / "final_dataset.csv"

    if fused_path.exists():
        return pd.read_csv(fused_path)
    elif original_path.exists():
        return pd.read_csv(original_path)
    return pd.DataFrame()


def show_analytics():

    st.title("📊 TripEase Analytics Dashboard")
    st.write("Interactive analysis of tourist attractions and weather data.")

    df = load_data()

    if df.empty:
        st.error("Dataset not found in the data folder.")
        return

    # Identify numeric columns
    numeric_columns = [
        "Google review rating",
        "Entrance Fee in INR",
        "time needed to visit in hrs",
        "Temperature",
        "temperature",
        "temp"
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # City filter
    filtered = df.copy()

    if "City" in df.columns:
        st.sidebar.subheader("Analytics Filters")

        cities = sorted(df["City"].dropna().astype(str).unique())

        selected_cities = st.sidebar.multiselect(
            "Select Cities",
            cities
        )

        if selected_cities:
            filtered = filtered[
                filtered["City"].astype(str).isin(selected_cities)
            ]

    # Overview
    st.subheader("Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Attractions", len(filtered))

    if "City" in filtered.columns:
        col2.metric("Total Cities", filtered["City"].nunique())

    if "Google review rating" in filtered.columns:
        avg = filtered["Google review rating"].mean()
        col3.metric(
            "Average Rating",
            round(avg, 2) if pd.notna(avg) else "N/A"
        )

    st.divider()

    # 1 Rating distribution
    rating_col = "Google review rating"

    if rating_col in filtered.columns:
        st.subheader("1. Google Rating Distribution")

        fig = px.histogram(
            filtered,
            x=rating_col,
            nbins=20,
            title="Distribution of Attraction Ratings"
        )

        st.plotly_chart(fig, use_container_width=True)

    # 2 Entrance fee distribution
    fee_col = "Entrance Fee in INR"

    if fee_col in filtered.columns:
        st.subheader("2. Entrance Fee Distribution")

        fig = px.histogram(
            filtered,
            x=fee_col,
            nbins=25,
            title="Distribution of Entrance Fees"
        )

        st.plotly_chart(fig, use_container_width=True)

        # 3 Boxplot
        st.subheader("3. Entrance Fee Boxplot")

        fig = px.box(
            filtered,
            y=fee_col,
            title="Entrance Fee Outlier Analysis"
        )

        st.plotly_chart(fig, use_container_width=True)

    # 4 Fee vs rating
    if fee_col in filtered.columns and rating_col in filtered.columns:
        st.subheader("4. Entrance Fee vs Rating")

        fig = px.scatter(
            filtered,
            x=fee_col,
            y=rating_col,
            hover_data=["City"] if "City" in filtered.columns else None,
            title="Entrance Fee vs Google Rating"
        )

        st.plotly_chart(fig, use_container_width=True)

    # 5 Duration vs rating
    duration_col = "time needed to visit in hrs"

    if duration_col in filtered.columns and rating_col in filtered.columns:
        st.subheader("5. Duration vs Rating")

        fig = px.scatter(
            filtered,
            x=duration_col,
            y=rating_col,
            hover_data=["City"] if "City" in filtered.columns else None,
            title="Visit Duration vs Google Rating"
        )

        st.plotly_chart(fig, use_container_width=True)

    # Weather charts
    weather_col = next(
        (
            col for col in ["Temperature", "temperature", "temp"]
            if col in filtered.columns
        ),
        None
    )

    if weather_col:
        st.subheader("6. Weather Temperature Distribution")

        fig = px.histogram(
            filtered,
            x=weather_col,
            nbins=20,
            title="Weather Temperature Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        if rating_col in filtered.columns:
            st.subheader("7. Temperature vs Rating")

            fig = px.scatter(
                filtered,
                x=weather_col,
                y=rating_col,
                hover_data=["City"] if "City" in filtered.columns else None,
                title="Weather Temperature vs Attraction Rating"
            )

            st.plotly_chart(fig, use_container_width=True)

    # 8 Correlation heatmap
    st.subheader("8. Correlation Heatmap")

    numeric_df = filtered.select_dtypes(include="number")
    numeric_df = numeric_df.dropna(axis=1, how="all")

    if numeric_df.shape[1] >= 2:
        correlation = numeric_df.corr()

        fig = px.imshow(
            correlation,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title="Correlation Between Numeric Attributes"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough numeric columns for correlation analysis.")

    # Dataset table
    st.divider()

    st.subheader("Filtered Dataset")

    st.dataframe(filtered, use_container_width=True)

    st.download_button(
        "Download Filtered Dataset",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="tripease_filtered_analytics.csv",
        mime="text/csv"
    )
