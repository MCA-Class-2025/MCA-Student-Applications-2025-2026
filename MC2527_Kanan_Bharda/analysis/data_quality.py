import pandas as pd

df = pd.read_csv(
    "data/fused_dataset.csv"
)

print("================================")
print("DATA QUALITY ASSESSMENT")
print("================================")

print("\n1. DATASET DIMENSIONS")
print(df.shape)

print("\n2. DATA TYPES")
print(df.dtypes)

print("\n3. UNIQUE VALUES")
print(df.nunique())

print("\n4. DUPLICATE RECORDS")
print(df.duplicated().sum())

print("\n5. MISSING VALUES")
print(df.isnull().sum())

print("\n6. MISSING PERCENTAGE")
print(
    (df.isnull().sum() / len(df) * 100).round(2)
)

print("\n7. NUMERIC STATISTICS")
print(df.describe())

print("\nDATA QUALITY ASSESSMENT COMPLETED")