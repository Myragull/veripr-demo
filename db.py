"""SQLite connection handling, table creation and small query helpers."""

import sqlite3

from flask import current_app, g

SCHEMA = (
    """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE COLLATE NOCASE,
        password_hash TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
        title TEXT NOT NULL,
        body TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_notes_user_id ON notes (user_id)",
)


def get_db() -> sqlite3.Connection:
    """Return the connection for the current app context, opening it if needed."""
    if "db" not in g:
        connection = sqlite3.connect(current_app.config["DATABASE"])
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        g.db = connection
    return g.db


def close_db(exception: BaseException | None = None) -> None:
    """Close the connection for the current app context, if one was opened."""
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db() -> None:
    """Create the tables and index if they do not exist yet."""
    connection = get_db()
    with connection:
        for statement in SCHEMA:
            connection.execute(statement)


def query_one(sql: str, params: tuple = ()) -> sqlite3.Row | None:
    """Run a query with bound parameters and return the first row, or None."""
    return get_db().execute(sql, params).fetchone()


def query_all(sql: str, params: tuple = ()) -> list[sqlite3.Row]:
    """Run a query with bound parameters and return all rows."""
    return get_db().execute(sql, params).fetchall()


def execute(sql: str, params: tuple = ()) -> sqlite3.Cursor:
    """Run a data-changing statement with bound parameters and commit it.

    The transaction is rolled back if the statement fails.
    """
    connection = get_db()
    with connection:
        return connection.execute(sql, params)
