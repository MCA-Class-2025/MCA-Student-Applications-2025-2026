# train_model.py

import os
import re
import pickle
import pandas as pd
import numpy as np

from urllib.parse import urlparse
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix


# ============================================================
# 1. LOAD DATASET
# ============================================================

DATASET_PATH = "data/phishing.csv"
MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "fake_website_model.pkl")

os.makedirs(MODEL_DIR, exist_ok=True)

df = pd.read_csv(DATASET_PATH)

print("=" * 60)
print("FAKE WEBSITE DETECTION - MODEL TRAINING")
print("=" * 60)

print("\nDataset Shape:", df.shape)
print("\nColumns:")
print(df.columns.tolist())


# ============================================================
# 2. FIND URL COLUMN
# ============================================================

url_candidates = [
    "url",
    "URL",
    "Url",
    "website",
    "Website",
    "link",
    "Link"
]

url_column = None

for col in url_candidates:
    if col in df.columns:
        url_column = col
        break

if url_column is None:
    raise ValueError(
        "URL column not found. Rename your URL column to 'url'."
    )

print("\nURL Column:", url_column)


# ============================================================
# 3. FIND LABEL COLUMN
# ============================================================

label_candidates = [
    "label",
    "Label",
    "target",
    "Target",
    "class",
    "Class",
    "status",
    "Status",
    "result",
    "Result"
]

label_column = None

for col in label_candidates:
    if col in df.columns:
        label_column = col
        break

if label_column is None:
    raise ValueError(
        "Label column not found. Rename your target column to 'label'."
    )

print("Label Column:", label_column)


# ============================================================
# 4. URL FEATURE EXTRACTION
# ============================================================

def extract_features(url):

    url = str(url).strip()

    if not url.startswith(("http://", "https://")):
        parsed_url = urlparse("http://" + url)
    else:
        parsed_url = urlparse(url)

    domain = parsed_url.netloc
    path = parsed_url.path

    features = {

        # URL length
        "url_length": len(url),

        # Domain length
        "domain_length": len(domain),

        # Path length
        "path_length": len(path),

        # Number of dots
        "dot_count": url.count("."),

        # Number of hyphens
        "hyphen_count": url.count("-"),

        # Number of underscores
        "underscore_count": url.count("_"),

        # Number of slashes
        "slash_count": url.count("/"),

        # Number of question marks
        "question_count": url.count("?"),

        # Number of equal signs
        "equal_count": url.count("="),

        # Number of @ symbols
        "at_count": url.count("@"),

        # Number of ampersands
        "and_count": url.count("&"),

        # Number of digits
        "digit_count": sum(c.isdigit() for c in url),

        # Number of special characters
        "special_char_count": len(
            re.findall(r"[^a-zA-Z0-9]", url)
        ),

        # HTTPS
        "https": int(url.lower().startswith("https://")),

        # IP address in URL
        "has_ip": int(
            bool(
                re.search(
                    r"(\d{1,3}\.){3}\d{1,3}",
                    domain
                )
            )
        ),

        # Suspicious keywords
        "login_keyword": int(
            bool(
                re.search(
                    r"login|signin|verify|account|secure",
                    url.lower()
                )
            )
        ),

        "bank_keyword": int(
            bool(
                re.search(
                    r"bank|banking|paypal|payment|wallet",
                    url.lower()
                )
            )
        ),

        "update_keyword": int(
            bool(
                re.search(
                    r"update|confirm|recover|password",
                    url.lower()
                )
            )
        ),

        # Subdomain count
        "subdomain_count": max(
            len(domain.split(".")) - 2,
            0
        )
    }

    return features


# ============================================================
# 5. CREATE FEATURE DATAFRAME
# ============================================================

feature_data = df[url_column].apply(extract_features)

X = pd.DataFrame(feature_data.tolist())

y = df[label_column]


# ============================================================
# 6. CLEAN LABELS
# ============================================================

y = pd.to_numeric(y, errors="coerce")

valid_rows = y.notna()

X = X.loc[valid_rows]
y = y.loc[valid_rows]

y = y.astype(int)


print("\nFeatures Used:")
print(X.columns.tolist())

print("\nLabel Distribution:")
print(y.value_counts())


# ============================================================
# 7. TRAIN / TEST SPLIT
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining Samples:", len(X_train))
print("Testing Samples:", len(X_test))


# ============================================================
# 8. RANDOM FOREST MODEL
# ============================================================

model = RandomForestClassifier(
    n_estimators=300,
    max_depth=None,
    random_state=42,
    class_weight="balanced"
)

print("\nTraining Random Forest...")

model.fit(X_train, y_train)


# ============================================================
# 9. MODEL EVALUATION
# ============================================================

y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)

print("\n" + "=" * 60)
print("MODEL RESULTS")
print("=" * 60)

print(f"\nAccuracy: {accuracy * 100:.2f}%")

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred,
        zero_division=0
    )
)

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))


# ============================================================
# 10. SAVE MODEL
# ============================================================

model_package = {
    "model": model,
    "features": list(X.columns),
    "url_column": url_column,
    "label_column": label_column
}

with open(MODEL_PATH, "wb") as file:
    pickle.dump(model_package, file)


print("\n" + "=" * 60)
print("MODEL SAVED SUCCESSFULLY")
print("=" * 60)

print(f"\nFile created:")
print(MODEL_PATH)

print("\nYou can now use:")
print("models/fake_website_model.pkl")