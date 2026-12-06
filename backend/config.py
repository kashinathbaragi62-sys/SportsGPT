"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

try:
    from dotenv import dotenv_values, load_dotenv
except ImportError:  # pragma: no cover - fallback before dependencies are installed
    dotenv_values = None
    load_dotenv = None


BASE_DIR = Path(__file__).resolve().parent.parent
if load_dotenv is not None:
    load_dotenv(BASE_DIR / ".env")


def resolve_gemini_api_key(config: Any = None) -> str:
    """Resolve GEMINI_API_KEY from config, process env, or live .env file."""
    is_testing = False
    configured = ""
    if isinstance(config, dict):
        is_testing = bool(config.get("TESTING"))
        configured = (config.get("GEMINI_API_KEY") or "").strip()
    elif config is not None:
        is_testing = bool(getattr(config, "TESTING", False))
        configured = (getattr(config, "GEMINI_API_KEY", "") or "").strip()

    if is_testing:
        return configured

    if configured and configured != "your_gemini_api_key_here":
        return configured

    for env_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        val = (os.environ.get(env_name) or "").strip()
        if val and val != "your_gemini_api_key_here":
            return val

    env_path = BASE_DIR / ".env"
    if dotenv_values is not None and env_path.exists():
        values = dotenv_values(env_path)
        for env_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
            val = (values.get(env_name) or "").strip()
            if val and val != "your_gemini_api_key_here":
                return val

    return ""


class Config:
    """Central configuration for Sportify AI Flask application."""

    BASE_DIR = BASE_DIR
    SECRET_KEY = os.environ.get("SECRET_KEY") or "sportify-ai-dev-secret-change-in-prod"
    FLASK_ENV = os.environ.get("FLASK_ENV", "development")
    PORT = int(os.environ.get("PORT", "5000"))

    # Google Gemini API
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
    GEMINI_FALLBACK_MODEL = (
        os.environ.get("GEMINI_FALLBACK_MODEL", "gemini-3.5-flash").strip()
        or "gemini-3.5-flash"
    )

    # Database (SQLite default; PostgreSQL when DATABASE_URL is provided)
    DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
    SQLITE_PATH = os.environ.get(
        "SQLITE_PATH",
        str(BASE_DIR / "instance" / "sportify.db"),
    ).strip()

    # Sports API keys (keyless ESPN/Jolpica/Chess.com/Lichess/TheSportsDB work without extra keys)
    THESPORTSDB_API_KEY = os.environ.get("THESPORTSDB_API_KEY", "123").strip() or "123"
    CRICAPI_KEY = os.environ.get("CRICAPI_KEY", "").strip()
    FOOTBALL_DATA_API_KEY = os.environ.get("FOOTBALL_DATA_API_KEY", "").strip()
    PANDASCORE_API_KEY = os.environ.get("PANDASCORE_API_KEY", "").strip()

    # Cache TTL in seconds
    LIVE_CACHE_TTL = int(os.environ.get("LIVE_CACHE_TTL", "90"))
    METADATA_CACHE_TTL = int(os.environ.get("METADATA_CACHE_TTL", "600"))
