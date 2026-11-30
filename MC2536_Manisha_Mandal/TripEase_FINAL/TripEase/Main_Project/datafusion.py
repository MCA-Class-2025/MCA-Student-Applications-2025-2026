import pandas as pd
import re
from difflib import SequenceMatcher


# ============================================================
# 1. FILE PATHS
# ============================================================

dataset1_path = "data/Top Indian Places to Visit.csv"
dataset2_path = "data/places.csv"

fused_output_path = "data/fused_dataset.csv"
unmatched_output_path = "data/unmatched_places.csv"


# ============================================================
# 2. LOAD DATASETS
# ============================================================

print("\n========== LOADING DATASETS ==========")

df1 = pd.read_csv(
    dataset1_path,
    encoding="cp1252"
)

df2 = pd.read_csv(
    dataset2_path,
    encoding="cp1252"
)

print("Dataset 1 shape:", df1.shape)
print("Dataset 2 shape:", df2.shape)


# ============================================================
# 3. DISPLAY ORIGINAL COLUMNS
# ============================================================

print("\n========== DATASET 1 COLUMNS ==========")
print(df1.columns.tolist())

print("\n========== DATASET 2 COLUMNS ==========")
print(df2.columns.tolist())


# ============================================================
# 4. STANDARDIZE DATASET 2 COLUMN NAMES
# ============================================================

df2 = df2.rename(columns={
    "state": "State_dataset2",
    "city": "City_dataset2",
    "popular_destination": "Name_dataset2",
    "latitude": "lat",
    "longitude": "lon",
    "interest": "interest",
    "google_rating": "google_rating_2",
    "price_fare": "price_fare_2"
})


# ============================================================
# 5. CLEAN TEXT
# ============================================================

def clean_text(value):
    """
    Converts text into a normalized form so that:
    
    India's Gate
    India Gate
    INDIA GATE
    
    can be compared more reliably.
    """

    if pd.isna(value):
        return ""

    value = str(value)

    # Fix common encoding problem
    value = value.replace("Ã©", "é")
    value = value.replace("Ã¼", "ü")
    value = value.replace("Ã¶", "ö")
    value = value.replace("Ã", "")

    # Lowercase
    value = value.lower()

    # Replace & with and
    value = value.replace("&", "and")

    # Remove apostrophes
    value = value.replace("'", "")
    value = value.replace("’", "")

    # Remove punctuation
    value = re.sub(r"[^a-z0-9\s]", " ", value)

    # Remove extra spaces
    value = re.sub(r"\s+", " ", value)

    return value.strip()


# ============================================================
# 6. CREATE NORMALIZED MATCHING COLUMNS
# ============================================================

print("\n========== CLEANING DATA ==========")

df1["State_match"] = df1["State"].apply(clean_text)
df1["City_match"] = df1["City"].apply(clean_text)
df1["Name_match"] = df1["Name"].apply(clean_text)

df2["State_match"] = df2["State_dataset2"].apply(clean_text)
df2["City_match"] = df2["City_dataset2"].apply(clean_text)
df2["Name_match"] = df2["Name_dataset2"].apply(clean_text)


# ============================================================
# 7. REMOVE DUPLICATES FROM DATASET 2
# ============================================================

print("\n========== DATASET 2 DUPLICATES ==========")

before_duplicates = len(df2)

df2 = df2.drop_duplicates(
    subset=[
        "State_match",
        "City_match",
        "Name_match",
        "lat",
        "lon"
    ]
)

after_duplicates = len(df2)

print("Before:", before_duplicates)
print("After:", after_duplicates)
print("Removed:", before_duplicates - after_duplicates)


# ============================================================
# 8. PREPARE DATASET 2 LOOKUP
# ============================================================

dataset2_lookup = {}

for index, row in df2.iterrows():

    key = (
        row["State_match"],
        row["City_match"],
        row["Name_match"]
    )

    dataset2_lookup[key] = row


# ============================================================
# 9. EXACT / NORMALIZED MATCHING
# ============================================================

print("\n========== EXACT MATCHING ==========")

matched_rows = []
unmatched_rows = []

exact_match_count = 0

for index, row in df1.iterrows():

    key = (
        row["State_match"],
        row["City_match"],
        row["Name_match"]
    )

    if key in dataset2_lookup:

        matched_rows.append(
            dataset2_lookup[key]
        )

        exact_match_count += 1

    else:

        unmatched_rows.append(
            index
        )


print(
    "Records matched after normalization:",
    exact_match_count
)

print(
    "Records still unmatched:",
    len(unmatched_rows)
)


# ============================================================
# 10. FUZZY MATCHING FUNCTION
# ============================================================

def similarity(a, b):

    return SequenceMatcher(
        None,
        a,
        b
    ).ratio() * 100


# ============================================================
# 11. SAFE FUZZY MATCHING
# ============================================================

print("\n========== FUZZY MATCHING ==========")

fuzzy_matches = {}

FUZZY_THRESHOLD = 88

