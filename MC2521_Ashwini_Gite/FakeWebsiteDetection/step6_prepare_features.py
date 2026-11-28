
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).resolve().parent

# Find the dataset
possible_paths = [
    project_folder / "data" / "phishing_features_fused.csv",
    project_folder / "data" / "phishing_features_cleaned.csv",
    project_folder / "data" / "phishing_features.csv",
    project_folder / "phishing_features.csv"
]

dataset_path = next((p for p in possible_paths if p.exists()), None)

if dataset_path is None:
    print("Dataset not found. Check your CSV file location.")
    raise SystemExit(1)

df = pd.read_csv(dataset_path)

print("Dataset:", dataset_path)
print("\nColumns:")
print(df.columns.tolist())

# Find possible target columns
target_candidates = [
    col for col in df.columns
    if any(word in col.lower()
           for word in ["label", "target", "class", "status", "result"])
]

print("\nPossible target columns:", target_candidates)

if not target_candidates:
    print("\nTarget column not identified.")
    print("Check the column names and dataset documentation.")
    raise SystemExit(0)

print("\nTarget value counts:")
for col in target_candidates:
    print(f"\nColumn: {col}")
    print(df[col].value_counts(dropna=False).head(20))

print("\nIMPORTANT:")
print("Do not train the model until the correct target column")
print("and the meaning of its labels are confirmed.")