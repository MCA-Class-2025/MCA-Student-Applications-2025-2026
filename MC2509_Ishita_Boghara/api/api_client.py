import json
import os
import requests
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"), override=True)

API_BASE_URL = "http://127.0.0.1:8000"


def get_expected_author(title: str):
    path = os.path.join(BASE_DIR, "dataset", "books_database.json")

    try:
        with open(path, "r", encoding="utf-8") as f:
            books = json.load(f)

        for book in books:
            if book.get("title", "").strip().lower() == title.strip().lower():
                return book.get("author", "")

    except Exception:
        pass

    return ""


def get_book_intelligence(title: str):
    try:
        author = get_expected_author(title)

        api_key = os.getenv("BOOKMUSE_API_KEY")

        if not api_key:
            return {"success": False, "error": "BOOKMUSE_API_KEY is not configured"}

        headers = {"X-API-Key": api_key}

        response = requests.get(
            f"{API_BASE_URL}/api/book/{title}",
            params={"author": author},
            headers=headers,
            timeout=30
        )

        if response.status_code == 200:
            return response.json()

        return {"success": False, "error": f"API returned {response.status_code}"}

    except Exception as e:
        return {"success": False, "error": str(e)}
