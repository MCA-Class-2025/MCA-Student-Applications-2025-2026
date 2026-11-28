
import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("FRED_API_KEY")
BASE_URL = "https://api.stlouisfed.org/fred/series/observations"


def fetch_fred_data(series_id, series_name):

    if not API_KEY:
        raise ValueError("FRED API key missing in .env")

    params = {
        "series_id": series_id,
        "api_key": API_KEY,
        "file_type": "json",
        "sort_order": "asc"
    }

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()
    result = response.json()

    observations = result.get("observations", [])

    if not observations:
        raise ValueError(f"No data returned for {series_id}")

    df = pd.DataFrame(observations)

    df = df[["date", "value"]]
    df["value"] = pd.to_numeric(
        df["value"].replace(".", pd.NA),
        errors="coerce"
    )

    df = df.rename(columns={"value": series_name})

    return df


if __name__ == "__main__":

    print("Connecting to FRED...")

    try:
        # Federal Funds Effective Rate
        interest_rate = fetch_fred_data(
            "DFF",
            "federal_funds_rate"
        )

        # US Unemployment Rate
        unemployment = fetch_fred_data(
            "UNRATE",
            "unemployment_rate"
        )

        economic_data = pd.merge(
            interest_rate,
            unemployment,
            on="date",
            how="outer"
        )

        economic_data = economic_data.sort_values("date")

        os.makedirs("data/raw", exist_ok=True)

        economic_data.to_csv(
            "data/raw/fred_economic_data.csv",
            index=False
        )

        print("\nFRED CONNECTED SUCCESSFULLY!")

        print("\nLatest Economic Data:")
        print(economic_data.tail(5).to_string(index=False))

        print("\nTotal records:", len(economic_data))
        print("\nEconomic data saved successfully!")

    except Exception as e:
        print("\nFRED API ERROR:", e)
