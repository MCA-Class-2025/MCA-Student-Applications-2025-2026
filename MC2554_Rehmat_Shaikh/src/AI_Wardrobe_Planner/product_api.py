import os
import re
import serpapi
from dotenv import load_dotenv

load_dotenv()


def extract_price(price_text):
    """
    Convert a price string such as
    '₹1,799', '$25.99', '1,499' into a number.
    """

    if price_text is None:
        return None

    if isinstance(price_text, (int, float)):
        return float(price_text)

    price_text = str(price_text)

    # Remove currency symbols and commas
    cleaned = re.sub(r"[^\d.]", "", price_text)

    try:
        return float(cleaned)
    except ValueError:
        return None


def search_products(
    query,
    location="Mumbai, Maharashtra, India",
    max_results=20,
    max_price=None
):
    """
    Search real shopping products using
    SerpApi Google Shopping.
    """

    api_key = os.getenv("SERPAPI_KEY")

    if not api_key:
        raise ValueError(
            "SERPAPI_KEY not found in .env file."
        )

    client = serpapi.Client(
        api_key=api_key
    )

    results = client.search({
        "engine": "google_shopping",
        "q": query,
        "location": location,
        "hl": "en",
        "gl": "in"
    })

    shopping_results = results.get(
        "shopping_results",
        []
    )

    products = []

    for item in shopping_results:

        price_text = item.get(
            "price",
            "Price not available"
        )

        extracted_price = item.get(
            "extracted_price"
        )

        # If SerpApi doesn't provide
        # extracted_price, calculate it ourselves.
        if extracted_price is None:

            extracted_price = extract_price(
                price_text
            )

        product = {
            "title": item.get(
                "title",
                "Unknown Product"
            ),

            "price": price_text,

            "extracted_price": extracted_price,

            "source": item.get(
                "source",
                "Unknown Store"
            ),

            "link": item.get(
                "product_link",
                ""
            ),

            "thumbnail": item.get(
                "thumbnail",
                ""
            ),

            "rating": item.get(
                "rating"
            ),

            "reviews": item.get(
                "reviews"
            )
        }

        products.append(product)


    # ========================================================
    # BUDGET FILTER
    # ========================================================

    if max_price is not None:

        filtered_products = []

        for product in products:

            price = product.get(
                "extracted_price"
            )

            if price is not None:

                if price <= max_price:

                    filtered_products.append(
                        product
                    )

        products = filtered_products


    return products[:max_results]