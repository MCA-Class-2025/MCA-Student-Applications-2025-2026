import os
import pandas as pd


# ============================================================
# PATHS
# ============================================================

CSV_PATH = "data/secondary_dataset/data.csv"

IMAGE_DIR = "data/secondary_dataset/data"

OUTPUT_PATH = "data/secondary_fashion_dataset.csv"


# ============================================================
# LOAD DATASET
# ============================================================

print("=" * 60)
print("LOADING FASHION PRODUCT DATASET")
print("=" * 60)

if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(
        f"CSV not found: {CSV_PATH}"
    )

df = pd.read_csv(CSV_PATH)

print(f"Original records: {len(df)}")
print(f"Columns: {df.columns.tolist()}")


# ============================================================
# CLEAN COLUMN NAMES
# ============================================================

df.columns = [
    str(col).strip().lower()
    for col in df.columns
]


required_columns = [
    "image",
    "description",
    "display name",
    "category"
]

for column in required_columns:

    if column not in df.columns:

        raise ValueError(
            f"Required column missing: {column}"
        )


# ============================================================
# CLEAN MISSING VALUES
# ============================================================

df["description"] = (
    df["description"]
    .fillna("")
    .astype(str)
)

df["display name"] = (
    df["display name"]
    .fillna("")
    .astype(str)
)

df["category"] = (
    df["category"]
    .fillna("Unknown")
    .astype(str)
)

df["image"] = (
    df["image"]
    .fillna("")
    .astype(str)
)


# ============================================================
# CHECK IMAGE FILES
# ============================================================

print("\nChecking image files...")

valid_records = []
missing_images = 0

for _, row in df.iterrows():

    image_name = row["image"]

    image_path = os.path.join(
        IMAGE_DIR,
        image_name
    )

    if not os.path.exists(image_path):

        missing_images += 1
        continue


    # ========================================================
    # BUILD SEARCH TEXT
    # ========================================================

    product_name = row["display name"]

    description = row["description"]

    category = row["category"]


    text = (
        f"Product: {product_name}. "
        f"Category: {category}. "
        f"Description: {description}"
    )


    valid_records.append({

        "source": "fashion_product_dataset",

        "category": category,

        "text": text,

        "image_path": image_path

    })


# ============================================================
# CREATE OUTPUT DATAFRAME
# ============================================================

final_df = pd.DataFrame(
    valid_records
)


# ============================================================
# SAVE
# ============================================================

final_df.to_csv(
    OUTPUT_PATH,
    index=False
)


# ============================================================
# RESULTS
# ============================================================

print("\n" + "=" * 60)
print("DATASET PREPARATION COMPLETED")
print("=" * 60)

print(
    f"Original records: {len(df)}"
)

print(
    f"Valid records: {len(final_df)}"
)

print(
    f"Missing images: {missing_images}"
)

print(
    f"Output columns: "
    f"{final_df.columns.tolist()}"
)

print(
    f"\nSaved to:\n{OUTPUT_PATH}"
)


# ============================================================
# CATEGORY SUMMARY
# ============================================================

print("\nTop Categories:")

print(
    final_df["category"]
    .value_counts()
    .head(30)
)


# ============================================================
# SAMPLE
# ============================================================

print("\nSample records:")

print(
    final_df.head(5).to_string(
        index=False
    )
)

print("\nDone!")