
import os
import pandas as pd
import joblib
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
import numpy as np

# Step 1: Load dataset
df = pd.read_csv("data/phishing_features_fused.csv")

# Step 2: Select numeric features
features = [
    "url_length",
    "num_dots",
    "has_https",
    "has_ip",
    "num_subdirs",
    "num_params",
    "special_char_count",
    "digits_count",
    "entropy"
]

X = df[features].fillna(0)
y = df["label"]

# Step 3: Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42
)

# Step 4: Create Regression model
model = Pipeline([
    ("scaler", StandardScaler()),
    ("regressor", LinearRegression())
])

# Step 5: Train model
model.fit(X_train, y_train)

# Step 6: Predict numeric values
y_pred = model.predict(X_test)

# Step 7: Evaluate
print("MAE:", mean_absolute_error(y_test, y_pred))
print("MSE:", mean_squared_error(y_test, y_pred))
print("RMSE:", np.sqrt(mean_squared_error(y_test, y_pred)))
print("R2 Score:", r2_score(y_test, y_pred))

# Step 8: Plot actual vs predicted
plt.scatter(y_test, y_pred)
plt.xlabel("Actual Label")
plt.ylabel("Predicted Value")
plt.title("Regression Analysis: Actual vs Predicted")
plt.savefig("regression_analysis.png")
plt.show()

# Step 9: Save model
os.makedirs("models", exist_ok=True)
joblib.dump(
    {"model": model, "features": features},
    "models/regression_model.pkl"
)

print("Regression model saved successfully!")
