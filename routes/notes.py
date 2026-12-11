"""Routes for creating, listing, reading, updating and deleting a user's notes."""

from flask import Blueprint, g, jsonify, request, session

from db import execute, query_all, query_one
from validators import require_json_object, validate_body, validate_title

bp = Blueprint("notes", __name__, url_prefix="/notes")

# SQLite stores integers in 64 bits, so no note can have a larger id.
MAX_NOTE_ID = 2**63 - 1


@bp.before_request
def require_login():
    """Reject every notes request with 401 unless a user is logged in."""
    user_id = session.get("user_id")
    if user_id is None:
        return jsonify(error="login required"), 401
    g.user_id = user_id
    return None


def not_found():
    """Return the response used for a missing note or another user's note."""
    return jsonify(error="note not found"), 404


def find_note(note_id: int):
    """Return the logged-in user's note with this id, or None."""
    return query_one(
        """SELECT id, title, body, created_at, updated_at
           FROM notes WHERE id = ? AND user_id = ?""",
        (note_id, g.user_id),
    )


def read_note_fields() -> tuple[str, str]:
    """Validate the JSON body of a create or update request."""
    data = require_json_object(request.get_json(silent=True))
    return validate_title(data.get("title")), validate_body(data.get("body"))


@bp.get("")
def list_notes():
    """List the logged-in user's notes, oldest first."""
    rows = query_all(
        """SELECT id, title, body, created_at, updated_at
           FROM notes WHERE user_id = ? ORDER BY id""",
        (g.user_id,),
    )
    return jsonify([dict(row) for row in rows]), 200


@bp.post("")
def create_note():
    """Create a note from a JSON title and body."""
    title, body = read_note_fields()
    cursor = execute(
        "INSERT INTO notes (user_id, title, body) VALUES (?, ?, ?)",
        (g.user_id, title, body),
    )
    return jsonify(dict(find_note(cursor.lastrowid))), 201


@bp.get("/<int:note_id>")
def get_note(note_id: int):
    """Return one of the logged-in user's notes."""
    if note_id > MAX_NOTE_ID:
        return not_found()
    note = find_note(note_id)
    if note is None:
        return not_found()
    return jsonify(dict(note)), 200


@bp.put("/<int:note_id>")
def update_note(note_id: int):
    """Replace the title and body of one of the logged-in user's notes."""
    title, body = read_note_fields()
    if note_id > MAX_NOTE_ID:
        return not_found()
    cursor = execute(
        """UPDATE notes SET title = ?, body = ?, updated_at = CURRENT_TIMESTAMP
           WHERE id = ? AND user_id = ?""",
        (title, body, note_id, g.user_id),
    )
    if cursor.rowcount == 0:
        return not_found()
    note = find_note(note_id)
    if note is None:
        return not_found()
    return jsonify(dict(note)), 200


@bp.delete("/<int:note_id>")
def delete_note(note_id: int):
    """Delete one of the logged-in user's notes."""
    if note_id > MAX_NOTE_ID:
        return not_found()
    cursor = execute(
        "DELETE FROM notes WHERE id = ? AND user_id = ?", (note_id, g.user_id)
    )
    if cursor.rowcount == 0:
        return not_found()
    return jsonify(message="note deleted"), 200
