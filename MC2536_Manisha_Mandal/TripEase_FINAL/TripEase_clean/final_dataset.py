import pandas as pd

# ============================================================
# 1. LOAD FUSED + GEOAPIFY DATASET
# ============================================================

input_path = "data/fused_dataset_geoapify.csv"

print("\n========== LOADING DATA ==========")

df = pd.read_csv(input_path, encoding="cp1252")

print("Input shape:", df.shape)


# ============================================================
# 2. CREATE STANDARDIZED COLUMNS
# ============================================================

print("\n========== CREATING STANDARDIZED COLUMNS ==========")

# Destination
df["destination"] = df["City"].fillna("").astype(str).str.strip()

# Country
df["country"] = "India"

# Currency
df["currency"] = "INR"

# Item type
df["item_type"] = "Attraction"

# IDs
df["destination_id"] = [
    f"D{i:04d}" for i in range(1, len(df) + 1)
]

df["item_id"] = [
    f"I{i:04d}" for i in range(1, len(df) + 1)
]

# Name
df["name"] = df["Name"].fillna("").astype(str).str.strip()


# ============================================================
# 3. CATEGORY
# ============================================================

df["category"] = df["interest"]

# If interest is missing, use Significance
df["category"] = df["category"].fillna(
    df["Significance"]
)

# Final fallback
df["category"] = df["category"].fillna("Tourist Attraction")


# ============================================================
# 4. SUBCATEGORY
# ============================================================

df["subcategory"] = (
    df["Type"]
    .fillna("Attraction")
    .astype(str)
    .str.strip()
)

# ============================================================
# 5. RATING
# ============================================================

df["rating"] = df["google_rating_2"]

# Use Dataset 1 rating if Dataset 2 rating is missing
df["rating"] = df["rating"].fillna(
    df["Google review rating"]
)

# Final fallback
df["rating"] = df["rating"].fillna(0)


# ============================================================
# 6. PRICE
# ============================================================

df["price_per_person"] = df["price_fare_2"]

# Use Dataset 1 entrance fee if Dataset 2 price is missing
df["price_per_person"] = df["price_per_person"].fillna(
    df["Entrance Fee in INR"]
)

# Final fallback
df["price_per_person"] = df["price_per_person"].fillna(0)


# ============================================================
# 7. PRICE UNIT
# ============================================================

df["price_unit"] = "INR_per_person"


# ============================================================
# 8. AVERAGE DURATION
# ============================================================

df["avg_duration_hours"] = pd.to_numeric(
    df["time needed to visit in hrs"],
    errors="coerce"
)

df["avg_duration_hours"] = df["avg_duration_hours"].fillna(0)


# ============================================================
# 9. TAGS
# ============================================================

def create_tags(row):

    tags = []

    if pd.notna(row.get("interest")):
        tags.append(str(row["interest"]))

    if pd.notna(row.get("Type")):
        tags.append(str(row["Type"]))

    if pd.notna(row.get("Significance")):
        tags.append(str(row["Significance"]))

    if pd.notna(row.get("Best Time to visit")):
        tags.append(str(row["Best Time to visit"]))

    if str(row.get("DSLR Allowed", "")).lower() == "yes":
        tags.append("Photography")

    return ", ".join(tags)


df["tags"] = df.apply(create_tags, axis=1)


# ============================================================
# 10. ADDRESS
# ============================================================

df["address"] = (
    df["City"].fillna("").astype(str)
    + ", "
    + df["State"].fillna("").astype(str)
    + ", India"
)


# ============================================================
# 11. SOURCE
# ============================================================

df["source"] = "Dataset 1 + Dataset 2 + Geoapify"


# ============================================================
# 12. CLEAN COORDINATES
# ============================================================

print("\n========== COORDINATE CHECK ==========")

df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
df["lon"] = pd.to_numeric(df["lon"], errors="coerce")

missing_before = df["lat"].isna().sum()

print("Records with missing coordinates:", missing_before)


