"""Tests for config.py."""

import secrets

from config import env_flag, load_config


def test_secret_key_is_read_from_environment(monkeypatch):
    key = secrets.token_hex(32)
    monkeypatch.setenv("SECRET_KEY", key)
    assert load_config()["SECRET_KEY"] == key


def test_secret_key_is_random_when_not_set(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    first = load_config()["SECRET_KEY"]
    second = load_config()["SECRET_KEY"]
    assert len(first) == 64
    assert first != second


def test_empty_secret_key_is_replaced_with_random_one(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "")
    assert len(load_config()["SECRET_KEY"]) == 64


def test_database_path_from_environment_and_default(monkeypatch, tmp_path):
    monkeypatch.delenv("DATABASE_PATH", raising=False)
    assert load_config()["DATABASE"] == "notes.db"
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "other.db"))
    assert load_config()["DATABASE"] == str(tmp_path / "other.db")


def test_cookie_defaults_and_no_debug(monkeypatch):
    monkeypatch.delenv("SESSION_COOKIE_SECURE", raising=False)
    config = load_config()
    assert config["SESSION_COOKIE_HTTPONLY"] is True
    assert config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert config["SESSION_COOKIE_SECURE"] is False
    assert not config.get("DEBUG")


def test_secure_cookie_can_be_turned_on(monkeypatch):
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "true")
    assert load_config()["SESSION_COOKIE_SECURE"] is True


def test_env_flag(monkeypatch):
    for value in ("1", "true", "YES", " on "):
        monkeypatch.setenv("SOME_FLAG", value)
        assert env_flag("SOME_FLAG") is True
    for value in ("", "0", "false", "no", "maybe"):
        monkeypatch.setenv("SOME_FLAG", value)
        assert env_flag("SOME_FLAG") is False
    monkeypatch.delenv("SOME_FLAG")
    assert env_flag("SOME_FLAG") is False
