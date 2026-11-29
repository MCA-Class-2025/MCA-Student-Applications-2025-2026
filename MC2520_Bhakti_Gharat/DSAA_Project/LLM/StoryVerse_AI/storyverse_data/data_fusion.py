import pandas as pd
import os

# ============================================================
# STORYVERSE AI - DATA FUSION
# ============================================================

print("\n==========================================")
print("       STORYVERSE AI DATA FUSION")
print("==========================================\n")


# ============================================================
# 1. FILE PATHS
# ============================================================

TRAIN_PATH = "dataset/training.csv"
VALIDATION_PATH = "dataset/validation.csv"
TEST_PATH = "dataset/test.csv"
API_PATH = "storyverse_data/api_calls.csv"

OUTPUT_PATH = "storyverse_data/storyverse_fused_data.csv"


# ============================================================
# 2. CHECK FILES
# ============================================================

files = {
    "Training Dataset": TRAIN_PATH,
    "Validation Dataset": VALIDATION_PATH,
    "Test Dataset": TEST_PATH,
    "API Calls Dataset": API_PATH
}

print("Checking files...\n")

for name, path in files.items():

    if os.path.exists(path):

        print(f"✓ {name} found:")
        print(f"  {path}")

    else:

        print(f"✗ {name} NOT FOUND:")
        print(f"  {path}")

        print("\nCurrent working directory:")
        print(os.getcwd())

        print("\nPlease make sure you run this file from")
        print("the StoryVerse AI project folder.")

        exit()


# ============================================================
# 3. LOAD DATASETS
# ============================================================

print("\n==========================================")
print("Loading CSV files...")
print("==========================================\n")

training_df = pd.read_csv(TRAIN_PATH)
validation_df = pd.read_csv(VALIDATION_PATH)
test_df = pd.read_csv(TEST_PATH)
api_df = pd.read_csv(API_PATH)


print("Training dataset:")
print(training_df.shape)

print("\nValidation dataset:")
print(validation_df.shape)

print("\nTest dataset:")
print(test_df.shape)

print("\nAPI calls dataset:")
print(api_df.shape)


# ============================================================
# 4. CLEAN COLUMN NAMES
# ============================================================

def clean_columns(df):

    df = df.copy()

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )

    return df


training_df = clean_columns(training_df)
validation_df = clean_columns(validation_df)
test_df = clean_columns(test_df)
api_df = clean_columns(api_df)


# ============================================================
# 5. DISPLAY COLUMNS
# ============================================================

print("\n==========================================")
print("COLUMN INFORMATION")
print("==========================================")

print("\nTraining columns:")
print(training_df.columns.tolist())

print("\nValidation columns:")
print(validation_df.columns.tolist())

print("\nTest columns:")
print(test_df.columns.tolist())

print("\nAPI columns:")
print(api_df.columns.tolist())


# ============================================================
# 6. COMBINE TRAINING + VALIDATION + TEST
# ============================================================

print("\n==========================================")
print("Combining emotion datasets...")
print("==========================================\n")

emotion_df = pd.concat(
    [
        training_df,
        validation_df,
        test_df
    ],
    ignore_index=True
)


print("Combined emotion dataset:")
print(emotion_df.shape)


# ============================================================
# 7. REMOVE DUPLICATES
# ============================================================

before_duplicates = len(emotion_df)

emotion_df = emotion_df.drop_duplicates()

after_duplicates = len(emotion_df)

print("\nDuplicate records removed:")

print(
    before_duplicates - after_duplicates
)


# ============================================================
# 8. FIND COMMON COLUMNS
# ============================================================

emotion_columns = set(
    emotion_df.columns
)

api_columns = set(
    api_df.columns
)

common_columns = (
    emotion_columns
    .intersection(api_columns)
)


print("\n==========================================")
print("COMMON COLUMNS")
print("==========================================\n")

