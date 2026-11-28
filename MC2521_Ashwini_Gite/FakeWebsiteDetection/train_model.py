import os

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report
)


DATASET_PATH = "data/phishing.csv"

LABEL_COLUMN = "label"


print("=" * 60)
print("FAKE WEBSITE DETECTION - MODEL TRAINING")
print("=" * 60)


# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

df = pd.read_csv(
    DATASET_PATH
)

print("\nDataset Shape:")
print(df.shape)

print("\nColumns:")
print(df.columns.tolist())


# --------------------------------------------------
# SHOW LABEL DISTRIBUTION
# --------------------------------------------------

print("\nLabel Distribution:")

print(
    df[LABEL_COLUMN]
    .value_counts()
)


# --------------------------------------------------
# FEATURES
# --------------------------------------------------

FEATURE_COLUMNS = [

    "url_length",

    "domain_length",

    "path_length",

    "num_dots",

    "num_hyphens",

    "num_digits",

    "num_special_chars",

    "has_ip",

    "has_https",

    "has_at",

    "has_query",

    "has_fragment",

    "num_subdomains",

    "has_suspicious_word"
]


# --------------------------------------------------
# CHECK COLUMNS
# --------------------------------------------------

missing_columns = [

    column

    for column in FEATURE_COLUMNS

    if column not in df.columns
]


if LABEL_COLUMN not in df.columns:

    raise ValueError(
        f"Label column '{LABEL_COLUMN}' "
        "was not found in your CSV."
    )


if missing_columns:

    print("\nMissing columns:")

    print(
        missing_columns
    )

    print(
        "\nYour Kaggle dataset uses different "
        "feature names."
    )

    print(
        "Update FEATURE_COLUMNS in train_model.py."
    )

    raise SystemExit


# --------------------------------------------------
# PREPARE DATA
# --------------------------------------------------

X = df[
    FEATURE_COLUMNS
].fillna(0)

y = df[
    LABEL_COLUMN
]


# --------------------------------------------------
# TRAIN TEST SPLIT
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(

    X,

    y,

    test_size=0.20,

    random_state=42,

    stratify=y
)


print("\nTraining records:")
print(len(X_train))

print("\nTesting records:")
print(len(X_test))


# --------------------------------------------------
# RANDOM FOREST
# --------------------------------------------------

model = RandomForestClassifier(

    n_estimators=200,

    random_state=42,

    class_weight="balanced"
)


print("\nTraining Random Forest...")

model.fit(
    X_train,
    y_train
)


# --------------------------------------------------
# PREDICTION
# --------------------------------------------------

prediction = model.predict(
    X_test
)


# --------------------------------------------------
# ACCURACY
# --------------------------------------------------

accuracy = accuracy_score(

    y_test,

    prediction
)


print("\nModel Accuracy:")

print(
    f"{accuracy * 100:.2f}%"
)


# --------------------------------------------------
# CLASSIFICATION REPORT
# --------------------------------------------------

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        prediction
    )
)


# --------------------------------------------------
# SAVE MODEL
# --------------------------------------------------

os.makedirs(
    "models",
    exist_ok=True
)


model_path = (
    "models/"
    "fake_website_model.pkl"
)


joblib.dump(

    model,

    model_path
)


print("\nModel saved successfully:")

print(
    model_path
)


print("\nTraining completed.")