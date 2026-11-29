
import os
import pandas as pd

print("\n===== FINSIGHT DATA PREPROCESSING =====")

RAW = "data/raw"
PROCESSED = "data/processed"

os.makedirs(PROCESSED, exist_ok=True)

# 1. Load multi-stock data
stock = pd.read_csv(f"{RAW}/all_stocks.csv")
stock["date"] = pd.to_datetime(stock["date"])
stock["ticker"] = stock["ticker"].astype(str).str.upper()
stock = stock.sort_values(["date", "ticker"])

print("Stock data:", stock.shape)
print("Tickers:", sorted(stock["ticker"].unique()))

# 2. Load FRED economic data
economic = pd.read_csv(f"{RAW}/fred_economic_data.csv")
economic["date"] = pd.to_datetime(economic["date"])

# Prepare each indicator separately, excluding missing observations
fed = economic[["date", "federal_funds_rate"]].dropna()
fed = fed.drop_duplicates("date").sort_values("date")

unemployment = economic[["date", "unemployment_rate"]].dropna()
unemployment = unemployment.drop_duplicates("date").sort_values("date")

# 3. Join latest available economic observations
master = pd.merge_asof(
    stock.sort_values("date"),
    fed,
    on="date",
    direction="backward"
)

master = pd.merge_asof(
    master.sort_values("date"),
    unemployment,
    on="date",
    direction="backward"
)

# 4. Load and join forex data
forex = pd.read_csv(f"{RAW}/forex_USD_INR.csv")
forex["date"] = pd.to_datetime(forex["date"])
forex = forex.drop_duplicates("date").sort_values("date")

master = pd.merge_asof(
    master.sort_values("date"),
    forex[["date", "exchange_rate"]].sort_values("date"),
    on="date",
    direction="backward"
)

# 5. Load financial news separately
news = pd.read_csv(f"{RAW}/financial_news.csv")
news = news.drop_duplicates(subset=["title"], keep="first")

# 6. Save processed datasets
master.to_csv(
    f"{PROCESSED}/master_financial_dataset.csv",
    index=False
)

news.to_csv(
    f"{PROCESSED}/cleaned_financial_news.csv",
    index=False
)

forex.to_csv(
    f"{PROCESSED}/cleaned_forex_data.csv",
    index=False
)

print("\n===== PREPROCESSING SUMMARY =====")
print("Master dataset:", master.shape)

print("\nRecords per ticker:")
print(master["ticker"].value_counts())

print("\nMissing values:")
print(master.isnull().sum())

print("\nSaved successfully:")
print("1. master_financial_dataset.csv")
print("2. cleaned_financial_news.csv")
print("3. cleaned_forex_data.csv")
