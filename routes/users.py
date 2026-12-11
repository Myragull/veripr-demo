"""Routes for registering, logging in and logging out."""

import sqlite3

from flask import Blueprint, jsonify, request, session

from auth import hash_password, verify_password
from db import execute, query_one
from validators import require_json_object, validate_password, validate_username

bp = Blueprint("users", __name__)


@bp.post("/register")
def register():
    """Create a user account from a JSON username and password."""
    data = require_json_object(request.get_json(silent=True))
    username = validate_username(data.get("username"))
    password = validate_password(data.get("password"))
    try:
        cursor = execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, hash_password(password)),
        )
    except sqlite3.IntegrityError:
        return jsonify(error="username already taken"), 400
    return jsonify(id=cursor.lastrowid, username=username), 201


@bp.post("/login")
def login():
    """Check the credentials and store the user's id in the session."""
    data = require_json_object(request.get_json(silent=True))
    username = validate_username(data.get("username"))
    password = validate_password(data.get("password"))
    user = query_one(
        "SELECT id, username, password_hash FROM users WHERE username = ?",
        (username,),
    )
    if user is None:
        # Do the same amount of hashing work so the response time does not
        # reveal whether the username exists.
        hash_password(password)
        return jsonify(error="invalid username or password"), 401
    if not verify_password(password, user["password_hash"]):
        return jsonify(error="invalid username or password"), 401

    session.clear()
    session["user_id"] = user["id"]
    return jsonify(id=user["id"], username=user["username"]), 200


@bp.post("/logout")
def logout():
    """Clear the session."""
    session.clear()
    return jsonify(message="logged out"), 200
