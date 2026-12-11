# Notes API

A small JSON API for personal notes. Users register, log in, and then create,
list, read, update and delete their own notes. Built with Flask and SQLite.

## Install

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12. From this folder, in PowerShell:

```powershell
uv venv --python 3.12
uv pip install -r requirements.txt
```

## Run

```powershell
$env:SECRET_KEY = .venv\Scripts\python -c "import secrets; print(secrets.token_hex(32))"
.venv\Scripts\python app.py
```

The API listens on http://127.0.0.1:5000. This uses Flask's built-in
development server.

Settings are read from environment variables:

| Variable                | Default         | Meaning                                         |
|-------------------------|-----------------|-------------------------------------------------|
| `SECRET_KEY`            | random per run  | Signs the session cookie. Set it so logins survive restarts. |
| `DATABASE_PATH`         | `notes.db`      | Path of the SQLite database file.               |
| `SESSION_COOKIE_SECURE` | off             | Set to `true` when the app is served over HTTPS. |

## Endpoints

All request bodies are JSON. Notes endpoints need a logged-in session cookie.

| Method | Path          | Body                    | Success |
|--------|---------------|-------------------------|---------|
| POST   | `/register`   | `username`, `password`  | 201     |
| POST   | `/login`      | `username`, `password`  | 200     |
| POST   | `/logout`     |                         | 200     |
| GET    | `/notes`      |                         | 200     |
| POST   | `/notes`      | `title`, `body`         | 201     |
| GET    | `/notes/<id>` |                         | 200     |
| PUT    | `/notes/<id>` | `title`, `body`         | 200     |
| DELETE | `/notes/<id>` |                         | 200     |

Usernames are 3 to 32 letters, digits, `.`, `_` or `-`. Passwords are 8 to 128
characters. Titles are 1 to 200 characters and bodies up to 10,000.

Errors come back as `{"error": "..."}` with status 400 (invalid input),
401 (not logged in or wrong credentials) or 404 (no such note for this user).

## Test

```powershell
.venv\Scripts\python -m pytest
```