# ============================================================
# 13. KNOWN LOCATION FIX
# ============================================================

print("\n========== KNOWN LOCATION FIX ==========")

# Sanaghagara Waterfall
mask = (
    df["name"].str.contains(
        "Sanaghagara Waterfall",
        case=False,
        na=False
    )
    &
    df["destination"].str.contains(
        "Kendujhar",
        case=False,
        na=False
    )
)

if mask.any():

    df.loc[mask, "lat"] = 21.632894
    df.loc[mask, "lon"] = 85.556919

    print("Sanaghagara Waterfall coordinates updated.")
    print("Latitude: 21.632894")
    print("Longitude: 85.556919")

else:

    print("Sanaghagara Waterfall record not found.")


# ============================================================
# 14. CHECK COORDINATES AGAIN
# ============================================================

print("\n========== COORDINATE CHECK AFTER FIX ==========")

missing_coordinates = df[
    df["lat"].isna() | df["lon"].isna()
]

print(
    "Records with missing coordinates:",
    len(missing_coordinates)
)

if len(missing_coordinates) > 0:

    print("\nPlaces with missing coordinates:")

    print(
        missing_coordinates[
            ["destination", "name", "lat", "lon"]
        ].to_string(index=False)
    )

else:

    print("All places have coordinates!")


# ============================================================
# 15. SELECT FINAL COLUMNS
# ============================================================

final_columns = [
    "destination_id",
    "destination",
    "country",
    "currency",
    "lat",
    "lon",
    "item_type",
    "item_id",
    "name",
    "category",
    "subcategory",
    "rating",
    "price_per_person",
    "price_unit",
    "avg_duration_hours",
    "tags",
    "address",
    "source"
]

final_df = df[final_columns].copy()


# ============================================================
# 16. FINAL NULL CHECK
# ============================================================

print("\n========== NULL VALUE CHECK ==========")

null_summary = final_df.isnull().sum()

print(null_summary)


# ============================================================
# 17. HANDLE ANY REMAINING NULL VALUES
# ============================================================

# Text columns
text_columns = [
    "destination",
    "country",
    "currency",
    "item_type",
    "name",
    "category",
    "subcategory",
    "price_unit",
    "tags",
    "address",
    "source"
]

for column in text_columns:
    final_df[column] = final_df[column].fillna("Unknown")


# Numeric columns
numeric_columns = [
    "rating",
    "price_per_person",
    "avg_duration_hours"
]

for column in numeric_columns:
    final_df[column] = pd.to_numeric(
        final_df[column],
        errors="coerce"
    ).fillna(0)


# ============================================================
# 18. FINAL COORDINATE CHECK
# ============================================================

coordinate_missing = final_df[
    final_df["lat"].isna() | final_df["lon"].isna()
]

print("\n========== FINAL COORDINATE CHECK ==========")

print(
    "Places still missing coordinates:",
    len(coordinate_missing)
)

if len(coordinate_missing) > 0:

    print(
        coordinate_missing[
            ["destination", "name", "lat", "lon"]
        ].to_string(index=False)
    )

else:

    print("All coordinates are present!")


# ============================================================
# 19. FINAL NULL SUMMARY
# ============================================================

print("\n========== FINAL NULL SUMMARY ==========")

final_nulls = final_df.isnull().sum()

print(final_nulls)

total_nulls = final_nulls.sum()

print("\nTotal NULL values:", total_nulls)


# ============================================================
# 20. DISPLAY FINAL DATASET
# ============================================================

print("\n========== FINAL DATASET ==========")

print("Rows:", len(final_df))
print("Columns:", len(final_df.columns))

print("\nFinal columns:")
print(final_df.columns.tolist())

print("\nFirst 5 records:")

print(
    final_df.head().to_string(index=False)
)


# ============================================================
# 21. SAVE FINAL DATASET
# ============================================================

output_path = "data/final_dataset.csv"

final_df.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\n========== SAVED ==========")

print("Final dataset:")
print(output_path)

print("\n========== DONE ==========")