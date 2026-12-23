"""Application factory and entry point for the notes API."""

from flask import Flask, json, jsonify
from werkzeug.exceptions import HTTPException

import db
from config import load_config
from routes import notes, password_reset, users
from validators import ValidationError


def create_app(test_config: dict | None = None) -> Flask:
    """Create the Flask app, register its routes and make sure the tables exist.

    Values in test_config override the settings read from the environment.
    """
    app = Flask(__name__)
    app.config.update(load_config())
    if test_config is not None:
        app.config.update(test_config)

    app.teardown_appcontext(db.close_db)
    app.register_blueprint(users.bp)
    app.register_blueprint(notes.bp)
    app.register_blueprint(password_reset.bp)
    register_error_handlers(app)

    with app.app_context():
        db.init_db()
    return app


def register_error_handlers(app: Flask) -> None:
    """Answer errors with short JSON messages instead of HTML or tracebacks."""

    @app.errorhandler(ValidationError)
    def handle_validation_error(error: ValidationError):
        return jsonify(error=str(error)), 400

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException):
        # Keep the status code and headers such as Allow, but replace the body.
        response = error.get_response()
        response.data = json.dumps({"error": error.name.lower()})
        response.content_type = "application/json"
        return response

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        app.logger.exception("Unhandled error while processing a request")
        return jsonify(error="internal server error"), 500


if __name__ == "__main__":
    create_app().run(debug=False)
