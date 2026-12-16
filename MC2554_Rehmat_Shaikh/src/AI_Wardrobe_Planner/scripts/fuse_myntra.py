import os
import pandas as pd


# ============================================================
# PATHS
# ============================================================

EXISTING_DATASET = "data/fused_fashion_dataset.csv"

MYNTRA_DATASET = (
    "data/secondary_dataset/myntra_curated.csv"
)

OUTPUT_DATASET = (
    "data/fused_fashion_dataset_final.csv"
)


# ============================================================
# LOAD EXISTING DATASET
# ============================================================

print("=" * 60)
print("LOADING EXISTING FASHION DATASET")
print("=" * 60)

existing_df = pd.read_csv(
    EXISTING_DATASET
)

print(
    "Existing records:",
    len(existing_df)
)


# ============================================================
# NORMALIZE EXISTING DATASET
# ============================================================

existing_df = existing_df.copy()

existing_df["source"] = (
    existing_df["source"]
    .fillna("existing_dataset")
    .astype(str)
)

existing_df["category"] = (
    existing_df["category"]
    .fillna("Fashion")
    .astype(str)
)

existing_df["text"] = (
    existing_df["text"]
    .fillna("")
    .astype(str)
)

if "image_path" not in existing_df.columns:

    existing_df["image_path"] = ""

else:

    existing_df["image_path"] = (
        existing_df["image_path"]
        .fillna("")
        .astype(str)
    )


existing_df = existing_df[
    [
        "source",
        "category",
        "text",
        "image_path"
    ]
].copy()


# ============================================================
# LOAD CURATED MYNTRA DATASET
# ============================================================

print()
print("=" * 60)
print("LOADING CURATED MYNTRA DATASET")
print("=" * 60)

myntra_df = pd.read_csv(
    MYNTRA_DATASET
)

print(
    "Curated Myntra records:",
    len(myntra_df)
)


# ============================================================
# CREATE MYNTRA DATASET
# ============================================================

myntra_final = pd.DataFrame(
    {
        "source": [
            "myntra"
        ] * len(myntra_df),

        "category": (
            myntra_df["articleType"]
            .fillna("Fashion")
            .astype(str)
        ),

        "text": (
            myntra_df["text"]
            .fillna("")
            .astype(str)
        ),

        "image_path": (
            myntra_df["image_path"]
            .fillna("")
            .astype(str)
        )
    }
)


# ============================================================
# DEBUG CHECK
# ============================================================

print()
print("Myntra source check:")

print(
    myntra_final["source"]
    .value_counts()
)


# ============================================================
# COMBINE
# ============================================================

print()
print("=" * 60)
print("COMBINING DATASETS")
print("=" * 60)


final_df = pd.concat(
    [
        existing_df,
        myntra_final
    ],
    ignore_index=True
)


# ============================================================
# REMOVE DUPLICATES
# ============================================================

before = len(final_df)

final_df = final_df.drop_duplicates(
    subset=["text"],
    keep="first"
).reset_index(drop=True)

duplicates_removed = (
    before - len(final_df)
)


# ============================================================
# FIX SOURCE AFTER DEDUPLICATION
# ============================================================

final_df["source"] = (
    final_df["source"]
    .fillna("unknown")
    .astype(str)
)


# ============================================================
# SAVE
# ============================================================

final_df.to_csv(
    OUTPUT_DATASET,
    index=False
)


# ============================================================
# FINAL SUMMARY
# ============================================================

print()
print("=" * 60)
print("FUSION COMPLETED")
print("=" * 60)

print(
    "Existing records:",
    len(existing_df)
)

print(
    "Curated Myntra records:",
    len(myntra_final)
)

print(
    "Duplicates removed:",
    duplicates_removed
)

print(
    "FINAL RECORDS:",
    len(final_df)
)

print()
print("Sources:")

print(
    final_df["source"].value_counts()
)

print()
print("Top Categories:")

print(
    final_df["category"]
    .value_counts()
    .head(30)
)

print()
print("Saved to:")

print(
    OUTPUT_DATASET
)