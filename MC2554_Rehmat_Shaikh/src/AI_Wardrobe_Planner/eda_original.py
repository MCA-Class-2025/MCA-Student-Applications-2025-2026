import pandas as pd
import matplotlib.pyplot as plt
import os

# ============================================================
# ORIGINAL DATASET EDA
# AI WARDROBE PLANNER
# ============================================================

DATA_PATH = "data/secondary_fashion_dataset.csv"
OUTPUT_DIR = "data/eda_original"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# 1. LOAD DATASET
# ============================================================

df = pd.read_csv(DATA_PATH)

print("\n==============================================")
print("ORIGINAL DATASET EDA")
print("==============================================")

# ============================================================
# 2. DATASET DIMENSIONS
# ============================================================

rows, columns = df.shape

print("\n--- Dataset Dimensions ---")
print("Rows:", rows)
print("Columns:", columns)
print("Shape:", df.shape)

# ============================================================
# 3. COLUMN INFORMATION
# ============================================================

print("\n--- Columns ---")
print(df.columns.tolist())

print("\n--- Data Types ---")
print(df.dtypes)

# ============================================================
# 4. MISSING VALUES
# ============================================================

print("\n--- Missing Values ---")

missing_count = df.isnull().sum()

missing_percentage = (
    df.isnull().sum() / len(df) * 100
)

missing_table = pd.DataFrame({
    "Missing Count": missing_count,
    "Missing Percentage": missing_percentage.round(2)
})

print(missing_table)

missing_table.to_csv(
    f"{OUTPUT_DIR}/missing_values.csv"
)

# ============================================================
# 5. DUPLICATE RECORDS
# ============================================================

print("\n--- Duplicate Records ---")

duplicate_count = df.duplicated().sum()

duplicate_percentage = (
    duplicate_count / len(df) * 100
)

print("Duplicate Records:", duplicate_count)
print(
    "Duplicate Percentage:",
    round(duplicate_percentage, 2),
    "%"
)

# ============================================================
# 6. CATEGORY DISTRIBUTION
# ============================================================

print("\n--- Category Distribution ---")

category_counts = df["category"].value_counts()

print(category_counts)

category_counts.to_csv(
    f"{OUTPUT_DIR}/category_distribution.csv",
    header=["Count"]
)

# Graph

plt.figure(figsize=(12, 7))

category_counts.plot(kind="bar")

plt.title("Original Dataset - Category Distribution")
plt.xlabel("Category")
plt.ylabel("Number of Records")

plt.xticks(rotation=60, ha="right")

plt.tight_layout()

plt.savefig(
    f"{OUTPUT_DIR}/01_category_distribution.png",
    dpi=300
)

plt.close()

# ============================================================
# 7. SOURCE DISTRIBUTION
# ============================================================

print("\n--- Source Distribution ---")

source_counts = df["source"].value_counts()

print(source_counts)

source_counts.to_csv(
    f"{OUTPUT_DIR}/source_distribution.csv",
    header=["Count"]
)

# Graph

plt.figure(figsize=(10, 6))

source_counts.plot(kind="bar")

plt.title("Original Dataset - Source Distribution")
plt.xlabel("Source")
plt.ylabel("Number of Records")

plt.xticks(rotation=45, ha="right")

plt.tight_layout()

plt.savefig(
    f"{OUTPUT_DIR}/02_source_distribution.png",
    dpi=300
)

plt.close()

# ============================================================
# 8. CATEGORICAL SUMMARY
# ============================================================

print("\n--- Categorical Summary ---")

categorical_columns = df.select_dtypes(
    include=["object", "category"]
).columns

categorical_summary = []

for column in categorical_columns:

    categorical_summary.append({
        "Column": column,
        "Unique Values": df[column].nunique(),
        "Most Frequent": df[column].mode()[0],
        "Frequency": df[column].value_counts().iloc[0]
    })

categorical_summary = pd.DataFrame(
    categorical_summary
)

print(categorical_summary)

categorical_summary.to_csv(
    f"{OUTPUT_DIR}/categorical_summary.csv",
    index=False
)

# ============================================================
# 9. NUMERICAL SUMMARY
# ============================================================

print("\n--- Numerical Summary ---")

numerical_columns = df.select_dtypes(
    include=["int64", "float64"]
).columns

if len(numerical_columns) > 0:

    numerical_summary = df[
        numerical_columns
    ].describe()

    print(numerical_summary)

    numerical_summary.to_csv(
        f"{OUTPUT_DIR}/numerical_summary.csv"
    )

else:

    print("No numerical columns found.")

    with open(
        f"{OUTPUT_DIR}/numerical_summary.txt",
        "w"
    ) as f:

        f.write(
            "The original dataset contains no numerical columns."
        )

# ============================================================
# 10. TEXT LENGTH ANALYSIS
# ============================================================

print("\n--- Text Length Analysis ---")

df["text_length"] = df["text"].astype(str).str.len()

print(
    df["text_length"].describe()
)

# Save text length summary

df["text_length"].describe().to_csv(
    f"{OUTPUT_DIR}/text_length_summary.csv"
)

# Graph

plt.figure(figsize=(10, 6))

plt.hist(df["text_length"], bins=50)

plt.title("Original Dataset - Text Length Distribution")
plt.xlabel("Text Length (Characters)")
plt.ylabel("Number of Records")

plt.tight_layout()

plt.savefig(
    f"{OUTPUT_DIR}/03_text_length_distribution.png",
    dpi=300
)

plt.close()

# ============================================================
# 11. FINAL SUMMARY REPORT
# ============================================================

with open(
    f"{OUTPUT_DIR}/eda_summary.txt",
    "w"
) as f:

    f.write("ORIGINAL DATASET EDA SUMMARY\n")
    f.write("=" * 40 + "\n\n")

    f.write(
        f"Dataset Rows: {rows}\n"
    )

    f.write(
        f"Dataset Columns: {columns}\n"
    )

    f.write(
        f"Dataset Shape: {df.shape}\n\n"
    )

    f.write("Columns:\n")

    for column in df.columns:
        f.write(f"- {column}\n")

    f.write("\nMissing Values:\n")
    f.write(
        missing_table.to_string()
    )

    f.write("\n\n")

    f.write(
        f"Duplicate Records: {duplicate_count}\n"
    )

    f.write(
        f"Duplicate Percentage: "
        f"{duplicate_percentage:.2f}%\n\n"
    )

    f.write("Category Distribution:\n")
    f.write(
        category_counts.to_string()
    )

    f.write("\n\nSource Distribution:\n")
    f.write(
        source_counts.to_string()
    )

print("\n==============================================")
print("EDA COMPLETED SUCCESSFULLY")
print("==============================================")

print("\nOutput files saved in:")
print(OUTPUT_DIR)

print("\nGenerated graphs:")
print("1. 01_category_distribution.png")
print("2. 02_source_distribution.png")
print("3. 03_text_length_distribution.png")