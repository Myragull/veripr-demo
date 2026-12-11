"""Tests for routes/notes.py."""

import pytest

from db import execute
from routes import notes

NOTE ={"title": "Shopping", "body": "milk and eggs"}


def create(client, note):
    """Create a note through the API and return it."""
    response = client.post("/notes", json=note)
    assert response.status_code == 201
    return response.get_json()


@pytest.mark.parametrize(
    "method, url",
    [("get", "/notes"), ("post", "/notes"), ("get", "/notes/1"),
     ("put", "/notes/1"), ("delete", "/notes/1")],
)
def test_routes_require_login(client, method, url):
    response = getattr(client, method)(url, json=NOTE)
    assert response.status_code == 401
    assert response.get_json() == {"error": "login required"}


def test_list_is_empty_then_create_and_get_note(alice):
    response = alice.get("/notes")
    assert response.status_code == 200
    assert response.get_json() == []

    note = create(alice, {"title": "  Shopping ", "body": "milk and eggs"})
    assert note["title"] == "Shopping"
    assert note["body"] == "milk and eggs"
    assert set(note) == {"id", "title", "body", "created_at", "updated_at"}
    response = alice.get(f"/notes/{note['id']}")
    assert response.status_code == 200
    assert response.get_json() == note


@pytest.mark.parametrize(
    "payload",
    [{}, {"title": "x"}, {"body": "x"}, {"title": "   ", "body": ""},
     {"title": "t" * 201, "body": ""}, {"title": "x", "body": 5}, ["x", "y"]],
)
def test_create_rejects_invalid_input(alice, payload):
    response = alice.post("/notes", json=payload)
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_rejects_non_json_body(alice):
    assert alice.post("/notes", data=NOTE).status_code == 400


def test_list_shows_only_own_notes(alice, bob):
    first = create(alice, NOTE)
    second = create(alice, {"title": "Ideas", "body": ""})
    create(bob, {"title": "Bob's note", "body": "private"})
    assert alice.get("/notes").get_json() == [first, second]
    assert [note["title"] for note in bob.get("/notes").get_json()] == ["Bob's note"]


def test_update_note(alice):
    note = create(alice, NOTE)
    response = alice.put(f"/notes/{note['id']}", json={"title": "New", "body": "text"})
    assert response.status_code == 200
    assert response.get_json()["title"] == "New"
    assert alice.get(f"/notes/{note['id']}").get_json()["body"] == "text"


def test_update_rejects_invalid_input(alice):
    note = create(alice, NOTE)
    response = alice.put(f"/notes/{note['id']}", json={"title": "", "body": "x"})
    assert response.status_code == 400
    assert alice.get(f"/notes/{note['id']}").get_json() == note


def test_update_returns_404_if_note_is_deleted_before_it_is_read_back(alice, monkeypatch):
    note = create(alice, NOTE)
    real_find_note = notes.find_note

    def delete_then_find(note_id):
        execute("DELETE FROM notes WHERE id = ?", (note_id,))
        found = real_find_note(note_id)
        assert found is None
        return found

    monkeypatch.setattr(notes, "find_note", delete_then_find)
    response = alice.put(f"/notes/{note['id']}", json={"title": "New", "body": "text"})
    assert response.status_code == 404
    assert response.get_json() == {"error": "note not found"}


def test_delete_note(alice):
    note = create(alice, NOTE)
    response = alice.delete(f"/notes/{note['id']}")
    assert response.status_code == 200
    assert alice.get(f"/notes/{note['id']}").status_code == 404
    assert alice.get("/notes").get_json() == []


@pytest.mark.parametrize("note_id", [999, 2**63 - 1, 2**63, 10**20])
def test_missing_note_returns_404(alice, note_id):
    assert alice.get(f"/notes/{note_id}").status_code == 404
    assert alice.put(f"/notes/{note_id}", json=NOTE).status_code == 404
    assert alice.delete(f"/notes/{note_id}").status_code == 404


def test_user_cannot_read_change_or_delete_another_users_note(alice, bob):
    note = create(alice, NOTE)
    url = f"/notes/{note['id']}"

    for response in (
        bob.get(url),
        bob.put(url, json={"title": "Hacked", "body": "changed"}),
        bob.delete(url),
    ):
        assert response.status_code == 404
        assert response.get_json() == {"error": "note not found"}

    assert alice.get(url).get_json() == note
