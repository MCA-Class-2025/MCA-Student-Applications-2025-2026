import pandas as pd
import os


# ============================================================
# PATHS
# ============================================================

INPUT_FILE = "data/secondary_dataset/myntradataset/styles_clean.csv"

OUTPUT_FILE = "data/secondary_dataset/myntra_curated.csv"


# ============================================================
# LOAD DATASET
# ============================================================

print("Loading Myntra dataset...")

df = pd.read_csv(INPUT_FILE)

print("Original records:", len(df))


# ============================================================
# USEFUL FASHION CATEGORIES
# ============================================================

useful_categories = [

    # Tops
    "Shirts",
    "Tshirts",
    "Tops",
    "Kurtas",
    "Sweaters",
    "Sweatshirts",
    "Jackets",
    "Blazers",
    "Shrug",

    # Bottoms
    "Jeans",
    "Trousers",
    "Track Pants",
    "Shorts",
    "Skirts",
    "Leggings",
    "Capris",

    # Dresses
    "Dresses",
    "Jumpsuits",

    # Traditional
    "Kurtis",
    "Sarees",
    "Salwar",
    "Dupatta",
    "Lehenga Choli",

    # Footwear
    "Casual Shoes",
    "Sports Shoes",
    "Sneakers",
    "Flats",
    "Heels",
    "Sandals",
    "Boots",
    "Formal Shoes",
    "Flip Flops",

    # Accessories
    "Handbags",
    "Backpacks",
    "Clutches",
    "Belts",
    "Sunglasses",
    "Watches"
]


# ============================================================
# FILTER
# ============================================================

df = df[
    df["articleType"].isin(useful_categories)
].copy()


print(
    "After category filtering:",
    len(df)
)


# ============================================================
# REMOVE IRRELEVANT PRODUCTS
# ============================================================

remove_words = [

    "perfume",
    "fragrance",
    "body mist",
    "after shave",
    "shaving",
    "skin care",
    "skincare",
    "makeup",
    "lipstick",
    "nail",
    "foundation",
    "mascara",
    "face wash",
    "moisturizer",
    "cream",
    "lotion",
    "hair",
    "shampoo",
    "conditioner"
]


def is_irrelevant(name):

    if pd.isna(name):

        return False

    name = str(name).lower()

    for word in remove_words:

        if word in name:

            return True

    return False


df = df[
    ~df["productDisplayName"].apply(
        is_irrelevant
    )
].copy()


print(
    "After irrelevant-product filtering:",
    len(df)
)


# ============================================================
# REMOVE DUPLICATES
# ============================================================

df = df.drop_duplicates(
    subset=["id"]
)


# ============================================================
# HANDLE MISSING VALUES
# ============================================================

df["baseColour"] = df["baseColour"].fillna(
    "Unknown"
)

df["season"] = df["season"].fillna(
    "All Season"
)

df["usage"] = df["usage"].fillna(
    "Casual"
)

df["productDisplayName"] = (
    df["productDisplayName"]
    .fillna("Fashion Item")
)


# ============================================================
# CREATE RAG TEXT
# ============================================================

def create_text(row):

    return (
        f"Gender: {row['gender']}. "
        f"Category: {row['masterCategory']}. "
        f"Subcategory: {row['subCategory']}. "
        f"Article Type: {row['articleType']}. "
        f"Color: {row['baseColour']}. "
        f"Season: {row['season']}. "
        f"Usage: {row['usage']}. "
        f"Product: {row['productDisplayName']}."
    )


df["text"] = df.apply(
    create_text,
    axis=1
)


# ============================================================
# IMAGE PATH
# ============================================================

def create_image_path(image_id):

    return (
        "data/secondary_dataset/"
        "myntradataset/images/"
        f"{image_id}.jpg"
    )


df["image_path"] = df["id"].apply(
    create_image_path
)


# ============================================================
# SELECT FINAL COLUMNS
# ============================================================

final_df = df[
    [
        "id",
        "gender",
        "masterCategory",
        "subCategory",
        "articleType",
        "baseColour",
        "season",
        "usage",
        "productDisplayName",
        "text",
        "image_path"
    ]
].copy()


# ============================================================
# SAVE
# ============================================================

os.makedirs(
    os.path.dirname(OUTPUT_FILE),
    exist_ok=True
)

final_df.to_csv(
    OUTPUT_FILE,
    index=False
)


# ============================================================
# SUMMARY
# ============================================================

print()
print("=" * 60)
print("MYNTRA CURATION COMPLETED")
print("=" * 60)

print(
    "Original records:",
    44441
)

print(
    "Curated records:",
    len(final_df)
)

print()
print("Categories:")

print(
    final_df["articleType"]
    .value_counts()
    .head(30)
)

print()
print("Saved to:")

print(
    OUTPUT_FILE
)