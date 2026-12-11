"""Tests for routes/users.py."""

import pytest

from db import query_one


def test_register_creates_user_with_hashed_password(app, client, password):
    response = client.post("/register", json={"username": "alice", "password": password})
    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "username": "alice"}
    assert password not in response.get_data(as_text=True)
    with app.app_context():
        row = query_one("SELECT password_hash FROM users WHERE username = ?", ("alice",))
    assert row["password_hash"].startswith("pbkdf2_sha256$")
    assert password not in row["password_hash"]


@pytest.mark.parametrize("username", ["alice", "ALICE"])
def test_register_rejects_taken_username(client, register_user, password, username):
    register_user("alice")
    response = client.post("/register", json={"username": username, "password": password})
    assert response.status_code == 400
    assert response.get_json() == {"error": "username already taken"}


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"username": "alice"},
        {"password": "p" * 8},
        {"username": "a", "password": "p" * 8},
        {"username": "alice", "password": "p" * 7},
        {"username": ["alice"], "password": "p" * 8},
        {"username": "alice", "password": 12345678},
        ["alice", "p" * 8],
    ],
)
def test_register_rejects_invalid_input(client, payload):
    response = client.post("/register", json=payload)
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_register_rejects_non_json_body(client):
    response = client.post("/register", data={"username": "alice", "password": "p" * 8})
    assert response.status_code == 400


def test_login_stores_only_user_id_in_session(client, register_user):
    credentials = register_user("alice")
    response = client.post("/login", json=credentials)
    assert response.status_code == 200
    assert response.get_json() == {"id": 1, "username": "alice"}
    with client.session_transaction() as session:
        assert dict(session) == {"user_id": 1}


def test_login_rejects_wrong_password(client, register_user):
    credentials = register_user("alice")
    credentials["password"] += "x"
    response = client.post("/login", json=credentials)
    assert response.status_code == 401
    assert response.get_json() == {"error": "invalid username or password"}
    with client.session_transaction() as session:
        assert "user_id" not in session


def test_login_rejects_unknown_user_with_same_message(client, password):
    response = client.post("/login", json={"username": "nobody", "password": password})
    assert response.status_code == 401
    assert response.get_json() == {"error": "invalid username or password"}


@pytest.mark.parametrize("payload", [{}, {"username": "alice"}, {"username": 1, "password": 2}])
def test_login_rejects_invalid_input(client, payload):
    assert client.post("/login", json=payload).status_code == 400


def test_logout_clears_session(client, register_user):
    client.post("/login", json=register_user("alice"))
    assert client.get("/notes").status_code == 200
    response = client.post("/logout")
    assert response.status_code == 200
    assert response.get_json() == {"message": "logged out"}
    assert client.get("/notes").status_code == 401
