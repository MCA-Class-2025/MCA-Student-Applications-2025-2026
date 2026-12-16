import os
import pandas as pd


# ============================================================
# PATHS
# ============================================================

OUTPUT_PATH = "data/fused_fashion_dataset_final.csv"

SECONDARY_PATH = "data/secondary_fashion_dataset.csv"


# ============================================================
# EXISTING DATASETS
# ============================================================

EXISTING_DATASETS = [

    "data/clothing_dataset.csv",

    "data/color_matching_dataset.csv",

    "data/outfit_dataset.csv",

    "data/footwear_dataset.csv",

    "data/accessories_dataset.csv",

    "data/weather_fashion_dataset.csv"
]


# ============================================================
# LOAD DATASET SAFELY
# ============================================================

def load_dataset(path):

    if not os.path.exists(path):

        print(
            f"WARNING: Dataset not found: {path}"
        )

        return pd.DataFrame()


    try:

        df = pd.read_csv(path)

    except Exception as e:

        print(
            f"ERROR loading {path}: {e}"
        )

        return pd.DataFrame()


    # --------------------------------------------------------
    # Ensure required columns
    # --------------------------------------------------------

    for column in [
        "source",
        "category",
        "text",
        "image_path"
    ]:

        if column not in df.columns:

            df[column] = ""


    df = df[
        [
            "source",
            "category",
            "text",
            "image_path"
        ]
    ]


    return df


# ============================================================
# MAIN
# ============================================================

print("=" * 60)

print(
    "CREATING NEW FUSED FASHION DATASET"
)

print("=" * 60)


all_datasets = []


# ============================================================
# LOAD EXISTING DATASETS
# ============================================================

print("\nLoading existing fashion datasets...\n")


for path in EXISTING_DATASETS:

    df = load_dataset(path)

    if len(df) == 0:

        continue


    print(
        f"{os.path.basename(path)}: "
        f"{len(df)} records"
    )


    all_datasets.append(
        df
    )


# ============================================================
# LOAD NEW SECONDARY DATASET
# ============================================================

print(
    "\nLoading NEW Fashion Product Images "
    "& Text Dataset..."
)


secondary_df = load_dataset(
    SECONDARY_PATH
)


print(
    f"New secondary records: "
    f"{len(secondary_df)}"
)


all_datasets.append(
    secondary_df
)


# ============================================================
# COMBINE
# ============================================================

print(
    "\nCombining datasets..."
)


fused_df = pd.concat(
    all_datasets,
    ignore_index=True
)


print(
    f"Records before cleaning: "
    f"{len(fused_df)}"
)


# ============================================================
# CLEAN
# ============================================================

fused_df = fused_df.fillna("")


# Remove empty text

fused_df = fused_df[
    fused_df["text"].astype(str).str.strip() != ""
]


# Remove duplicate text

before_duplicates = len(
    fused_df
)


fused_df = fused_df.drop_duplicates(
    subset=["text"]
)


duplicates_removed = (
    before_duplicates
    - len(fused_df)
)


# ============================================================
# SHUFFLE
# ============================================================

fused_df = fused_df.sample(
    frac=1,
    random_state=42
).reset_index(
    drop=True
)


# ============================================================
# SAVE
# ============================================================

fused_df.to_csv(
    OUTPUT_PATH,
    index=False
)


# ============================================================
# FINAL RESULTS
# ============================================================

print("\n" + "=" * 60)

print(
    "FUSION COMPLETED"
)

print("=" * 60)


print(
    f"Records before duplicates: "
    f"{before_duplicates}"
)


print(
    f"Duplicate records removed: "
    f"{duplicates_removed}"
)


print(
    f"FINAL RECORDS: "
    f"{len(fused_df)}"
)


print("\nSources:")

print(
    fused_df["source"]
    .value_counts()
)


print("\nTop Categories:")

print(
    fused_df["category"]
    .value_counts()
    .head(30)
)


print(
    f"\nSaved to:\n{OUTPUT_PATH}"
)


print("\nDataset columns:")

print(
    fused_df.columns.tolist()
)


print("\nDone!")