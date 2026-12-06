"""Main page and health endpoints for Sportify AI."""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify, render_template

from backend.config import resolve_gemini_api_key
from backend.data.sports_catalog import SPORTS_CATALOG

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    ai_configured = bool(resolve_gemini_api_key(current_app.config))
    return render_template("index.html", ai_configured=ai_configured)


@main_bp.get("/api/health")
def health():
    db = current_app.extensions["db"]
    cfg = current_app.config
    ai_configured = bool(resolve_gemini_api_key(cfg))
    return jsonify(
        {
            "status": "ok",
            "app": "Sportify AI",
            "database": db.backend_name,
            "ai_configured": ai_configured,
            "gemini_model": cfg.get("GEMINI_MODEL"),
            "sports_count": len(SPORTS_CATALOG),
            "optional_keys": {
                "cricapi": bool((cfg.get("CRICAPI_KEY") or "").strip()),
                "football_data": bool((cfg.get("FOOTBALL_DATA_API_KEY") or "").strip()),
                "pandascore": bool((cfg.get("PANDASCORE_API_KEY") or "").strip()),
            },
        }
    )
