
import pandas as pd
from pathlib import Path

from rag.llm import generate_response


# --------------------------------------------------
# Dataset Configuration
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = PROJECT_DIR / "fused_dataset.csv"


# --------------------------------------------------
# Load Research Dataset
# --------------------------------------------------

def load_research_dataset():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH)

    if df.empty:
        raise ValueError("The research dataset is empty.")

    return df


# --------------------------------------------------
# Generate Dataset Context
# --------------------------------------------------

def generate_dataset_context(df):

    available = df[
        df["leetcode_data_status"] == "Available"
    ]

    context = []

    context.append(
        f"Total developer records: {len(df)}"
    )

    context.append(
        f"Available LeetCode profiles: {len(available)}"
    )

    context.append(
        f"Unavailable LeetCode profiles: "
        f"{len(df) - len(available)}"
    )

    # Programming language distribution
    language_counts = (
        df["primary_language"]
        .value_counts()
    )

    context.append("\nPROGRAMMING LANGUAGE DISTRIBUTION:")
    context.append(language_counts.to_string())

    # Numerical statistics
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

    context.append("\nNUMERICAL STATISTICS:")

    context.append(
        df[numeric_columns].describe().round(2).to_string()
    )

    # Top GitHub developers
    github_metrics = [
        ("followers", "TOP DEVELOPERS BY FOLLOWERS"),
        ("public_repos", "TOP DEVELOPERS BY PUBLIC REPOSITORIES"),
        ("total_stars", "TOP DEVELOPERS BY GITHUB STARS"),
        ("total_forks", "TOP DEVELOPERS BY GITHUB FORKS")
    ]

    for column, heading in github_metrics:

        top = df.nlargest(
            5, column
        )[
            ["github_username", column]
        ]

        context.append(f"\n{heading}:")
        context.append(top.to_string(index=False))

    # Top LeetCode developers
    lc_metrics = [
        ("total_solved", "TOP DEVELOPERS BY TOTAL SOLVED"),
        ("easy_solved", "TOP DEVELOPERS BY EASY SOLVED"),
        ("medium_solved", "TOP DEVELOPERS BY MEDIUM SOLVED"),
        ("hard_solved", "TOP DEVELOPERS BY HARD SOLVED")
    ]

    for column, heading in lc_metrics:

        top = available.nlargest(
            5, column
        )[
            ["leetcode_username", column]
        ]

        context.append(f"\n{heading}:")
        context.append(top.to_string(index=False))

    # Best LeetCode rankings (lower is better)
    best_rankings = (
        available.nsmallest(5, "ranking")
        [["leetcode_username", "ranking"]]
    )

    context.append(
        "\nTOP 5 LEETCODE RANKINGS (LOWER IS BETTER):"
    )

    context.append(
        best_rankings.to_string(index=False)
    )

    return "\n".join(context)


# --------------------------------------------------
# Research Dataset AI Assistant
# --------------------------------------------------

def ask_research_ai(question):

    if not question or not question.strip():
        return "Please enter a question."

    try:

        df = load_research_dataset()

        dataset_context = generate_dataset_context(df)

        prompt = f"""
You are a Research Data Analyst.

You are analyzing a real dataset containing
GitHub and LeetCode developer information.

STRICT INSTRUCTIONS:

1. Answer using ONLY the supplied dataset context.
2. Never invent usernames, numbers or statistics.
3. Do not assume missing values are zero.
4. LeetCode analysis includes only available profiles
   unless explicitly stated otherwise.
5. Explain numerical results in simple language.
6. If the information is unavailable, say so.
7. Distinguish correlation from causation.
8. LeetCode ranking is better when the number is lower.
9. Do not claim that primary_language represents
   complete programming proficiency.
10. Keep the answer clear and concise.

DATASET CONTEXT:

{dataset_context}

USER QUESTION:

{question}

Provide a data-supported answer.
"""

        answer = generate_response(prompt)

        return answer

    except Exception as e:

        return f"Research AI Error: {str(e)}"
