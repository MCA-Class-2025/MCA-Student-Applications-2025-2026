
import os
import requests
import pandas as pd
from datetime import date, timedelta


BASE_URL = "https://api.frankfurter.dev/v1"


def fetch_forex_data(base_currency="USD", target_currency="INR"):

    end_date = date.today()
    start_date = end_date - timedelta(days=30)

    url = f"{BASE_URL}/{start_date}..{end_date}"

    params = {
        "base": base_currency,
        "symbols": target_currency
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()

    records = []

    for exchange_date, rates in data.get("rates", {}).items():
        records.append({
            "date": exchange_date,
            "base_currency": base_currency,
            "target_currency": target_currency,
            "exchange_rate": rates.get(target_currency)
        })

    return pd.DataFrame(records)


if __name__ == "__main__":

    print("Connecting to Frankfurter...")

    try:
        forex_df = fetch_forex_data()

        if forex_df.empty:
            raise ValueError("No forex records returned.")

        print("\nFRANKFURTER CONNECTED SUCCESSFULLY!")
        print("\nLatest Forex Data:")
        print(forex_df.tail())

        os.makedirs("data/raw", exist_ok=True)

        forex_df.to_csv(
            "data/raw/forex_USD_INR.csv",
            index=False
        )

        print(f"\nTotal records: {len(forex_df)}")
        print("Forex data saved successfully!")

    except Exception as e:
        print("\nFRANKFURTER API ERROR:", e)
