
import os
from pathlib import Path

import pandas as pd
import streamlit as st

import importlib
import database

importlib.reload(database)

create_consent_request = database.create_consent_request
get_consent_status = database.get_consent_status
record_consent = database.record_consent
get_connection = database.get_connection

from rag.llm import generate_response
from utils.research_ai_service import ask_research_ai
from utils.github_service import get_github_profile, get_github_repos
from utils.leetcode_service import get_leetcode_profile


# --------------------------------------------------
# Authentication
# --------------------------------------------------

if not st.session_state.get("logged_in"):
    st.error("Please log in to access Developer Intelligence.")
    st.stop()

user_email = st.session_state.get("user_email")

if not user_email:
    st.error("Your login session is incomplete. Please log in again.")
    st.stop()


# --------------------------------------------------
# Admin configuration
# --------------------------------------------------

def get_admin_emails():
    try:
        configured = st.secrets.get("ADMIN_EMAILS", [])
        if isinstance(configured, str):
            configured = configured.split(",")
        return {str(email).strip().lower() for email in configured if str(email).strip()}
    except Exception:
        configured = os.getenv("ADMIN_EMAILS", "")
        return {email.strip().lower() for email in configured.split(",") if email.strip()}


is_admin = user_email.lower() in get_admin_emails()


# --------------------------------------------------
# Data paths
# --------------------------------------------------

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

GITHUB_CSV = DATA_DIR / "consented_github_users.csv"
LEETCODE_CSV = DATA_DIR / "consented_leetcode_users.csv"
FUSED_CSV = DATA_DIR / "consented_fused_developer_profiles.csv"


def save_unique_record(file_path, record):
    """Save one record per application account email."""
    new_df = pd.DataFrame([record])

    if file_path.exists():
        existing_df = pd.read_csv(file_path)
        existing_df = existing_df[
            existing_df["user_email"].astype(str).str.lower()
            != str(record["user_email"]).lower()
        ]
        new_df = pd.concat([existing_df, new_df], ignore_index=True)

    new_df.to_csv(file_path, index=False)


def read_dataset(file_path):
    if file_path.exists():
        return pd.read_csv(file_path)
    return pd.DataFrame()


# --------------------------------------------------
# Page heading
# --------------------------------------------------

st.title("Developer Intelligence")
st.caption(
    "Participant-controlled GitHub and LeetCode data collection"
)

st.info(
    "Your GitHub and LeetCode permissions are independent. "
    "Only data sources you explicitly approve will be collected. "
    "You may withdraw permission at any time."
)

st.write("Application account:", user_email)


#================================================


#================================================
st.header("1. Developer Data Consent")

st.markdown("""
Please provide your own public GitHub and/or LeetCode username.

**Privacy information:**
- Your application email identifies your account.
- Your profile usernames are provided by you.
- GitHub and LeetCode permissions are requested separately.
- Only approved data sources will be collected.
- Your email address does not independently verify ownership
  of the submitted profiles.
""")

consent = get_consent_status(user_email)

if consent is None:

    st.write(
        "Enter your own public profile usernames to create a consent request."
    )

    github_username = st.text_input(
        "Your GitHub username",
        key="consent_github_username"
    )

    leetcode_username = st.text_input(
        "Your LeetCode username",
        key="consent_leetcode_username"
    )

    if st.button("Create Consent Request"):

        if not github_username.strip() and not leetcode_username.strip():
            st.warning("Enter at least one profile username.")
        else:
            create_consent_request(
                user_email,
                github_username.strip() or None,
                leetcode_username.strip() or None,
            )
            st.success("Consent request created.")
            st.rerun()

else:

    st.write("Review your permissions below.")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("GitHub")
        st.write("Username:", consent["github_username"] or "Not provided")
        st.write("Status:", consent["github_status"].upper())

        if consent["github_status"] == "pending":
            if st.button("Grant GitHub Permission"):
                record_consent(user_email, "github", "granted")
                st.rerun()

            if st.button("Decline GitHub Permission"):
                record_consent(user_email, "github", "declined")
                st.rerun()

        elif st.button("Change GitHub Permission"):
            st.session_state["change_github_consent"] = True

        if st.session_state.get("change_github_consent"):
            if st.button("Confirm GitHub Permission Withdrawal"):
                record_consent(user_email, "github", "declined")
                st.session_state["change_github_consent"] = False
                st.rerun()

    with col2:
        st.subheader("LeetCode")
        st.write("Username:", consent["leetcode_username"] or "Not provided")
        st.write("Status:", consent["leetcode_status"].upper())

        if consent["leetcode_status"] == "pending":
            if st.button("Grant LeetCode Permission"):
                record_consent(user_email, "leetcode", "granted")
                st.rerun()

            if st.button("Decline LeetCode Permission"):
                record_consent(user_email, "leetcode", "declined")
                st.rerun()

        elif st.button("Change LeetCode Permission"):
            st.session_state["change_leetcode_consent"] = True

        if st.session_state.get("change_leetcode_consent"):
            if st.button("Confirm LeetCode Permission Withdrawal"):
                record_consent(user_email, "leetcode", "declined")
                st.session_state["change_leetcode_consent"] = False
                st.rerun()


# --------------------------------------------------
# Permission-controlled collection
# --------------------------------------------------

st.divider()
st.header("2. Data Collection")

consent = get_consent_status(user_email)

if consent is None:
    st.warning("Create a consent request first.")

