import os
from dotenv import load_dotenv

from url_extractor import URLExtractor
from url_haus import URLHaus

load_dotenv()

print("=" * 60)
print("SECURESHARE URL SECURITY TEST")
print("=" * 60)

auth_key = os.getenv("URLHAUS_AUTH_KEY")

if not auth_key:

    print("\nERROR: URLHAUS_AUTH_KEY is not set.")

    print("\nPowerShell:")
    print('$env:URLHAUS_AUTH_KEY="YOUR_KEY_HERE"')

    exit()


extractor = URLExtractor()
urlhaus = URLHaus(auth_key)


question = input("\nEnter text containing a URL: ")

urls = extractor.extract_urls(question)


print("\nExtracted URLs")
print("-" * 40)


if not urls:

    print("No URLs found.")

    exit()


for url in urls:

    print(f"\nURL: {url}")

    result = urlhaus.check_url(url)

    print("Query Status:", result.get("query_status"))


    # ------------------------------------------
    # URL FOUND IN URLHAUS
    # ------------------------------------------

    if result.get("query_status") == "ok":

        print("Status: MALICIOUS")

        print("URL Status:", result.get("url_status"))

        print("Threat:", result.get("threat"))

        print("Host:", result.get("host"))

        print("Date Added:", result.get("date_added"))

        print("Tags:", ", ".join(result.get("tags", [])))


    # ------------------------------------------
    # URL NOT FOUND
    # ------------------------------------------

    elif result.get("query_status") == "no_results":

        print("Status: NOT FOUND IN URLHAUS")

        print(
            "No matching malware URL was found in the URLhaus database."
        )


    # ------------------------------------------
    # ERROR
    # ------------------------------------------

    else:

        print("Status: ERROR")

        print("Message:", result.get("error", result))