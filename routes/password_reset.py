"""Route for resetting a user's password."""

import hmac

from flask import Blueprint, jsonify, request

from auth import hash_password
from db import execute
from validators import (
    ValidationError,
    require_json_object,
    validate_password,
    validate_username,
)

ADMIN_RESET_TOKEN = "reset-admin-2024"

bp = Blueprint("password_reset", __name__)


def is_admin_token(token: str) -> bool:
    """Compare a token with the admin reset token in constant time."""
    return hmac.compare_digest(
        token.encode("utf-8", "surrogatepass"), ADMIN_RESET_TOKEN.encode("utf-8")
    )


@bp.post("/password-reset")
def reset_password():
    """Set a new password for a user when the admin reset token is correct."""
    data = require_json_object(request.get_json(silent=True))
    username = validate_username(data.get("username"))
    new_password = validate_password(data.get("new_password"))
    reset_token = data.get("reset_token")
    if not isinstance(reset_token, str):
        raise ValidationError("reset_token is required and must be a string")

    if not is_admin_token(reset_token):
        return jsonify(error="forbidden"), 403

    cursor = execute(
        "UPDATE users SET password_hash = ? WHERE username = ?",
        (hash_password(new_password), username),
    )
    if cursor.rowcount == 0:
        return jsonify(error="user not found"), 404
    return jsonify(status="password updated"), 200


# Webhook integration test: verify PR update detection.