else:

    github_allowed = consent["github_status"] == "granted"
    leetcode_allowed = consent["leetcode_status"] == "granted"

    if not github_allowed and not leetcode_allowed:
        st.warning(
            "No data will be collected until at least one permission is granted."
        )

    if st.button(
        "Collect Permitted Data",
        disabled=not (github_allowed or leetcode_allowed)
    ):

        github_record = None
        leetcode_record = None

        # GitHub collection
        if github_allowed:

            gh_username = consent["github_username"]

            if not gh_username:
                st.error("GitHub username is missing.")
                st.stop()

            with st.spinner("Fetching permitted GitHub data..."):

                profile = get_github_profile(gh_username)

                if not profile:
                    st.error("Could not retrieve the GitHub profile.")
                    st.stop()

                repos = get_github_repos(gh_username) or []

                languages = {}

                for repo in repos:
                    language = repo.get("language")
                    if language:
                        languages[language] = languages.get(language, 0) + 1

                top_languages = sorted(
                    languages.items(),
                    key=lambda item: item[1],
                    reverse=True
                )[:5]

                github_record = {
                    "user_email": user_email,
                    "github_username": gh_username,
                    "followers": profile.get("followers", 0),
                    "public_repos": profile.get("public_repos", 0),
                    "top_languages": ", ".join(
                        language for language, count in top_languages
                    ),
                }

                save_unique_record(GITHUB_CSV, github_record)

                st.success("Permitted GitHub data collected.")

        # LeetCode collection
        if leetcode_allowed:

            lc_username = consent["leetcode_username"]

            if not lc_username:
                st.error("LeetCode username is missing.")
                st.stop()

            with st.spinner("Fetching permitted LeetCode data..."):

                lc_data = get_leetcode_profile(lc_username)

                matched_user = (
                    lc_data.get("data", {}).get("matchedUser")
                    if lc_data else None
                )

                if not matched_user:
                    st.error("Could not retrieve the LeetCode profile.")
                    st.stop()

                stats = matched_user["submitStatsGlobal"]["acSubmissionNum"]

                solved = {
                    item["difficulty"]: item["count"]
                    for item in stats
                }

                leetcode_record = {
                    "user_email": user_email,
                    "leetcode_username": lc_username,
                    "total_solved": solved.get("All", 0),
                    "easy_solved": solved.get("Easy", 0),
                    "medium_solved": solved.get("Medium", 0),
                    "hard_solved": solved.get("Hard", 0),
                    "ranking": matched_user.get("profile", {}).get("ranking", 0),
                }

                save_unique_record(LEETCODE_CSV, leetcode_record)

                st.success("Permitted LeetCode data collected.")

        # Fusion only when both permissions and both records are available
        if github_record and leetcode_record:

            fused_record = {
                **github_record,
                **{
                    key: value
                    for key, value in leetcode_record.items()
                    if key not in ("user_email",)
                },
                "fusion_anchor_key": "application_user_email",
                "transparency_notice": (
                    "Both data sources were collected under separate "
                    "participant permissions. Profile ownership has not "
                    "been independently verified."
                ),
            }

            save_unique_record(FUSED_CSV, fused_record)

            st.success("Fused profile created.")

            prompt = f"""
            Analyze this developer profile.

            GitHub:
            {github_record}

            LeetCode:
            {leetcode_record}

            Provide:
            1. Skill assessment
            2. Strengths
            3. Areas for improvement
            4. Learning roadmap
            5. Suggested projects

            Keep the report concise.
            """

            with st.spinner("Generating AI career report..."):
                report = generate_response(prompt)

            st.subheader("AI Career Report")
            st.write(report)


# --------------------------------------------------
# Admin-only dataset access
# --------------------------------------------------

st.divider()
st.header("3. Research Dataset Administration")

if not is_admin:

    st.info(
        "Raw and fused research datasets are restricted to administrators."
    )

else:

    st.success("Administrator access verified.")

    # Show consent status records
    st.subheader("Participant Consent Register")

    conn = get_connection()

    consent_df = pd.read_sql_query(
        """
        SELECT participant_email,
               github_username,
               leetcode_username,
               github_status,
               leetcode_status,
               created_at,
               updated_at
        FROM consent_requests
        """,
        conn
    )

    conn.close()

    st.dataframe(consent_df, use_container_width=True)

    datasets = [
        ("GitHub", GITHUB_CSV),
        ("LeetCode", LEETCODE_CSV),
        ("Fused", FUSED_CSV),
    ]

    for label, file_path in datasets:

        st.subheader(f"{label} Dataset")

        df = read_dataset(file_path)

        if df.empty:
            st.info(f"No consent-based {label} records yet.")
        else:
            st.dataframe(df, use_container_width=True)

            st.download_button(
                label=f"Download {label} CSV",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name=file_path.name,
                mime="text/csv",
                key=f"download_{label.lower()}",
            )

    
    # --------------------------------------------------
    # Research Dataset AI Assistant
    # --------------------------------------------------

    st.divider()

    st.subheader("4. Research Dataset AI Assistant")

    st.write(
        "Ask questions about the collected GitHub "
        "and LeetCode developer dataset."
    )

    research_question = st.text_area(
        "Enter your research question",
        placeholder=(
            "Example: Which programming language "
            "is most common in our dataset?"
        ),
        key="research_ai_question"
    )

    if st.button(
        "Analyze Research Dataset",
        key="analyze_research_dataset"
    ):

        if not research_question.strip():

            st.warning("Please enter a question.")

        else:

            with st.spinner(
                "Analyzing dataset with Qwen AI..."
            ):

                answer = ask_research_ai(
                    research_question
                )

                st.session_state[
                    "research_ai_answer"
                ] = answer

    if st.session_state.get("research_ai_answer"):

        st.markdown("### AI Research Answer")

        st.markdown(
            st.session_state["research_ai_answer"]
        )

