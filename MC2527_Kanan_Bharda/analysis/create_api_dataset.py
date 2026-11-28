import pandas as pd
import os

INPUT_FILE = "data/scamshield_dataset.xlsx"
OUTPUT_FILE = "data/api_dataset.csv"

df = pd.read_excel(INPUT_FILE)

api_columns = [
    "ID",
    "URL",
    "SafeBrowsing_Status",
    "SafeBrowsing_Details",
    "VirusTotal_Status",
    "VirusTotal_Detections",
    "VirusTotal_Ref",
    "AbuseIPDB_Status",
    "AbuseIPDB_IP",
    "AbuseIPDB_Score",
    "AbuseIPDB_Total_Reports",
    "PhishTank_Status",
    "PhishTank_InDatabase",
    "PhishTank_Verified",
    "URLhaus_Status",
    "URLhaus_Threat",
    "URLhaus_URL_Status"
]

available = [
    column for column in api_columns
    if column in df.columns
]

api_df = df[available].copy()

os.makedirs("data", exist_ok=True)

api_df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("================================")
print("API DATASET CREATED")
print("================================")
print("Rows:", len(api_df))
print("Columns:", len(api_df.columns))
print("\nColumns:")
print(list(api_df.columns))
print("\nSaved as:", OUTPUT_FILE)