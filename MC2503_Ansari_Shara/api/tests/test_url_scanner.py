import os
from dotenv import load_dotenv

from database import Database
from url_scanner import URLScanner

load_dotenv()


print("=" * 60)
print("SECURESHARE URL SECURITY SCANNER")
print("=" * 60)


# ==========================================
# URLhaus Authentication
# ==========================================

auth_key = os.getenv("URLHAUS_AUTH_KEY")

if not auth_key:

    print("\nERROR: URLHAUS_AUTH_KEY is not set.")

    print("\nPowerShell:")
    print('$env:URLHAUS_AUTH_KEY="YOUR_KEY_HERE"')

    exit()


# ==========================================
# Initialize
# ==========================================

db = Database()
scanner = URLScanner(auth_key)


# ==========================================
# Select User
# ==========================================

username = input("\nEnter username: ").strip()


files = db.get_user_files(username)


if not files:

    print(f"\nNo files found for user: {username}")

    exit()


print(f"\nScanning files belonging to: {username}")
print("-" * 60)


# ==========================================
# Scan Files
# ==========================================

results = []


for file in files:

    print(f"\nScanning: {file['file_name']}")

    result = scanner.scan_file(file)

    results.append(result)

    print(f"URLs found: {len(result['urls'])}")

    if result["malicious_urls"]:

        print("MALICIOUS URLs FOUND:")

        for item in result["malicious_urls"]:

            print(f"  URL: {item['url']}")
            print(f"  Threat: {item['threat']}")

    elif result["urls"]:

        print("No URLhaus-listed malicious URLs found.")

    else:

        print("No URLs found in this file.")


# ==========================================
# Summary
# ==========================================

summary = scanner.create_summary(results)


print("\n")
print("=" * 60)
print("URL SECURITY SUMMARY")
print("=" * 60)

print(f"User: {username}")
print(f"Files Scanned: {summary['total_files']}")
print(f"Files Containing URLs: {summary['files_with_urls']}")
print(f"Total URLs Found: {summary['total_urls']}")
print(f"Malicious URLs: {summary['malicious_urls']}")
print(f"URLs Not Found in URLhaus: {summary['not_found_urls']}")
print(f"URLhaus Errors: {summary['error_urls']}")


# ==========================================
# Malicious URL Details
# ==========================================

if summary["malicious_details"]:

    print("\nMALICIOUS URLs")
    print("-" * 60)

    for item in summary["malicious_details"]:

        print(f"\nFile: {item['file_name']}")
        print(f"URL: {item['url']}")
        print(f"Status: {item['status']}")
        print(f"Threat: {item['threat']}")
        print(f"Host: {item['host']}")

else:

    print("\nNo URLhaus-listed malicious URLs were found.")