
import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("FINNHUB_API_KEY")
BASE_URL = "https://finnhub.io/api/v1"


def fetch_company_data(symbol="AAPL"):

    if not API_KEY:
        raise ValueError("Finnhub API key missing in .env")

    headers = {"X-Finnhub-Token": API_KEY}

    # Company profile
    profile_response = requests.get(
        f"{BASE_URL}/stock/profile2",
        params={"symbol": symbol},
        headers=headers,
        timeout=30
    )

    profile_response.raise_for_status()
    profile = profile_response.json()

    # Live stock quote
    quote_response = requests.get(
        f"{BASE_URL}/quote",
        params={"symbol": symbol},
        headers=headers,
        timeout=30
    )

    quote_response.raise_for_status()
    quote = quote_response.json()

    if not quote or quote.get("c") is None:
        raise ValueError(
            f"No quote data returned for {symbol}: {quote}"
        )

    company = {
        "ticker": symbol,
        "company_name": profile.get("name"),
        "exchange": profile.get("exchange"),
        "industry": profile.get("finnhubIndustry"),
        "country": profile.get("country"),
        "currency": profile.get("currency"),
        "current_price": quote.get("c"),
        "change": quote.get("d"),
        "percentage_change": quote.get("dp"),
        "high": quote.get("h"),
        "low": quote.get("l"),
        "open": quote.get("o"),
        "previous_close": quote.get("pc")
    }

    return company


if __name__ == "__main__":

    print("Connecting to Finnhub...")

    try:
        company = fetch_company_data("AAPL")

        print("\nFINNHUB CONNECTED SUCCESSFULLY!")

        for key, value in company.items():
            print(f"{key}: {value}")

        os.makedirs("data/raw", exist_ok=True)

        pd.DataFrame([company]).to_csv(
            "data/raw/finnhub_AAPL.csv",
            index=False
        )

        print("\nCompany data saved successfully!")

    except Exception as e:
        print("\nFINNHUB API ERROR:", e)
