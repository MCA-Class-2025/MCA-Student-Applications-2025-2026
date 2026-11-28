import pandas as pd

df = pd.read_csv("data/phishing_features.csv")

print(df.head())
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])