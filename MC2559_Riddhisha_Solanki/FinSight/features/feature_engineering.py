
import os
import numpy as np
import pandas as pd

print("\n===== FINSIGHT MULTI-STOCK FEATURE ENGINEERING =====")

INPUT = "data/processed/master_financial_dataset.csv"
OUTPUT = "data/processed/financial_features.csv"

df = pd.read_csv(INPUT)

df["date"] = pd.to_datetime(df["date"])
df = df.sort_values(["ticker", "date"]).reset_index(drop=True)

def calculate_features(group):

    group = group.sort_values("date").copy()

    # Daily percentage return
    group["daily_return"] = group["close"].pct_change()

    # Moving averages
    group["SMA_20"] = group["close"].rolling(20).mean()
    group["SMA_50"] = group["close"].rolling(50).mean()

    # RSI calculation
    delta = group["close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    group["RSI_14"] = 100 - (100 / (1 + rs))

    # Handle periods with no losses
    group.loc[(avg_loss == 0) & (avg_gain > 0), "RSI_14"] = 100
    group.loc[(avg_gain == 0) & (avg_loss > 0), "RSI_14"] = 0

    # Rolling volatility
    group["volatility_20"] = (
        group["daily_return"].rolling(20).std()
    )

    # Rolling Sharpe-like ratio (not annualized)
    rolling_mean = group["daily_return"].rolling(20).mean()
    group["sharpe_ratio_20"] = (
        rolling_mean / group["volatility_20"].replace(0, np.nan)
    )

    # Price movement features
    group["high_low_pct"] = (
        (group["high"] - group["low"]) / group["close"]
    )

    group["open_close_pct"] = (
        (group["close"] - group["open"]) / group["open"]
    )

    # Volume change
    group["volume_change"] = group["volume"].pct_change()

    # Next-observation return and classification target
    group["next_day_return"] = group["daily_return"].shift(-1)

    group["price_direction"] = np.where(
        group["next_day_return"].notna(),
        (group["next_day_return"] > 0).astype(int),
        np.nan
    )

    return group

# Calculate features separately for each stock
stock_groups = []

for ticker, group in df.groupby("ticker"):
    processed_group = calculate_features(group)
    processed_group["ticker"] = ticker
    stock_groups.append(processed_group)

df = pd.concat(stock_groups, ignore_index=True)
# Remove rows without required indicators or target
required = [
    "daily_return",
    "SMA_20",
    "SMA_50",
    "RSI_14",
    "volatility_20",
    "sharpe_ratio_20",
    "high_low_pct",
    "open_close_pct",
    "volume_change",
    "next_day_return",
    "price_direction"
]

df = df.dropna(subset=required).copy()
df["price_direction"] = df["price_direction"].astype(int)

os.makedirs("data/processed", exist_ok=True)

df.to_csv(OUTPUT, index=False)

print("\n===== FEATURE ENGINEERING SUMMARY =====")
print("Final dataset shape:", df.shape)

print("\nRecords per ticker:")
print(df["ticker"].value_counts())

print("\nTarget distribution:")
print(df["price_direction"].value_counts())

print("\nFeatures created:")
for column in required:
    print("-", column)

print("\nSaved:", OUTPUT)
