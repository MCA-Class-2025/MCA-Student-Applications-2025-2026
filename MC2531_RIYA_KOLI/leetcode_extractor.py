
import csv
import time
import requests

INPUT_FILE = "mapping.csv"
OUTPUT_FILE = "leetcode_users_new.csv"
ERROR_FILE = "leetcode_extraction_errors.csv"

URL = "https://leetcode.com/graphql"

QUERY = """
query userProfile($username: String!) {
    matchedUser(username: $username) {
        username
        profile {
            ranking
            reputation
        }
        submitStatsGlobal {
            acSubmissionNum {
                difficulty
                count
            }
        }
    }
}
"""

HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0",
    "Referer": "https://leetcode.com/",
    "Origin": "https://leetcode.com",
    "Accept": "application/json"
}

session = requests.Session()
session.headers.update(HEADERS)


def fetch_leetcode_profile(username):
    payload = {
        "query": QUERY,
        "variables": {"username": username}
    }

    for attempt in range(3):
        try:
            response = session.post(
                URL,
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()

                if result.get("errors"):
                    raise Exception(
                        f"GraphQL error: {result['errors']}"
                    )

                user = result.get("data", {}).get("matchedUser")

                if user is None:
                    raise Exception("LeetCode user not found")

                profile = user.get("profile") or {}
                stats = user.get("submitStatsGlobal") or {}
                counts = stats.get("acSubmissionNum") or []

                solved = {
                    item["difficulty"]: item["count"]
                    for item in counts
                }

                required = ["All", "Easy", "Medium", "Hard"]

                if any(key not in solved for key in required):
                    raise Exception(
                        "Submission statistics incomplete"
                    )

                return {
                    "leetcode_username": user.get("username"),
                    "ranking": profile.get("ranking"),
                    "reputation": profile.get("reputation"),
                    "total_solved": solved["All"],
                    "easy_solved": solved["Easy"],
                    "medium_solved": solved["Medium"],
                    "hard_solved": solved["Hard"]
                }

            if response.status_code in (403, 429):
                if attempt == 2:
                    raise Exception(
                        f"Access restricted: HTTP {response.status_code}"
                    )

                wait = 30 * (attempt + 1)
                print(f"Request restricted. Waiting {wait} seconds...")
                time.sleep(wait)
                continue

            if response.status_code >= 500:
                if attempt == 2:
                    raise Exception(
                        f"Server error: HTTP {response.status_code}"
                    )

                time.sleep(5 * (attempt + 1))
                continue

            raise Exception(
                f"HTTP {response.status_code}: {response.text[:300]}"
            )

        except requests.RequestException as error:
            if attempt == 2:
                raise Exception(f"Network error: {error}")

            time.sleep(5 * (attempt + 1))

    raise Exception("Request failed after retries")


# Read mapping file
with open(INPUT_FILE, "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)
    mappings = list(reader)


records = []
errors = []

# Extract LeetCode data
for user_id, row in enumerate(mappings, start=1):
    username = row["leetcode_username"].strip()

    print(f"\n[{user_id}/{len(mappings)}] Fetching {username}...")

    try:
        data = fetch_leetcode_profile(username)
        data["user_id"] = user_id
        records.append(data)

        print(
            f"SUCCESS: {username} | "
            f"Solved: {data['total_solved']}"
        )

    except Exception as error:
        errors.append({
            "user_id": user_id,
            "leetcode_username": username,
            "error": str(error)
        })

        print(f"FAILED: {username} - {error}")

    time.sleep(2)


# Save successful records
fieldnames = [
    "user_id",
    "leetcode_username",
    "ranking",
    "reputation",
    "total_solved",
    "easy_solved",
    "medium_solved",
    "hard_solved"
]

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(records)


# Save errors separately
error_fields = [
    "user_id",
    "leetcode_username",
    "error"
]

with open(ERROR_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=error_fields)
    writer.writeheader()
    writer.writerows(errors)


# Final summary
print("\n========== LEETCODE EXTRACTION SUMMARY ==========")
print("Total mapped users:", len(mappings))
print("Successfully extracted:", len(records))
print("Failed:", len(errors))
print("Dataset:", OUTPUT_FILE)
print("Error report:", ERROR_FILE)
print("================================================")
