import pandas as pd

original = pd.read_excel(
    "data/scamshield_dataset.xlsx"
)

api = pd.read_csv(
    "data/api_dataset.csv"
)

fused = pd.read_csv(
    "data/fused_dataset.csv"
)

print("================================")
print("DATA FUSION VALIDATION")
print("================================")

print("\nOriginal records:")
print(len(original))

print("\nAPI records:")
print(len(api))

print("\nFused records:")
print(len(fused))

print("\nOriginal duplicate IDs:")
print(original["ID"].duplicated().sum())

print("\nDuplicate API evidence records:")
print(api.duplicated(subset=["ID", "API_Name"]).sum())

print("\nAPI evidence rows per analysis:")
print(api.groupby("ID")["API_Name"].count())
print("\nFused duplicate rows:")
print(fused.duplicated().sum())

original_ids = set(original["ID"])
api_ids = set(api["ID"])

print("\nMatching records:")
print(len(original_ids.intersection(api_ids)))

print("\nUnmatched original records:")
print(len(original_ids - api_ids))

print("\nAPI-only records:")
print(len(api_ids - original_ids))

print("\nMissing API values:")
print(api.isnull().sum())

print("\nVALIDATION COMPLETED")