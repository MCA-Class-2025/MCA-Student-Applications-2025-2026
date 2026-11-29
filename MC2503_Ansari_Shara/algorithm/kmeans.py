
import os
import pandas as pd
from pathlib import Path
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler, LabelEncoder
import joblib

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)

df = pd.read_csv("data/processed/authentication_dataset_cleaned.csv")

features = [
    "failed_attempts",
    "session_duration",
    "privilege_level"
]

X = df[features].copy()

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

model = KMeans(n_clusters=3, random_state=42, n_init=10)
df["cluster"] = model.fit_predict(X_scaled)

print("K-Means Clustering Results")
print("--------------------------")
print("Total Clusters:", df["cluster"].nunique())
print("\nCluster Distribution:")
print(df["cluster"].value_counts().sort_index())

print("\nCluster-wise Average Activity:")
print(df.groupby("cluster")[features].mean().round(2))

os.makedirs("algorithm/results", exist_ok=True)

joblib.dump(model, "algorithm/results/kmeans_model.pkl")
joblib.dump(scaler, "algorithm/results/kmeans_scaler.pkl")

print("\nModel saved successfully!")
