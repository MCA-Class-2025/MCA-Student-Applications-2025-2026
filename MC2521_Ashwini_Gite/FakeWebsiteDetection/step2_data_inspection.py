
import pandas as pd

# Load the dataset
df = pd.read_csv("data/phishing_features.csv")

# 1. Display dataset information
print("\n--- Dataset Information ---")
df.info()

# 2. Check missing values
print("\n--- Missing Values ---")
print(df.isnull().sum())

# 3. Check duplicate records
print("\n--- Duplicate Records ---")
print("Total duplicates:", df.duplicated().sum())

# 4. Display statistical summary
print("\n--- Statistical Summary ---")
print(df.describe(include="all"))

# 5. Check target column values
print("\n--- Column Names ---")
print(df.columns.tolist())