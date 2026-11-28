
import pandas as pd
from pathlib import Path

# Locate the project folder
project_folder = Path(__file__).resolve().parent

# Find the cleaned dataset first
cleaned_path = project_folder / "data" / "phishing_features_cleaned.csv"
original_path = project_folder / "data" / "phishing_features.csv"

if cleaned_path.exists():
    dataset_path = cleaned_path
elif original_path.exists():
    dataset_path = original_path
else:
    root_path = project_folder / "phishing_features.csv"
    if root_path.exists():
        dataset_path = root_path
    else:
        print("Dataset not found. Please check the CSV file location.")
        raise SystemExit(1)

# Load dataset
df = pd.read_csv(dataset_path)

print("Dataset loaded from:", dataset_path)
print("\nDataset shape:", df.shape)

# Display column names and data types
print("\nColumn names and data types:")
print(df.dtypes)

# Identify possible target columns
possible_targets = [
    col for col in df.columns
    if any(word in col.lower() for word in
           ["label", "target", "class", "status", "result", "type"])
]

print("\nPossible target columns:", possible_targets)

# Display sample records
print("\nFirst five records:")
print(df.head())

# Display unique values in possible target columns
for col in possible_targets:
    print(f"\nValue counts for '{col}':")
    print(df[col].value_counts(dropna=False).head(20))