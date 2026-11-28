
import os
import time
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")
BASE_URL = "https://www.alphavantage.co/query"

TICKERS = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL"]


def fetch_stock_data(symbol):

    if not API_KEY:
        raise ValueError("Alpha Vantage API key missing in .env")

    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "outputsize": "compact",
        "apikey": API_KEY
    }

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()
    data = response.json()

    if "Error Message" in data:
        raise ValueError(data["Error Message"])

    if "Note" in data or "Information" in data:
        raise ValueError(
            data.get("Note") or data.get("Information")
        )

    time_series = data.get("Time Series (Daily)")

    if not time_series:
        raise ValueError(f"No historical data returned for {symbol}: {data}")

    df = pd.DataFrame.from_dict(
        time_series,
        orient="index"
    )

    df.index = pd.to_datetime(df.index)
    df.index.name = "date"

    df = df.rename(columns={
        "1. open": "open",
        "2. high": "high",
        "3. low": "low",
        "4. close": "close",
        "5. volume": "volume"
    })

    df = df.reset_index()

    for column in ["open", "high", "low", "close", "volume"]:
        df[column] = pd.to_numeric(df[column])

    df["ticker"] = symbol

    return df.sort_values("date").reset_index(drop=True)


def main():

    print("\n===== FINSIGHT MULTI-STOCK DATA COLLECTION =====")

    os.makedirs("data/raw", exist_ok=True)

    all_stocks = []

    for index, symbol in enumerate(TICKERS):

        print(f"\nFetching {symbol}...")

        try:
            stock_df = fetch_stock_data(symbol)

            stock_df.to_csv(
                f"data/raw/alpha_vantage_{symbol}.csv",
                index=False
            )

            all_stocks.append(stock_df)

            print(f"SUCCESS: {symbol}")
            print("Records:", len(stock_df))

        except Exception as error:
            print(f"FAILED: {symbol}")
            print(error)

        # Free-tier rate limits vary. Wait between requests.
        if index < len(TICKERS) - 1:
            time.sleep(15)

    if all_stocks:

        combined_df = pd.concat(
            all_stocks,
            ignore_index=True
        )

        combined_df.to_csv(
            "data/raw/all_stocks.csv",
            index=False
        )

        print("\n===== COLLECTION SUMMARY =====")
        print("Total records:", len(combined_df))
        print("\nRecords per ticker:")
        print(combined_df.groupby("ticker").size())

        print("\nCombined dataset saved:")
        print("data/raw/all_stocks.csv")

    else:
        print("\nNo stock datasets were collected.")


if __name__ == "__main__":
    main()
