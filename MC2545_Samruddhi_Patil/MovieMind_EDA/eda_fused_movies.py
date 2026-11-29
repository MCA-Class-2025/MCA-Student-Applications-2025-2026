import pandas as pd
import matplotlib.pyplot as plt


# ==========================================
# Load Fused Dataset
# ==========================================

df = pd.read_csv(
    "data/fused_movies.csv",
    encoding="latin1"
)


# ==========================================
# Convert Numeric Columns
# ==========================================

numeric_columns = [
    "vote_average",
    "popularity",
    "runtime",
    "tmdb_rating",
    "prices"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )


# ==========================================
# Main Heading
# ==========================================

print("=" * 60)
print("MOVIEMIND AI - FUSED DATASET EDA")
print("=" * 60)


# ==========================================
# 1. Dataset Overview
# ==========================================

print("\nDATASET OVERVIEW")
print("-" * 60)

print("Number of rows    :", df.shape[0])
print("Number of columns :", df.shape[1])


# ==========================================
# 2. Column Names
# ==========================================

print("\nCOLUMNS")
print("-" * 60)

for i, column in enumerate(df.columns, start=1):
    print(f"{i}. {column}")


# ==========================================
# 3. Data Types
# ==========================================

print("\nDATA TYPES")
print("-" * 60)

print(df.dtypes)


# ==========================================
# 4. First 5 Records
# ==========================================

print("\nFIRST 5 RECORDS")
print("-" * 60)

print(df.head())


# ==========================================
# 5. Rating Analysis
# ==========================================

print("\n" + "=" * 60)
print("RATING ANALYSIS")
print("=" * 60)

print("\nRating Statistics:")

print(
    df["vote_average"].describe()
)


print("\nAverage Movie Rating:")

print(
    round(
        df["vote_average"].mean(),
        2
    )
)


print("\nTop 10 Rated Movies:")

top_rated = (
    df[
        ["title", "vote_average"]
    ]
    .dropna()
    .sort_values(
        "vote_average",
        ascending=False
    )
    .head(10)
)

print(
    top_rated.to_string(
        index=False
    )
)


# ==========================================
# 6. Genre Analysis
# ==========================================

print("\n" + "=" * 60)
print("GENRE ANALYSIS")
print("=" * 60)

genres = (
    df["genres_clean"]
    .dropna()
    .astype(str)
    .str.split(",")
    .explode()
    .str.strip()
)

genre_counts = genres.value_counts()


print("\nTop 10 Genres:")

print(
    genre_counts.head(10)
)


# ==========================================
# 7. Release Year Analysis
# ==========================================

print("\n" + "=" * 60)
print("RELEASE YEAR ANALYSIS")
print("=" * 60)

df["release_date"] = pd.to_datetime(
    df["release_date"],
    errors="coerce"
)

df["release_year"] = (
    df["release_date"].dt.year
)


year_counts = (
    df["release_year"]
    .value_counts()
    .sort_index()
)


print("\nMovies by Release Year:")

print(
    year_counts.tail(20)
)


# ==========================================
# 8. Runtime Analysis
# ==========================================

print("\n" + "=" * 60)
print("RUNTIME ANALYSIS")
print("=" * 60)

print("\nRuntime Statistics:")

print(
    df["runtime"].describe()
)


print("\nAverage Runtime:")

print(
    round(
        df["runtime"].mean(),
        2
    ),
    "minutes"
)


# ==========================================
# 9. Popularity Analysis
# ==========================================

print("\n" + "=" * 60)
print("POPULARITY ANALYSIS")
print("=" * 60)

print("\nPopularity Statistics:")

print(
    df["popularity"].describe()
)


top_popular = (
    df[
        ["title", "popularity"]
    ]
    .dropna()
    .sort_values(
        "popularity",
        ascending=False
    )
    .head(10)
)


print("\nTop 10 Popular Movies:")

print(
    top_popular.to_string(
        index=False
    )
)


# ==========================================
# 10. API Contribution Analysis
# ==========================================

print("\n" + "=" * 60)
print("API CONTRIBUTION ANALYSIS")
print("=" * 60)


tmdb_count = (
    df["tmdb_id"]
    .notna()
    .sum()
)


youtube_count = (
    df["video_id"]
    .notna()
    .sum()
)


