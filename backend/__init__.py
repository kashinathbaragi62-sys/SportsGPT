"""Flask application factory for Sportify AI."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request

from backend.auth import auth_bp
from backend.config import Config
from backend.database import Database
from backend.routes.chat import chat_bp
from backend.routes.main import main_bp
from backend.routes.sports import sports_bp
from backend.services.gemini_service import GeminiSportsAssistant
from backend.services.sports_api import SportsAPIService


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    """Create and configure the Sportify AI Flask application."""
    base_dir = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        template_folder=str(base_dir / "frontend" / "templates"),
        static_folder=str(base_dir / "frontend" / "static"),
        static_url_path="/static",
    )

    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=14)
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    class _CfgView:
        def __init__(self, mapping: dict[str, Any]) -> None:
            self._m = mapping

        def __getattr__(self, item: str) -> Any:
            return self._m.get(item)

    cfg_view = _CfgView(app.config)

    db = Database(
        sqlite_path=app.config["SQLITE_PATH"],
        database_url=app.config.get("DATABASE_URL", ""),
    )
    db.init_db()

    app.extensions["db"] = db
    app.extensions["sports_api"] = SportsAPIService(cfg_view)
    app.extensions["gemini"] = GeminiSportsAssistant(cfg_view)

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(sports_bp)

    @app.errorhandler(404)
    def handle_404(err):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Endpoint not found."}), 404
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(500)
    def handle_500(err):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Internal server error."}), 500
        return jsonify({"error": "Unexpected server error."}), 500

    return app
