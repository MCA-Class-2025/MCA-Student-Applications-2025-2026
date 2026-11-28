
import pandas as pd
from pathlib import Path

# Find the dataset in the project folder
project_folder = Path(__file__).resolve().parent
dataset_path = project_folder / "data" / "phishing_features.csv"

# If the dataset is in the project root instead
if not dataset_path.exists():
    dataset_path = project_folder / "phishing_features.csv"

# Stop with a helpful message if the file is missing
if not dataset_path.exists():
    print("ERROR: Dataset file not found!")
    print("Please place phishing_features.csv inside the data folder")
    print("or inside the main project folder.")
    raise SystemExit(1)

# Load dataset
df = pd.read_csv(dataset_path)

print("Original dataset shape:", df.shape)

# Check missing values
print("\nMissing values before cleaning:")
print(df.isnull().sum())

# Remove exact duplicate rows
df = df.drop_duplicates()

print("\nShape after removing duplicates:", df.shape)

# Save cleaned dataset
output_path = project_folder / "data" / "phishing_features_cleaned.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print("\nCleaned dataset saved to:", output_path)
print("Missing values remaining:")
print(df.isnull().sum())