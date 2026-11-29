
import os
import pandas as pd
from pathlib import Path
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)

df = pd.read_csv("data/processed/authentication_dataset_cleaned.csv")

features = ["failed_attempts", "session_duration", "privilege_level"]
X = df[features]

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

model = IsolationForest(contamination=0.1, random_state=42)
df["anomaly"] = model.fit_predict(X_scaled)

print("Isolation Forest Results")
print("------------------------")
print("Normal Records:", (df["anomaly"] == 1).sum())
print("Anomalous Records:", (df["anomaly"] == -1).sum())

os.makedirs("algorithm/results", exist_ok=True)
joblib.dump(model, "algorithm/results/isolation_forest_model.pkl")
joblib.dump(scaler, "algorithm/results/isolation_forest_scaler.pkl")

print("Model saved successfully!")
