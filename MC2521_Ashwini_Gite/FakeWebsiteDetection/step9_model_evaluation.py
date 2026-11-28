
import joblib
from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)
from sklearn.model_selection import train_test_split
import pandas as pd

project_folder = Path(__file__).resolve().parent
model_path = project_folder / "models" / "fake_website_model.pkl"

if not model_path.exists():
    print("Model not found. Run step8_train_model.py first.")
    raise SystemExit(1)

# Load the saved model package
saved_data = joblib.load(model_path)
model = saved_data["model"]
target_column = saved_data["target_column"]
feature_columns = saved_data["feature_columns"]

print("Model loaded successfully.")
print("Target column:", target_column)
print("Number of features:", len(feature_columns))
print("Model pipeline:", model)

print("\nNote:")
print("For a valid evaluation, use the same held-out test set")
print("that was not used during model training.")
print("Do not evaluate using training data and call it test accuracy.")