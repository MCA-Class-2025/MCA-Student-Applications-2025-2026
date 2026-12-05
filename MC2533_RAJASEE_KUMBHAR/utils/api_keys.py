import os
import json
import hmac
import hashlib
import secrets
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

KEYS_FILE = "api_keys.json"
ANALYTICS_FILE = os.getenv("NOTICESENSE_API_ANALYTICS", "api_usage_analytics.json")


def _hash_key(raw_key: str) -> str:
    """Return a SHA-256 hex digest for storing API keys safely at rest."""
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


def _get_env_api_keys():
    """
    Read active API keys configured via environment variables (.env).
    Supports NOTICESENSE_API_KEY (single) and NOTICESENSE_API_KEYS (comma-separated).
    """
    load_dotenv(override=False)
    keys = []
    primary = os.getenv("NOTICESENSE_API_KEY", "").strip()
    if primary:
        keys.append(primary)
    extra = os.getenv("NOTICESENSE_API_KEYS", "").strip()
    if extra:
        for item in extra.split(","):
            token = item.strip()
            if token and token not in keys:
                keys.append(token)
    return keys


def load_api_keys():
    """
    Load managed API key metadata from api_keys.json (hashed at rest)
    and include a redacted reference for any key configured in .env.
    """
    keys = {}
    if os.path.exists(KEYS_FILE):
        try:
            with open(KEYS_FILE, "r", encoding="utf-8") as f:
                keys = json.load(f)
        except Exception as e:
            print(f"Error loading API keys: {e}")
            keys = {}

    env_keys = _get_env_api_keys()
    for idx, env_key in enumerate(env_keys, start=1):
        env_id = f"env_key_{idx}"
        keys[env_id] = {
            "label": f"Environment Key #{idx} (.env)",
            "prefix": f"{env_key[:9]}..." if len(env_key) >= 9 else "env...",
            "created_at": "Managed via .env",
            "status": "active",
            "source": "env"
        }

    return keys


def save_api_keys(keys):
    """
    Persist non-env API key records to api_keys.json.
    """
    to_save = {k: v for k, v in keys.items() if v.get("source") != "env"}
    try:
        with open(KEYS_FILE, "w", encoding="utf-8") as f:
            json.dump(to_save, f, indent=4)
    except Exception as e:
        print(f"Error saving API keys: {e}")


def generate_api_key(label):
    """
    Generate a new API key, store only its SHA-256 hash in api_keys.json,
    and return the plaintext token once.
    """
    keys = load_api_keys()
    new_key = f"NSAI_{secrets.token_hex(16)}"
    key_hash = _hash_key(new_key)

    keys[key_hash] = {
        "label": label,
        "prefix": f"{new_key[:9]}...",
        "created_at": datetime.now().isoformat(),
        "status": "active",
        "source": "store"
    }

    save_api_keys(keys)
    return new_key


def revoke_api_key(key_id):
    """
    Revoke a stored API key (by hash or legacy key id).
    Environment-managed keys must be rotated in .env.
    """
    keys = load_api_keys()
    if key_id in keys and keys[key_id].get("source") != "env":
        keys[key_id]["status"] = "revoked"
        keys[key_id]["revoked_at"] = datetime.now().isoformat()
        save_api_keys(keys)
        return True
    hashed = _hash_key(key_id)
    if hashed in keys and keys[hashed].get("source") != "env":
        keys[hashed]["status"] = "revoked"
        keys[hashed]["revoked_at"] = datetime.now().isoformat()
        save_api_keys(keys)
        return True
    return False


def validate_api_key(key):
    """
    Validate an incoming API key against .env credentials first,
    then against active hashed entries in api_keys.json.
    """
    if not key or not isinstance(key, str):
        return False

    # 1. Check .env-configured credentials (constant-time comparison)
    for env_key in _get_env_api_keys():
        if hmac.compare_digest(key, env_key):
            return True

    # 2. Check hashed entries in api_keys.json
    if not os.path.exists(KEYS_FILE):
        return False
    try:
        with open(KEYS_FILE, "r", encoding="utf-8") as f:
            stored = json.load(f)
    except Exception:
        return False

    key_hash = _hash_key(key)
    if key_hash in stored:
        return stored[key_hash].get("status") == "active"

    return False


def load_analytics():
    """
    Load request analytics logs.
    """
    if not os.path.exists(ANALYTICS_FILE):
        save_analytics([])
        return []
    try:
        with open(ANALYTICS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading analytics: {e}")
        return []


def save_analytics(logs):
    """
    Save analytics logs.
    """
    try:
        with open(ANALYTICS_FILE, "w", encoding="utf-8") as f:
            json.dump(logs, f, indent=4)
    except Exception as e:
        print(f"Error saving analytics: {e}")


def log_api_request(key, endpoint, method, status_code):
    """
    Append an API request entry to the analytics log (redacting the key).
    """
    logs = load_analytics()

    redacted_key = "N/A"
    if key and isinstance(key, str) and key.startswith("NSAI_"):
        redacted_key = f"{key[:9]}..."

    entry = {
        "timestamp": datetime.now().isoformat(),
        "api_key": redacted_key,
        "endpoint": endpoint,
        "method": method,
        "status_code": status_code
    }

    logs.append(entry)
    save_analytics(logs)
