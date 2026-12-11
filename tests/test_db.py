"""Tests for db.py."""

import sqlite3

import pytest

from db import close_db, execute, get_db, init_db, query_all, query_one


def add_user(username):
    """Insert a user row directly and return its id."""
    cursor = execute(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        (username, "unused"),
    )
    return cursor.lastrowid


def test_init_db_creates_tables_and_can_run_twice(app):
    with app.app_context():
        init_db()
        rows = query_all("SELECT name FROM sqlite_master WHERE type = ?", ("table",))
        assert {"users", "notes"} <= {row["name"] for row in rows}


def test_get_db_reuses_connection_and_enables_foreign_keys(app):
    with app.app_context():
        assert get_db() is get_db()
        assert query_one("PRAGMA foreign_keys")[0] == 1


def test_close_db_closes_connection(app):
    with app.app_context():
        connection = get_db()
        close_db()
        with pytest.raises(sqlite3.ProgrammingError):
            connection.execute("SELECT 1")
        close_db()


def test_execute_and_query_helpers(app):
    with app.app_context():
        user_id = add_user("alice")
        row = query_one("SELECT id, username FROM users WHERE id = ?", (user_id,))
        assert row["username"] == "alice"
        assert query_one("SELECT id FROM users WHERE id = ?", (user_id + 1,)) is None
        assert len(query_all("SELECT id FROM users")) == 1


def test_parameters_are_stored_as_data(app):
    hostile = "x'); DROP TABLE users; --"
    with app.app_context():
        user_id = add_user(hostile)
        row = query_one("SELECT username FROM users WHERE id = ?", (user_id,))
        assert row["username"] == hostile
        assert len(query_all("SELECT id FROM users")) == 1


def test_usernames_are_unique_ignoring_case(app):
    with app.app_context():
        add_user("alice")
        with pytest.raises(sqlite3.IntegrityError):
            add_user("ALICE")


def test_notes_require_an_existing_user(app):
    with app.app_context():
        with pytest.raises(sqlite3.IntegrityError):
            execute(
                "INSERT INTO notes (user_id, title, body) VALUES (?, ?, ?)",
                (999, "title", "body"),
            )
        assert query_all("SELECT id FROM notes") == []