watchmode_count = (
    df["watchmode_id"]
    .notna()
    .sum()
)


total_movies = len(df)


tmdb_percentage = (
    tmdb_count / total_movies
) * 100


youtube_percentage = (
    youtube_count / total_movies
) * 100


watchmode_percentage = (
    watchmode_count / total_movies
) * 100


print(
    "\nTMDB data available      :",
    tmdb_count,
    f"({tmdb_percentage:.2f}%)"
)


print(
    "YouTube data available   :",
    youtube_count,
    f"({youtube_percentage:.2f}%)"
)


print(
    "Watchmode data available :",
    watchmode_count,
    f"({watchmode_percentage:.2f}%)"
)


# ==========================================
# 11. Missing Value Analysis
# ==========================================

print("\n" + "=" * 60)
print("MISSING VALUE ANALYSIS")
print("=" * 60)


missing = df.isnull().sum()

missing_percentage = (
    missing / len(df) * 100
)


missing_table = pd.DataFrame({
    "Missing Count": missing,
    "Missing Percentage": (
        missing_percentage.round(2)
    )
})


print(
    missing_table[
        missing_table["Missing Count"] > 0
    ]
    .sort_values(
        "Missing Count",
        ascending=False
    )
)


# ==========================================
# 12. Rating Distribution Chart
# ==========================================

plt.figure(figsize=(8, 5))

df["vote_average"].dropna().plot(
    kind="hist",
    bins=20
)

plt.title(
    "Movie Rating Distribution"
)

plt.xlabel(
    "Movie Rating"
)

plt.ylabel(
    "Number of Movies"
)

plt.tight_layout()

plt.savefig(
    "data/rating_distribution.png",
    dpi=300
)

plt.show()


# ==========================================
# 13. Top 10 Genres Chart
# ==========================================

plt.figure(figsize=(10, 6))

genre_counts.head(10).sort_values().plot(
    kind="barh"
)

plt.title(
    "Top 10 Movie Genres"
)

plt.xlabel(
    "Number of Movies"
)

plt.ylabel(
    "Genre"
)

plt.tight_layout()

plt.savefig(
    "data/top_genres.png",
    dpi=300
)

plt.show()


# ==========================================
# 14. Release Year Chart
# ==========================================

plt.figure(figsize=(12, 6))

year_counts.plot(
    kind="line"
)

plt.title(
    "Movies by Release Year"
)

plt.xlabel(
    "Release Year"
)

plt.ylabel(
    "Number of Movies"
)

plt.tight_layout()

plt.savefig(
    "data/release_year_distribution.png",
    dpi=300
)

plt.show()


# ==========================================
# 15. API Contribution Chart
# ==========================================

api_names = [
    "TMDB",
    "YouTube",
    "Watchmode"
]

api_counts = [
    tmdb_count,
    youtube_count,
    watchmode_count
]


plt.figure(figsize=(8, 5))

plt.bar(
    api_names,
    api_counts
)

plt.title(
    "API Contribution to Fused Dataset"
)

plt.xlabel(
    "API"
)

plt.ylabel(
    "Movies with Available Data"
)

plt.tight_layout()

plt.savefig(
    "data/api_contribution.png",
    dpi=300
)

plt.show()


# ==========================================
# 16. Runtime Distribution Chart
# ==========================================

plt.figure(figsize=(8, 5))

df["runtime"].dropna().plot(
    kind="hist",
    bins=20
)

plt.title(
    "Movie Runtime Distribution"
)

plt.xlabel(
    "Runtime (Minutes)"
)

plt.ylabel(
    "Number of Movies"
)

plt.tight_layout()

plt.savefig(
    "data/runtime_distribution.png",
    dpi=300
)

plt.show()


# ==========================================
# 17. Final EDA Summary
# ==========================================

print("\n" + "=" * 60)
print("EDA COMPLETE")
print("=" * 60)

print(
    "\nDataset:",
    df.shape[0],
    "rows ×",
    df.shape[1],
    "columns"
)

print(
    "\nCharts created:"
)

print(
    "1. data/rating_distribution.png"
)

print(
    "2. data/top_genres.png"
)

print(
    "3. data/release_year_distribution.png"
)

print(
    "4. data/api_contribution.png"
)

print(
    "5. data/runtime_distribution.png"
)

print("\nEDA completed successfully!")
print("=" * 60)