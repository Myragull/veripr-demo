"""Tests for app.py."""

from db import query_all


def test_create_app_applies_overrides_and_creates_tables(app, tmp_path):
    assert app.config["DATABASE"] == str(tmp_path / "test.db")
    assert app.config["TESTING"] is True
    assert app.debug is False
    with app.app_context():
        rows = query_all("SELECT name FROM sqlite_master WHERE type = ?", ("table",))
        assert {"users", "notes"} <= {row["name"] for row in rows}


def test_unknown_url_returns_json_404(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
    assert response.get_json() == {"error": "not found"}


def test_wrong_method_returns_json_405_with_allow_header(client):
    response = client.get("/login")
    assert response.status_code == 405
    assert response.get_json() == {"error": "method not allowed"}
    assert "POST" in response.headers["Allow"]


def test_oversized_body_returns_json_413(client):
    response = client.post(
        "/register", data="x" * (65 * 1024), content_type="application/json"
    )
    assert response.status_code == 413
    assert response.is_json


def test_malformed_json_returns_400(client):
    response = client.post("/register", data="{not json", content_type="application/json")
    assert response.status_code == 400
    assert response.get_json() == {"error": "request body must be a JSON object"}


def test_unexpected_error_returns_generic_500(app):
    @app.get("/fails")
    def fails():
        raise RuntimeError("internal detail that must stay private")

    response = app.test_client().get("/fails")
    assert response.status_code == 500
    assert response.get_json() == {"error": "internal server error"}
    assert b"internal detail" not in response.data
    assert b"Traceback" not in response.data
