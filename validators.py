"""Validation helpers for data sent by clients."""

import re

USERNAME_PATTERN = re.compile(r"[A-Za-z0-9_.-]{3,32}")
PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128
TITLE_MAX_LENGTH = 200
BODY_MAX_LENGTH = 10_000


class ValidationError(ValueError):
    """Raised when client data is missing or invalid."""


def _require_string(value, field: str) -> str:
    """Check that a required field is present and is a string."""
    if value is None:
        raise ValidationError(f"{field} is required")
    if not isinstance(value, str):
        raise ValidationError(f"{field} must be a string")
    return value


def require_json_object(data) -> dict:
    """Check that the parsed request body is a JSON object."""
    if not isinstance(data, dict):
        raise ValidationError("request body must be a JSON object")
    return data


def validate_username(value) -> str:
    """Return the username if it is 3 to 32 letters, digits, '.', '_' or '-'."""
    username = _require_string(value, "username")
    if not USERNAME_PATTERN.fullmatch(username):
        raise ValidationError(
            "username must be 3 to 32 characters: letters, digits, '.', '_' or '-'"
        )
    return username


def validate_password(value) -> str:
    """Return the password if its length is within the allowed range."""
    password = _require_string(value, "password")
    if not PASSWORD_MIN_LENGTH <= len(password) <= PASSWORD_MAX_LENGTH:
        raise ValidationError(
            f"password must be {PASSWORD_MIN_LENGTH} to {PASSWORD_MAX_LENGTH} characters"
        )
    return password


def validate_title(value) -> str:
    """Return the title without surrounding whitespace; it must not be empty."""
    title = _require_string(value, "title").strip()
    if not title:
        raise ValidationError("title must not be empty")
    if len(title) > TITLE_MAX_LENGTH:
        raise ValidationError(f"title must be at most {TITLE_MAX_LENGTH} characters")
    return title


def validate_body(value) -> str:
    """Return the note body; it may be empty but must not be too long."""
    body = _require_string(value, "body")
    if len(body) > BODY_MAX_LENGTH:
        raise ValidationError(f"body must be at most {BODY_MAX_LENGTH} characters")
    return body
