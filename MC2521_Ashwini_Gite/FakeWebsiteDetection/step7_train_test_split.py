
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split

project_folder = Path(__file__).resolve().parent

# Locate dataset
possible_paths = [
    project_folder / "data" / "phishing_features_cleaned.csv",
    project_folder / "data" / "phishing_features.csv",
    project_folder / "phishing_features_fused.csv",
    project_folder / "phishing_features.csv"
]

dataset_path = next((p for p in possible_paths if p.exists()), None)

if dataset_path is None:
    print("Dataset not found. Check the CSV file location.")
    raise SystemExit(1)

df = pd.read_csv(dataset_path)

print("Dataset loaded:", dataset_path)
print("\nAvailable columns:")
print(df.columns.tolist())

# CHANGE this to the verified target column in your dataset.
TARGET_COLUMN = "label"

if TARGET_COLUMN not in df.columns:
    print(f"\nTarget column '{TARGET_COLUMN}' was not found.")
    print("Check the available columns above.")
    raise SystemExit(1)

# Remove rows without a target label
df = df.dropna(subset=[TARGET_COLUMN])

# Separate features and target
X = df.drop(columns=[TARGET_COLUMN])
y = df[TARGET_COLUMN]

# Exclude generated fusion/helper columns if present
helper_columns = [
    col for col in ["record_id", "fusion_key", "combined_text"]
    if col in X.columns
]
X = X.drop(columns=helper_columns)

# Split data into 80% training and 20% testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining rows:", len(X_train))
print("Testing rows:", len(X_test))
print("Training target distribution:")
print(y_train.value_counts())
print("\nTesting target distribution:")
print(y_test.value_counts())