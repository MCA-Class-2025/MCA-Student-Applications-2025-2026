
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Project paths
project_folder = Path(__file__).resolve().parent

possible_paths = [
    project_folder / "data" / "phishing_features_cleaned.csv",
    project_folder / "data" / "phishing_features.csv",
    project_folder / "phishing_features.csv"
]

dataset_path = next((p for p in possible_paths if p.exists()), None)

if dataset_path is None:
    raise FileNotFoundError(
        "Dataset not found. Check the CSV file location."
    )

df = pd.read_csv(dataset_path)
print("Dataset loaded:", dataset_path)
print("Dataset shape:", df.shape)
print("Columns:", df.columns.tolist())

# IMPORTANT: Replace 'label' with your verified target column.
TARGET_COLUMN = "label"

if TARGET_COLUMN not in df.columns:
    raise ValueError(
        f"Target '{TARGET_COLUMN}' not found. "
        f"Available columns: {df.columns.tolist()}"
    )

# Remove records without a target
df = df.dropna(subset=[TARGET_COLUMN]).copy()

# Separate target and input features
y = df[TARGET_COLUMN]
X = df.drop(columns=[TARGET_COLUMN])

# Remove helper columns created during data fusion
helper_columns = [
    "record_id", "fusion_key", "combined_text"
]
X = X.drop(
    columns=[c for c in helper_columns if c in X.columns],
    errors="ignore"
)

# Avoid treating raw URL strings as ordinary categories
raw_url_columns = [
    c for c in X.columns
    if c.lower() in ["url", "website_url", "url_address"]
]
X = X.drop(columns=raw_url_columns, errors="ignore")

if X.shape[1] == 0:
    raise ValueError("No usable feature columns were found.")

# Identify numerical and categorical features
numeric_columns = X.select_dtypes(
    include=["number", "bool"]
).columns.tolist()

categorical_columns = X.select_dtypes(
    exclude=["number", "bool"]
).columns.tolist()

if y.nunique() < 2:
    raise ValueError("Target must contain at least two classes.")

# Preprocess missing values and categorical data
numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median"))
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_columns),
    ("categorical", categorical_pipeline, categorical_columns)
])

# Split into training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Build the model pipeline
model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1
    ))
])

# Train the model
print("\nTraining Random Forest model...")
model.fit(X_train, y_train)

# Evaluate the model
y_pred = model.predict(X_test)

print("\nAccuracy:", round(accuracy_score(y_test, y_pred), 4))
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

# Save model and feature names
models_folder = project_folder / "models"
models_folder.mkdir(parents=True, exist_ok=True)

model_path = models_folder / "fake_website_model.pkl"
joblib.dump({
    "model": model,
    "feature_columns": X.columns.tolist(),
    "target_column": TARGET_COLUMN
}, model_path)

print("\nModel saved to:", model_path)