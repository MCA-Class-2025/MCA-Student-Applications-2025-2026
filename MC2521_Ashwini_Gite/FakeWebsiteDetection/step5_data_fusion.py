
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).resolve().parent

# Find dataset
possible_paths = [
    project_folder / "data" / "phishing_features_cleaned.csv",
    project_folder / "data" / "phishing_features.csv",
    project_folder / "phishing_features.csv"
]

dataset_path = next((p for p in possible_paths if p.exists()), None)

if dataset_path is None:
    print("Dataset not found. Check the CSV file location.")
    raise SystemExit(1)

df = pd.read_csv(dataset_path)

print("Dataset loaded:", dataset_path)
print("Original shape:", df.shape)

# Create a combined representation from existing columns
df["combined_text"] = df.fillna("").astype(str).agg(" | ".join, axis=1)

# Create a stable row identifier
df.insert(0, "record_id", range(1, len(df) + 1))

# Create a fusion key from the row's existing values
df["fusion_key"] = pd.util.hash_pandas_object(
    df.drop(columns=["record_id", "combined_text"]),
    index=False
).astype(str)

# Save fused dataset
output_path = project_folder / "data" / "phishing_features_fused.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print("Fused dataset shape:", df.shape)
print("Saved to:", output_path)
print("\nPreview:")
print(df[["record_id", "fusion_key", "combined_text"]].head())