import pandas as pd
import os

ORIGINAL = "data/scamshield_dataset.xlsx"
API_FILE = "data/api_dataset.csv"
OUTPUT = "data/fused_dataset.csv"

original = pd.read_excel(ORIGINAL)
api = pd.read_csv(API_FILE)

print("Original records:", len(original))
print("API records:", len(api))

# URL is used as the common attribute
fused = pd.merge(
    original,
    api,
    on=["ID", "URL"],
    how="left",
    suffixes=("_original", "_api")
)

fused.to_csv(
    OUTPUT,
    index=False
)

print("\n================================")
print("DATA FUSION COMPLETED")
print("================================")

print("Fused records:", len(fused))
print("Fused columns:", len(fused.columns))
print("Saved:", OUTPUT)