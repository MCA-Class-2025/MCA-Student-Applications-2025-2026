
import os
import sys
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report
import joblib

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "src"))

from risk_engine import RiskEngine

df = pd.read_csv("data/processed/authentication_dataset_cleaned.csv")

engine = RiskEngine()
df["risk_level"] = df.apply(
    lambda row: engine.calculate_risk(row.to_dict())["risk_level"],
    axis=1
)

features = ["success", "account_status", "failed_attempts",
            "session_duration", "role"]

X = df[features]
y = df["risk_level"]

categorical = ["success", "account_status", "role"]
numerical = ["failed_attempts", "session_duration"]

preprocessor = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
    ("num", StandardScaler(), numerical)
])

model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", LogisticRegression(max_iter=1000))
])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model.fit(X_train, y_train)
predictions = model.predict(X_test)

print("Logistic Regression Results")
print("---------------------------")
print("Accuracy:", round(accuracy_score(y_test, predictions) * 100, 2), "%")
print(classification_report(y_test, predictions))

os.makedirs("algorithm/results", exist_ok=True)
joblib.dump(model, "algorithm/results/logistic_regression_model.pkl")

print("Model saved successfully!")
