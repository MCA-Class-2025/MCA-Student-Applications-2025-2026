
import os
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

from xgboost import XGBRegressor

print("\n===== FINSIGHT ML MODEL TRAINING =====")

INPUT = "data/processed/financial_features.csv"
OUTPUT = "data/processed"

os.makedirs("models", exist_ok=True)
os.makedirs(OUTPUT, exist_ok=True)

# 1. Load dataset
df = pd.read_csv(INPUT)
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values(["date", "ticker"]).reset_index(drop=True)

# 2. Select model features
numeric_features = [
    "daily_return",
    "SMA_20",
    "SMA_50",
    "RSI_14",
    "volatility_20",
    "sharpe_ratio_20",
    "high_low_pct",
    "open_close_pct",
    "volume_change"
]

# Add ticker identity through one-hot encoding
ticker_features = pd.get_dummies(
    df["ticker"],
    prefix="ticker",
    dtype=int
)

X = pd.concat(
    [df[numeric_features].reset_index(drop=True),
     ticker_features.reset_index(drop=True)],
    axis=1
)

feature_columns = X.columns.tolist()

y_class = df["price_direction"].astype(int)
y_return = df["next_day_return"].astype(float)

# 3. Chronological date-based split
unique_dates = sorted(df["date"].unique())

split_index = int(len(unique_dates) * 0.80)

# Purge the final training date to avoid target overlap
train_dates = unique_dates[:split_index - 1]
test_dates = unique_dates[split_index:]

train_mask = df["date"].isin(train_dates)
test_mask = df["date"].isin(test_dates)

X_train = X.loc[train_mask]
X_test = X.loc[test_mask]

y_class_train = y_class.loc[train_mask]
y_class_test = y_class.loc[test_mask]

y_return_train = y_return.loc[train_mask]
y_return_test = y_return.loc[test_mask]

print("\nTotal records:", len(df))
print("Unique dates:", len(unique_dates))
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Purged dates:", split_index - len(train_dates))

print("\nTraining records per ticker:")
print(df.loc[train_mask, "ticker"].value_counts())

print("\nTesting records per ticker:")
print(df.loc[test_mask, "ticker"].value_counts())

# 4. Random Forest classification
print("\n===== RANDOM FOREST CLASSIFIER =====")

rf_model = RandomForestClassifier(
    n_estimators=200,
    max_depth=5,
    class_weight="balanced",
    random_state=42
)

rf_model.fit(X_train, y_class_train)

rf_predictions = rf_model.predict(X_test)

rf_accuracy = accuracy_score(
    y_class_test,
    rf_predictions
)

print("Accuracy:", round(rf_accuracy * 100, 2), "%")
print("\nClassification Report:")
print(classification_report(
    y_class_test,
    rf_predictions,
    zero_division=0
))

print("Confusion Matrix:")
print(confusion_matrix(y_class_test, rf_predictions))

joblib.dump(rf_model, "models/random_forest.pkl")

# 5. XGBoost regression
print("\n===== XGBOOST REGRESSOR =====")

xgb_model = XGBRegressor(
    n_estimators=100,
    max_depth=2,
    learning_rate=0.05,
    objective="reg:squarederror",
    random_state=42,
    n_jobs=2
)

xgb_model.fit(X_train, y_return_train)

xgb_predictions = xgb_model.predict(X_test)

xgb_mae = mean_absolute_error(
    y_return_test,
    xgb_predictions
)

xgb_rmse = np.sqrt(
    mean_squared_error(y_return_test, xgb_predictions)
)

xgb_r2 = r2_score(y_return_test, xgb_predictions)

print("MAE:", round(xgb_mae, 6))
print("RMSE:", round(xgb_rmse, 6))
print("R2 Score:", round(xgb_r2, 4))

joblib.dump(xgb_model, "models/xgboost.pkl")

# 6. Linear Regression
print("\n===== LINEAR REGRESSION =====")

linear_model = LinearRegression()

linear_model.fit(X_train, y_return_train)

linear_predictions = linear_model.predict(X_test)

linear_mae = mean_absolute_error(
    y_return_test,
    linear_predictions
)

linear_rmse = np.sqrt(
    mean_squared_error(y_return_test, linear_predictions)
)

linear_r2 = r2_score(
    y_return_test,
    linear_predictions
)

print("MAE:", round(linear_mae, 6))
print("RMSE:", round(linear_rmse, 6))
print("R2 Score:", round(linear_r2, 4))

joblib.dump(linear_model, "models/linear_regression.pkl")

# 7. K-Means clustering
print("\n===== K-MEANS CLUSTERING =====")

cluster_scaler = StandardScaler()

X_cluster_train = cluster_scaler.fit_transform(
    df.loc[train_mask, numeric_features]
)

X_cluster_test = cluster_scaler.transform(
    df.loc[test_mask, numeric_features]
)

kmeans = KMeans(
    n_clusters=3,
    random_state=42,
    n_init=10
)

kmeans.fit(X_cluster_train)

# Assign clusters to all records using the training-fitted scaler/model
X_cluster_all = cluster_scaler.transform(
    df[numeric_features]
)

df["market_cluster"] = kmeans.predict(X_cluster_all)

print("Training cluster distribution:")
print(pd.Series(kmeans.labels_).value_counts().sort_index())

print("\nAll-record cluster distribution:")
print(df["market_cluster"].value_counts().sort_index())

joblib.dump(cluster_scaler, "models/cluster_scaler.pkl")
joblib.dump(kmeans, "models/kmeans.pkl")

# 8. Save model feature definitions
joblib.dump(
    {
        "numeric_features": numeric_features,
        "feature_columns": feature_columns,
        "tickers": sorted(df["ticker"].unique())
    },
    "models/model_features.pkl"
)

# 9. Save clustered dataset
df.to_csv(
    f"{OUTPUT}/clustered_financial_data.csv",
    index=False
)

# 10. Save model comparison
comparison = pd.DataFrame([
    {
        "Model": "Random Forest",
        "Task": "Classification",
        "Accuracy": rf_accuracy,
        "MAE": np.nan,
        "RMSE": np.nan,
        "R2": np.nan
    },
    {
        "Model": "XGBoost",
        "Task": "Regression",
        "Accuracy": np.nan,
        "MAE": xgb_mae,
        "RMSE": xgb_rmse,
        "R2": xgb_r2
    },
    {
        "Model": "Linear Regression",
        "Task": "Regression",
        "Accuracy": np.nan,
        "MAE": linear_mae,
        "RMSE": linear_rmse,
        "R2": linear_r2
    }
])

comparison.to_csv(
    f"{OUTPUT}/model_comparison.csv",
    index=False
)

print("\n===== MODEL TRAINING COMPLETED =====")
print("Models saved in models/")
print("Comparison saved in data/processed/model_comparison.csv")
print("Clustered data saved in data/processed/clustered_financial_data.csv")
