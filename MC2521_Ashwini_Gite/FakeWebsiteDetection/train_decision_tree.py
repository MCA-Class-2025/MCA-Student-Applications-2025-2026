
import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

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
    random_state=42,
    stratify=y
)

# Step 4: Create Decision Tree model
model = DecisionTreeClassifier(
    criterion="gini",
    max_depth=10,
    random_state=42,
    class_weight="balanced"
)

# Step 5: Train model
model.fit(X_train, y_train)

# Step 6: Predict
y_pred = model.predict(X_test)

# Step 7: Evaluate
print("Decision Tree Accuracy:",
      accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# Step 8: Save model
os.makedirs("models", exist_ok=True)

joblib.dump(
    {"model": model, "features": features},
    "models/decision_tree_model.pkl"
)

print("Decision Tree model saved successfully!")
