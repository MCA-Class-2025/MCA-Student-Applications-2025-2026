from product_api import search_products


print("=" * 70)
print("🛍️ REAL PRODUCT + BUDGET SEARCH TEST")
print("=" * 70)


query = input(
    "\nEnter product to search: "
).strip()


budget = float(
    input(
        "Enter maximum budget in INR: ₹"
    )
)


try:

    products = search_products(
        query=query,
        location="Mumbai, Maharashtra, India",
        max_results=10,
        max_price=budget
    )


    print("\n" + "=" * 70)


    if not products:

        print(
            "❌ No products found within your budget."
        )

        print(
            "\nTry increasing your budget "
            "or changing the product search."
        )


    else:

        print(
            f"✅ Found {len(products)} "
            f"products within ₹{budget:,.2f}"
        )

        print("=" * 70)


        for i, product in enumerate(
            products,
            start=1
        ):

            print(
                f"\n{i}. {product['title']}"
            )

            print(
                f"   💰 Price: "
                f"{product['price']}"
            )

            print(
                f"   🏪 Store: "
                f"{product['source']}"
            )

            if product["rating"]:

                print(
                    f"   ⭐ Rating: "
                    f"{product['rating']}"
                )

            if product["reviews"]:

                print(
                    f"   👥 Reviews: "
                    f"{product['reviews']}"
                )

            if product["link"]:

                print(
                    f"   🔗 Link: "
                    f"{product['link']}"
                )

            print("-" * 70)


except Exception as e:

    print(
        f"\n❌ Product API Error: {e}"
    )