if common_columns:

    print("Common columns found:")

    for column in common_columns:

        print("✓", column)

else:

    print("No common columns found.")

    print("\nEmotion dataset columns:")
    print(emotion_df.columns.tolist())

    print("\nAPI dataset columns:")
    print(api_df.columns.tolist())


# ============================================================
# 9. DATA FUSION
# ============================================================

print("\n==========================================")
print("PERFORMING DATA FUSION")
print("==========================================\n")


# ------------------------------------------------------------
# CASE 1:
# Common columns exist
# ------------------------------------------------------------

if common_columns:

    # Choose the best possible fusion key
    preferred_keys = [
        "story_id",
        "emotion",
        "language",
        "timestamp",
        "date"
    ]

    fusion_key = None

    for key in preferred_keys:

        if key in common_columns:

            fusion_key = key
            break


    # If preferred key does not exist,
    # use the first common column
    if fusion_key is None:

        fusion_key = list(common_columns)[0]


    print("Fusion key selected:")
    print(fusion_key)


    # Normalize the fusion key
    emotion_df[fusion_key] = (
        emotion_df[fusion_key]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    api_df[fusion_key] = (
        api_df[fusion_key]
        .astype(str)
        .str.strip()
        .str.lower()
    )


    # Merge datasets
    fused_df = pd.merge(
        emotion_df,
        api_df,
        on=fusion_key,
        how="left",
        suffixes=(
            "_dataset",
            "_api"
        )
    )


# ------------------------------------------------------------
# CASE 2:
# No common column
# ------------------------------------------------------------

else:

    print(
        "No meaningful common column found."
    )

    print(
        "\nCreating a record-level fusion "
        "using row alignment."
    )


    # Reset indexes
    emotion_df = emotion_df.reset_index(
        drop=True
    )

    api_df = api_df.reset_index(
        drop=True
    )


    # Number of rows
    max_rows = max(
        len(emotion_df),
        len(api_df)
    )


    # Extend API dataframe if necessary
    api_df = api_df.reindex(
        range(max_rows)
    )

    emotion_df = emotion_df.reindex(
        range(max_rows)
    )


    # Add source prefixes to avoid
    # column-name conflicts
    emotion_df = emotion_df.add_prefix(
        "dataset_"
    )

    api_df = api_df.add_prefix(
        "api_"
    )


    # Combine side by side
    fused_df = pd.concat(
        [
            emotion_df,
            api_df
        ],
        axis=1
    )


# ============================================================
# 10. ADD FUSION INFORMATION
# ============================================================

fused_df["fusion_source"] = (
    "Emotion Dataset + API Calls"
)

fused_df["fusion_type"] = (
    "Data Fusion"
)


# ============================================================
# 11. REMOVE COMPLETELY EMPTY COLUMNS
# ============================================================

fused_df = fused_df.dropna(
    axis=1,
    how="all"
)


# ============================================================
# 12. SAVE FUSED DATASET
# ============================================================

os.makedirs(
    "storyverse_data",
    exist_ok=True
)

fused_df.to_csv(
    OUTPUT_PATH,
    index=False
)


# ============================================================
# 13. FINAL REPORT
# ============================================================

print("\n==========================================")
print("       DATA FUSION COMPLETED")
print("==========================================")

print("\nTraining records:")
print(len(training_df))

print("\nValidation records:")
print(len(validation_df))

print("\nTest records:")
print(len(test_df))

print("\nTotal emotion records:")
print(len(emotion_df))

print("\nAPI records:")
print(len(api_df))

print("\nFinal fused records:")
print(len(fused_df))

print("\nFinal fused columns:")
print(fused_df.columns.tolist())

print("\nOutput file:")
print(OUTPUT_PATH)

print("\n==========================================")
print("First 10 fused records")
print("==========================================\n")

print(
    fused_df.head(10).to_string()
)

print("\n==========================================")
print("SUCCESS!")
print("==========================================")