for index in unmatched_rows:

    row = df1.loc[index]

    best_score = 0
    best_match = None

    for _, candidate in df2.iterrows():

        # ----------------------------------------------------
        # State MUST match
        # ----------------------------------------------------

        if row["State_match"] != candidate["State_match"]:
            continue

        # ----------------------------------------------------
        # City MUST match
        # ----------------------------------------------------

        if row["City_match"] != candidate["City_match"]:
            continue

        # ----------------------------------------------------
        # Calculate name similarity
        # ----------------------------------------------------

        score = similarity(
            row["Name_match"],
            candidate["Name_match"]
        )

        if score > best_score:

            best_score = score
            best_match = candidate

    # --------------------------------------------------------
    # Accept only HIGH confidence matches
    # --------------------------------------------------------

    if best_match is not None and best_score >= FUZZY_THRESHOLD:

        fuzzy_matches[index] = best_match

        print(
            f"Matched: {row['Name']} "
            f"-> {best_match['Name_dataset2']} "
            f"(score={best_score:.2f})"
        )


# ============================================================
# 12. FINAL MATCHING STATISTICS
# ============================================================

fuzzy_match_count = len(fuzzy_matches)

total_matched = (
    exact_match_count +
    fuzzy_match_count
)

total_unmatched = (
    len(df1) -
    total_matched
)

match_percentage = (
    total_matched /
    len(df1)
) * 100


print("\n========== FINAL MATCHING RESULT ==========")

print(
    "Total Dataset 1 records:",
    len(df1)
)

print(
    "Exact/normalized matches:",
    exact_match_count
)

print(
    "Additional fuzzy matches:",
    fuzzy_match_count
)

print(
    "Final matched records:",
    total_matched
)

print(
    "Final unmatched records:",
    total_unmatched
)

print(
    "Final match percentage:",
    round(match_percentage, 2),
    "%"
)


# ============================================================
# 13. CREATE FUSED DATASET
# ============================================================

print("\n========== CREATING FUSED DATASET ==========")

fused_rows = []

for index, row in df1.iterrows():

    # --------------------------------------------------------
    # Start with Dataset 1 data
    # --------------------------------------------------------

    fused_row = row.copy()

    key = (
        row["State_match"],
        row["City_match"],
        row["Name_match"]
    )

    # --------------------------------------------------------
    # Exact match
    # --------------------------------------------------------

    if key in dataset2_lookup:

        match = dataset2_lookup[key]

        fused_row["lat"] = match["lat"]
        fused_row["lon"] = match["lon"]
        fused_row["interest"] = match["interest"]
        fused_row["google_rating_2"] = match["google_rating_2"]
        fused_row["price_fare_2"] = match["price_fare_2"]

    # --------------------------------------------------------
    # Fuzzy match
    # --------------------------------------------------------

    elif index in fuzzy_matches:

        match = fuzzy_matches[index]

        fused_row["lat"] = match["lat"]
        fused_row["lon"] = match["lon"]
        fused_row["interest"] = match["interest"]
        fused_row["google_rating_2"] = match["google_rating_2"]
        fused_row["price_fare_2"] = match["price_fare_2"]

    # --------------------------------------------------------
    # No match
    # --------------------------------------------------------

    else:

        fused_row["lat"] = pd.NA
        fused_row["lon"] = pd.NA
        fused_row["interest"] = pd.NA
        fused_row["google_rating_2"] = pd.NA
        fused_row["price_fare_2"] = pd.NA

    fused_rows.append(fused_row)


# ============================================================
# 14. CONVERT TO DATAFRAME
# ============================================================

merged = pd.DataFrame(
    fused_rows
)


# ============================================================
# 15. REMOVE INTERNAL MATCHING COLUMNS
# ============================================================

merged = merged.drop(
    columns=[
        "State_match",
        "City_match",
        "Name_match"
    ],
    errors="ignore"
)


# ============================================================
# 16. REMOVE UNNECESSARY DATASET 2 NAME COLUMNS
# ============================================================

merged = merged.drop(
    columns=[
        "State_dataset2",
        "City_dataset2",
        "Name_dataset2"
    ],
    errors="ignore"
)


# ============================================================
# 17. REMOVE EXACT DUPLICATE ROWS
# ============================================================

merged = merged.drop_duplicates()


# ============================================================
# 18. DISPLAY FUSED DATASET
# ============================================================

print("\n========== FUSED DATASET ==========")

print(
    "Final shape:",
    merged.shape
)

print("\nFinal columns:")

print(
    merged.columns.tolist()
)

print("\nFirst 5 records:")

print(
    merged[
        [
            "State",
            "City",
            "Name",
            "lat",
            "lon",
            "interest",
            "google_rating_2",
            "price_fare_2"
        ]
    ].head().to_string(index=False)
)


# ============================================================
# 19. CREATE UNMATCHED DATASET
# ============================================================

unmatched_df = merged[
    merged["lat"].isna()
].copy()


# ============================================================
# 20. SAVE UNMATCHED PLACES
# ============================================================

unmatched_df[
    [
        "Zone",
        "State",
        "City",
        "Name",
        "Type",
        "Significance"
    ]
].to_csv(
    unmatched_output_path,
    index=False
)


# ============================================================
# 21. SAVE FUSED DATASET
# ============================================================

merged.to_csv(
    fused_output_path,
    index=False
)


# ============================================================
# 22. FINAL SUMMARY
# ============================================================

print("\n========== FINAL SUMMARY ==========")

print(
    "Total Dataset 1 records:",
    len(df1)
)

print(
    "Matched records:",
    total_matched
)

print(
    "Unmatched records:",
    total_unmatched
)

print(
    "Match percentage:",
    round(match_percentage, 2),
    "%"
)

print(
    "\nFused dataset saved successfully:"
)

print(
    fused_output_path
)

print(
    "\nUnmatched places saved successfully:"
)

print(
    unmatched_output_path
)

print(
    "\n========== DONE =========="
)