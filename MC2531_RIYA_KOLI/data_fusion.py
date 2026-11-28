
import pandas as pd

# Load datasets
mapping = pd.read_csv("mapping.csv")
github = pd.read_csv("github_users.csv")
leetcode = pd.read_csv("leetcode_users_new.csv")

# Create normalized matching keys
# This handles differences in capitalization and whitespace.
mapping["github_key"] = (
    mapping["github_username"].str.strip().str.lower()
)
mapping["leetcode_key"] = (
    mapping["leetcode_username"].str.strip().str.lower()
)

github["github_key"] = (
    github["github_username"].str.strip().str.lower()
)

leetcode["leetcode_key"] = (
    leetcode["leetcode_username"].str.strip().str.lower()
)

# Remove individual IDs and duplicate username columns
github_data = github.drop(
    columns=["user_id", "github_username"]
)

leetcode_data = leetcode.drop(
    columns=["user_id", "leetcode_username"]
)

# Add a marker to identify successfully matched LeetCode records
leetcode_data["leetcode_matched"] = True

# Merge mapping with GitHub
fused = mapping.merge(
    github_data,
    on="github_key",
    how="left",
    validate="one_to_one"
)

# Merge with LeetCode
fused = fused.merge(
    leetcode_data,
    on="leetcode_key",
    how="left",
    validate="one_to_one"
)

# Determine LeetCode data availability
fused["leetcode_data_status"] = (
    fused["leetcode_matched"]
    .fillna(False)
    .map({
        True: "Available",
        False: "Unavailable"
    })
)

# Remove temporary matching columns
fused.drop(
    columns=[
        "github_key",
        "leetcode_key",
        "leetcode_matched"
    ],
    inplace=True
)

# Validation
print("\n========== DATA FUSION VALIDATION ==========")

print("Total records:", len(fused))

print(
    "Unique GitHub users:",
    fused["github_username"].nunique()
)

print(
    "Unique LeetCode users:",
    fused["leetcode_username"].nunique()
)

print(
    "GitHub records missing:",
    fused["followers"].isna().sum()
)

print(
    "LeetCode records missing:",
    fused["leetcode_data_status"].eq("Unavailable").sum()
)

print(
    "LeetCode available:",
    fused["leetcode_data_status"].eq("Available").sum()
)

print(
    "LeetCode unavailable:",
    fused["leetcode_data_status"].eq("Unavailable").sum()
)

print(
    "Duplicate fused records:",
    fused["github_username"].duplicated().sum()
)

# Save fused dataset
fused.to_csv("fused_dataset.csv", index=False)

print("\nFused dataset saved successfully!")
print("File: fused_dataset.csv")

print("\nFirst 5 records:")
print(fused.head().to_string(index=False))

print("\n============================================")
