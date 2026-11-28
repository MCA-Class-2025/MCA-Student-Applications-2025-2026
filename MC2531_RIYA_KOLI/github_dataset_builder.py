
import csv
import os
import time
import requests
from datetime import datetime, timezone

INPUT_FILE = "mapping.csv"
OUTPUT_FILE = "github_users_new.csv"
ERROR_FILE = "github_extraction_errors.csv"

TOKEN = os.getenv("GITHUB_TOKEN")

if not TOKEN:
    raise SystemExit(
        "ERROR: GITHUB_TOKEN not found. Set it in PowerShell first."
    )

session = requests.Session()
session.headers.update({
    "Accept": "application/vnd.github+json",
    "Authorization": f"Bearer {TOKEN}",
    "User-Agent": "MCA-LLM-Project"
})


def github_get(url, params=None):
    """Make a GitHub API request with retry handling."""

    for attempt in range(5):
        try:
            response = session.get(
                url, params=params, timeout=30
            )

            if response.status_code == 200:
                return response.json()

            if response.status_code == 404:
                raise Exception("Account or resource not found (404)")

            if response.status_code in (403, 429):
                retry_after = response.headers.get("Retry-After")
                remaining = response.headers.get(
                    "X-RateLimit-Remaining"
                )
                reset = response.headers.get("X-RateLimit-Reset")

                if remaining == "0" and reset:
                    wait = max(
                        1, int(reset) - int(time.time()) + 2
                    )
                elif retry_after:
                    wait = int(retry_after)
                else:
                    wait = 60

                if attempt == 4:
                    raise Exception(
                        f"API restriction after retries: "
                        f"{response.status_code} - {response.text[:300]}"
                    )

                print(f"API restriction. Waiting {wait} seconds...")
                time.sleep(wait)
                continue

            if response.status_code >= 500:
                if attempt == 4:
                    raise Exception(
                        f"GitHub server error: {response.status_code}"
                    )
                time.sleep(2 ** attempt)
                continue

            raise Exception(
                f"HTTP {response.status_code}: {response.text[:300]}"
            )

        except requests.RequestException as error:
            if attempt == 4:
                raise Exception(f"Network error: {error}")
            time.sleep(2 ** attempt)

    raise Exception("Request failed after retries")


def calculate_account_age(created_at):
    created = datetime.fromisoformat(
        created_at.replace("Z", "+00:00")
    )
    today = datetime.now(timezone.utc)
    return (today - created).days


def fetch_repo_statistics(username):
    """Fetch all public repositories and calculate statistics."""

    repos = []
    page = 1

    while True:
        url = f"https://api.github.com/users/{username}/repos"

        page_data = github_get(
            url,
            params={
                "per_page": 100,
                "page": page,
                "type": "owner",
                "sort": "full_name"
            }
        )

        if not isinstance(page_data, list):
            raise Exception("Unexpected repository API response")

        repos.extend(page_data)

        if len(page_data) < 100:
            break

        page += 1

    language_count = {}
    total_stars = 0
    total_forks = 0

    for repo in repos:
        total_stars += repo.get("stargazers_count") or 0
        total_forks += repo.get("forks_count") or 0

        language = repo.get("language")
        if language:
            language_count[language] = (
                language_count.get(language, 0) + 1
            )

    primary_language = (
        max(language_count, key=language_count.get)
        if language_count else "Unknown"
    )

    return primary_language, total_stars, total_forks


def fetch_github_user(username):
    profile = github_get(
        f"https://api.github.com/users/{username}"
    )

    language, stars, forks = fetch_repo_statistics(username)

    return {
        "github_username": profile.get("login"),
        "followers": profile.get("followers", 0),
        "following": profile.get("following", 0),
        "public_repos": profile.get("public_repos", 0),
        "account_age_days": calculate_account_age(
            profile["created_at"]
        ),
        "primary_language": language,
        "total_stars": stars,
        "total_forks": forks
    }


# Main extraction
records = []
errors = []

with open(INPUT_FILE, "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    for user_id, row in enumerate(reader, start=1):
        username = row["github_username"].strip()

        print(
            f"\n[{user_id}] Fetching {username}..."
        )

        try:
            data = fetch_github_user(username)
            data["user_id"] = user_id
            records.append(data)

            print(f"SUCCESS: {username}")

        except Exception as error:
            errors.append({
                "user_id": user_id,
                "github_username": username,
                "error": str(error)
            })

            print(f"FAILED: {username} - {error}")

        time.sleep(1)

# Save successful records to a NEW file
fieldnames = [
    "user_id",
    "github_username",
    "followers",
    "following",
    "public_repos",
    "account_age_days",
    "primary_language",
    "total_stars",
    "total_forks"
]

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(records)

# Save failures separately
with open(ERROR_FILE, "w", newline="", encoding="utf-8") as file:
    error_fields = [
        "user_id",
        "github_username",
        "error"
    ]

    writer = csv.DictWriter(file, fieldnames=error_fields)
    writer.writeheader()
    writer.writerows(errors)

print("\n========== EXTRACTION SUMMARY ==========")
print("Total mapped users:", len(records) + len(errors))
print("Successfully extracted:", len(records))
print("Failed:", len(errors))
print("Dataset:", OUTPUT_FILE)
print("Error report:", ERROR_FILE)
print("========================================")
