
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Load dataset
df = pd.read_csv("fused_dataset.csv")

# Output folder
OUTPUT_DIR = "EDA/visualizations"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Use only available LeetCode records for LeetCode plots
leetcode = df[df["leetcode_data_status"] == "Available"].copy()

sns.set_theme(style="whitegrid")

# ------------------------------------------------
# 1. Programming Language Distribution
# ------------------------------------------------

language_counts = df["primary_language"].value_counts()

plt.figure(figsize=(12, 7))
sns.barplot(
    x=language_counts.values,
    y=language_counts.index
)
plt.title("Primary Programming Language Distribution")
plt.xlabel("Number of Developers")
plt.ylabel("Programming Language")
plt.tight_layout()
plt.savefig(
    f"{OUTPUT_DIR}/01_programming_languages.png",
    dpi=300
)
plt.close()


# ------------------------------------------------
# 2. Distribution of LeetCode Problems Solved
# ------------------------------------------------

plt.figure(figsize=(10, 6))
sns.histplot(
    data=leetcode,
    x="total_solved",
    bins=20,
    kde=True
)
plt.title("Distribution of LeetCode Problems Solved")
plt.xlabel("Total Problems Solved")
plt.ylabel("Number of Developers")
plt.tight_layout()
plt.savefig(
    f"{OUTPUT_DIR}/02_leetcode_distribution.png",
    dpi=300
)
plt.close()


# ------------------------------------------------
# 3. LeetCode Difficulty Comparison
# ------------------------------------------------

difficulty_data = leetcode[
    ["easy_solved", "medium_solved", "hard_solved"]
].melt(
    var_name="Difficulty",
    value_name="Problems Solved"
)

difficulty_data["Difficulty"] = (
    difficulty_data["Difficulty"]
    .str.replace("_solved", "", regex=False)
    .str.capitalize()
)

plt.figure(figsize=(9, 6))
sns.boxplot(
    data=difficulty_data,
    x="Difficulty",
    y="Problems Solved"
)
plt.title("LeetCode Problems by Difficulty")
plt.xlabel("Difficulty")
plt.ylabel("Problems Solved")
plt.tight_layout()
plt.savefig(
    f"{OUTPUT_DIR}/03_difficulty_boxplot.png",
    dpi=300
)
plt.close()


# ------------------------------------------------
# 4. GitHub Repositories vs LeetCode Solved
# ------------------------------------------------

plt.figure(figsize=(10, 6))
sns.scatterplot(
    data=leetcode,
    x="public_repos",
    y="total_solved",
    alpha=0.75
)
plt.title("GitHub Public Repositories vs LeetCode Problems Solved")
plt.xlabel("Number of Public Repositories")
plt.ylabel("Total LeetCode Problems Solved")
plt.tight_layout()
plt.savefig(
    f"{OUTPUT_DIR}/04_github_vs_leetcode.png",
    dpi=300
)
plt.close()


# ------------------------------------------------
# 5. Correlation Heatmap
# ------------------------------------------------

numeric_columns = [
    "followers",
    "following",
    "public_repos",
    "account_age_days",
    "total_stars",
    "total_forks",
    "ranking",
    "reputation",
    "total_solved",
    "easy_solved",
    "medium_solved",
    "hard_solved"
]

correlation = df[numeric_columns].corr()

plt.figure(figsize=(13, 10))
sns.heatmap(
    correlation,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    linewidths=0.5
)
plt.title("GitHub and LeetCode Feature Correlation")
plt.tight_layout()
plt.savefig(
    f"{OUTPUT_DIR}/05_correlation_heatmap.png",
    dpi=300
)
plt.close()


print("\n========== VISUALIZATION SUMMARY ==========")
print("1. Programming language distribution")
print("2. LeetCode solved questions distribution")
print("3. LeetCode difficulty boxplot")
print("4. GitHub vs LeetCode scatter plot")
print("5. Correlation heatmap")
print("\nAll graphs saved in:", OUTPUT_DIR)
print("===========================================")

