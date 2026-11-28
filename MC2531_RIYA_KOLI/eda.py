
import pandas as pd
import os

# Load fused dataset
df = pd.read_csv("fused_dataset.csv")

print("\n========== DATASET OVERVIEW ==========")

# 1. Dataset shape
print("\n1. Dataset Shape:")
print(df.shape)

# 2. Column names
print("\n2. Dataset Columns:")
print(df.columns.tolist())

# 3. Dataset information
print("\n3. Dataset Information:")
df.info()

# 4. Missing values
print("\n4. Missing Values:")
print(df.isnull().sum())

# 5. Duplicate records
print("\n5. Duplicate Records:")
print(df.duplicated().sum())

# 6. Descriptive statistics
print("\n6. Descriptive Statistics:")
print(df.describe())

# 7. Programming language distribution
print("\n7. Programming Language Distribution:")
print(df["primary_language"].value_counts())

# 8. LeetCode availability
print("\n8. LeetCode Data Availability:")
print(df["leetcode_data_status"].value_counts())

# 9. LeetCode difficulty statistics
available = df[
    df["leetcode_data_status"] == "Available"
]

print("\n9. LeetCode Solved Question Statistics:")
print(
    available[
        [
            "total_solved",
            "easy_solved",
            "medium_solved",
            "hard_solved"
        ]
    ].describe()
)

# 10. Save descriptive statistics
os.makedirs("EDA", exist_ok=True)

df.describe().to_csv(
    "EDA/descriptive_statistics.csv"
)

df["primary_language"].value_counts().to_csv(
    "EDA/programming_language_distribution.csv"
)

print("\nEDA basic analysis completed!")
print("Reports saved in EDA folder.")
