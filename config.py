"""Application settings, read from environment variables."""

import os
import secrets

TRUE_VALUES = {"1", "true", "yes", "on"}


def env_flag(name: str) -> bool:
    """Return True if the environment variable is set to a true-like value."""
    return os.environ.get(name, "").strip().lower() in TRUE_VALUES


def load_config() -> dict:
    """Build the Flask configuration from the environment.

    SECRET_KEY comes from the environment. If it is missing, a random key is
    generated, so sessions will not survive a restart of the app.
    """
    return {
        "SECRET_KEY": os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        "DATABASE": os.environ.get("DATABASE_PATH") or "notes.db",
        "MAX_CONTENT_LENGTH": 64 * 1024,
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": env_flag("SESSION_COOKIE_SECURE"),
    }
