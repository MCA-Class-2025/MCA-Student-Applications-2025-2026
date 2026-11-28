import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("NEWS_API_KEY")
BASE_URL = "https://newsapi.org/v2/everything"


def fetch_financial_news(query="stock market OR finance OR economy", page_size=50):

    if not API_KEY:
        raise ValueError("NewsAPI key missing in .env")

    params = {
        "q": query,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": page_size,
        "apiKey": API_KEY
    }

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()
    data = response.json()

    if data.get("status") != "ok":
        raise ValueError(data.get("message", "NewsAPI request failed"))

    articles = []

    for article in data.get("articles", []):
        articles.append({
            "source": (article.get("source") or {}).get("name"),
            "author": article.get("author"),
            "title": article.get("title"),
            "description": article.get("description"),
            "url": article.get("url"),
            "published_at": article.get("publishedAt"),
            "content": article.get("content")
        })

    return pd.DataFrame(articles)


if __name__ == "__main__":

    print("Connecting to NewsAPI...")

    try:
        news_df = fetch_financial_news()

        print("\nNEWSAPI CONNECTED SUCCESSFULLY!")
        print("\nLatest Financial News:")

        if not news_df.empty:
            print(news_df[["source", "title", "published_at"]].head(5))
        else:
            print("No articles returned.")

        os.makedirs("data/raw", exist_ok=True)

        news_df.to_csv(
            "data/raw/financial_news.csv",
            index=False
        )

        print(f"\nTotal articles: {len(news_df)}")
        print("News data saved successfully!")

    except Exception as e:
        print("\nNEWSAPI ERROR:", e)