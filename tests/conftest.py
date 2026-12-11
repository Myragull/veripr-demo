"""Shared pytest fixtures."""

import secrets

import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    """An app that uses a fresh database file in a temporary directory."""
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


@pytest.fixture
def client(app):
    """A test client with no one logged in."""
    return app.test_client()


@pytest.fixture
def password():
    """A random password for a test user."""
    return secrets.token_urlsafe(16)


@pytest.fixture
def register_user(client, password):
    """Return a function that registers a user and returns its credentials."""

    def _register(username="alice"):
        credentials = {"username": username, "password": password}
        response = client.post("/register", json=credentials)
        assert response.status_code == 201
        return credentials

    return _register


@pytest.fixture
def login_as(app):
    """Return a function that registers a user and returns a logged-in client."""

    def _login_as(username):
        user_client = app.test_client()
        credentials = {"username": username, "password": secrets.token_urlsafe(16)}
        assert user_client.post("/register", json=credentials).status_code == 201
        assert user_client.post("/login", json=credentials).status_code == 200
        return user_client

    return _login_as


@pytest.fixture
def alice(login_as):
    """A logged-in client for alice."""
    return login_as("alice")


@pytest.fixture
def bob(login_as):
    """A logged-in client for bob."""
    return login_as("bob")
