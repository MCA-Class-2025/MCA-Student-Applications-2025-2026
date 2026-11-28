
import sqlite3
from datetime import datetime, timezone


DB_PATH = "users.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leetcode_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT UNIQUE,
            leetcode_username TEXT
        )
    """)

    # Separate consent for GitHub and LeetCode
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS consent_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            participant_email TEXT NOT NULL,
            github_username TEXT,
            leetcode_username TEXT,
            github_status TEXT NOT NULL DEFAULT 'pending',
            leetcode_status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            UNIQUE(participant_email)
        )
    """)

    # Audit trail for permission decisions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS consent_audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            participant_email TEXT NOT NULL,
            data_source TEXT NOT NULL,
            decision TEXT NOT NULL,
            decision_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def save_leetcode_username(email, username):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO leetcode_profiles
        (user_email, leetcode_username)
        VALUES (?, ?)
    """, (email, username))

    conn.commit()
    conn.close()


def get_leetcode_username(email):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT leetcode_username
        FROM leetcode_profiles
        WHERE user_email = ?
    """, (email,))

    row = cursor.fetchone()
    conn.close()

    return row[0] if row else None


def create_consent_request(email, github_username=None,
                           leetcode_username=None):
    now = datetime.now(timezone.utc).isoformat()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO consent_requests (
            participant_email,
            github_username,
            leetcode_username,
            github_status,
            leetcode_status,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, 'pending', 'pending', ?, ?)
        ON CONFLICT(participant_email) DO UPDATE SET
            github_username = excluded.github_username,
            leetcode_username = excluded.leetcode_username,
            github_status = 'pending',
            leetcode_status = 'pending',
            updated_at = excluded.updated_at
    """, (email, github_username, leetcode_username, now, now))

    conn.commit()
    conn.close()


def record_consent(email, data_source, decision):
    if data_source not in ("github", "leetcode"):
        raise ValueError("Invalid data source")

    if decision not in ("granted", "declined"):
        raise ValueError("Invalid consent decision")

    now = datetime.now(timezone.utc).isoformat()

    conn = get_connection()
    cursor = conn.cursor()

    column = f"{data_source}_status"

    cursor.execute(
        f"""
        UPDATE consent_requests
        SET {column} = ?, updated_at = ?
        WHERE participant_email = ?
        """,
        (decision, now, email)
    )

    if cursor.rowcount == 0:
        conn.close()
        raise ValueError("No consent request exists for this email")

    cursor.execute("""
        INSERT INTO consent_audit (
            participant_email,
            data_source,
            decision,
            decision_at
        )
        VALUES (?, ?, ?, ?)
    """, (email, data_source, decision, now))

    conn.commit()
    conn.close()


def get_consent_status(email):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT github_username, leetcode_username,
               github_status, leetcode_status
        FROM consent_requests
        WHERE participant_email = ?
    """, (email,))

    row = cursor.fetchone()
    conn.close()

    if not row:
        return None

    return {
        "github_username": row[0],
        "leetcode_username": row[1],
        "github_status": row[2],
        "leetcode_status": row[3]
    }
