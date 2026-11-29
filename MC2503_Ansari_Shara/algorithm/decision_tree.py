
import os
import sys
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report
import joblib

# Project paths
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "src"))

from risk_engine import RiskEngine

# Load dataset
df = pd.read_csv("data/processed/authentication_dataset_cleaned.csv")

# Generate labels using existing Risk Engine
engine = RiskEngine()
df["risk_level"] = df.apply(
    lambda row: engine.calculate_risk(row.to_dict())["risk_level"],
    axis=1
)

# Select features
features = ["success", "account_status", "failed_attempts",
            "session_duration", "role"]

X = df[features]
y = df["risk_level"]

# Preprocessing
categorical = ["success", "account_status", "role"]
numerical = ["failed_attempts", "session_duration"]

preprocessor = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
    ("num", "passthrough", numerical)
])

# Train Decision Tree
model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", DecisionTreeClassifier(max_depth=5, random_state=42))
])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model.fit(X_train, y_train)
predictions = model.predict(X_test)

# Results
print("Decision Tree Results")
print("---------------------")
print("Accuracy:", round(accuracy_score(y_test, predictions) * 100, 2), "%")
print(classification_report(y_test, predictions))

# Save model
os.makedirs("algorithm/results", exist_ok=True)
joblib.dump(model, "algorithm/results/decision_tree_model.pkl")

print("Model saved successfully!")
