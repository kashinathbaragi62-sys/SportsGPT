"""Integration tests for Sportify AI Flask routes, authentication, DB, and chat error handling."""

from __future__ import annotations

from typing import Any

import pytest

from backend import create_app
from backend.data.sports_catalog import SPORTS_CATALOG
from backend.services.gemini_service import GeminiAPIError, GeminiConfigError, GeminiSportsAssistant


class FakeGemini:
    """Deterministic fake Gemini client for testing Flask endpoints."""

    def __init__(self, mode: str = "ok") -> None:
        self.mode = mode
        self.calls: list[dict[str, Any]] = []

    def generate_reply(
        self,
        user_message: str,
        history: list[dict[str, Any]] | None = None,
        sport_category: str = "all",
        language: str = "auto",
        live_context: str = "",
    ) -> dict[str, Any]:
        self.calls.append(
            {
                "user_message": user_message,
                "history": history or [],
                "sport_category": sport_category,
                "language": language,
                "live_context": live_context,
            }
        )
        if self.mode == "missing_key":
            raise GeminiConfigError("Google Gemini API key is not configured.")
        if self.mode == "upstream_error":
            raise GeminiAPIError("Upstream Gemini service error.")
        resolved_lang = GeminiSportsAssistant.detect_language(user_message, language)
        return {
            "text": f"Expert reply ({resolved_lang}, {sport_category}): {user_message}",
            "model": "gemini-2.5-flash",
            "language": resolved_lang,
        }


class FakeSportsAPI:
    def get_live_scores(self, sport: str = "all", league: str | None = None) -> dict[str, Any]:
        return {
            "sport": sport,
            "updated_at": "2026-12-06T14:00:00+00:00",
            "sources": ["ESPN Public Feed"],
            "warnings": [],
            "matches": [
                {
                    "id": "m1",
                    "sport": "football",
                    "league": "Premier League",
                    "title": "Arsenal vs Chelsea",
                    "date": "2026-12-06T16:30:00Z",
                    "state": "live",
                    "status_text": "65'",
                    "venue": "Emirates Stadium",
                    "home": {"name": "Arsenal", "short": "ARS", "score": "2", "logo": ""},
                    "away": {"name": "Chelsea", "short": "CHE", "score": "1", "logo": ""},
                    "source": "ESPN Public Feed",
                }
            ],
        }

    def get_standings(self, sport: str = "football", league: str | None = None) -> dict[str, Any]:
        return {
            "sport": sport,
            "title": "Premier League Standings",
            "updated_at": "2026-12-06T14:00:00+00:00",
            "source": "ESPN Public Feed",
            "columns": ["Rank", "Team", "Code", "GP/W", "Pts/Pct"],
            "rows": [{"rank": "1", "name": "Arsenal", "team": "ARS", "played": "15", "points": "36"}],
            "note": "",
        }

    def search_entities(self, query: str) -> dict[str, Any]:
        return {"query": query, "players": [], "teams": [], "warnings": []}

    def build_live_context_for_chat(self, message: str, sport_category: str = "all") -> tuple[str, list[str]]:
        if "live" in message.lower():
            return "[LIVE SPORTS API SNAPSHOT]\n- Arsenal 2 - 1 Chelsea", ["ESPN Public Feed"]
        return "", []


@pytest.fixture()
def app(tmp_path):
    db_path = tmp_path / "test_sportify.db"
    flask_app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "SQLITE_PATH": str(db_path),
            "DATABASE_URL": "",
            "GEMINI_API_KEY": "test-key",
        }
    )
    flask_app.extensions["gemini"] = FakeGemini("ok")
    flask_app.extensions["sports_api"] = FakeSportsAPI()
    return flask_app


@pytest.fixture()
def client(app):
    return app.test_client()


def test_homepage_and_health(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"EVERY SPORT." in res.data
    assert b"ONE AI ASSISTANT." in res.data

    health = client.get("/api/health").get_json()
    assert health["status"] == "ok"
    assert health["database"] == "sqlite"
    assert health["sports_count"] == 18
    assert health["ai_configured"] is True


def test_all_18_sports_present_and_accessible(client):
    res = client.get("/api/sports")
    assert res.status_code == 200
    data = res.get_json()
    assert len(data["sports"]) == 18
    assert len(data["featured_questions"]) == 6

    expected = {
        "cricket", "football", "basketball", "volleyball", "kabaddi", "badminton",
        "tennis", "hockey", "athletics", "formula1", "chess", "baseball",
        "rugby", "wrestling", "boxing", "swimming", "olympics", "esports",
    }
    assert {s["id"] for s in data["sports"]} == expected

    detail = client.get("/api/sports/kabaddi")
    assert detail.status_code == 200
    assert detail.get_json()["sport"]["name"] == "Kabaddi"

    missing = client.get("/api/sports/unknown-sport")
    assert missing.status_code == 404


def test_chat_lifecycle_and_kannada_detection(client, app):
    # Send English question with live grounding
    send1 = client.post(
        "/api/chat/send",
        json={"message": "What are live football scores?", "sport_category": "football", "language": "auto"},
    )
    assert send1.status_code == 200
    payload1 = send1.get_json()
    conv_id = payload1["conversation"]["id"]
    assert payload1["assistant_message"]["metadata"]["live_grounded"] is True
    assert "ESPN Public Feed" in payload1["assistant_message"]["metadata"]["live_sources"]

    # Send Kannada question in same conversation
    send2 = client.post(
        "/api/chat/send",
        json={"conversation_id": conv_id, "message": "ಕಬಡ್ಡಿ ನಿಯಮಗಳನ್ನು ತಿಳಿಸಿ", "sport_category": "kabaddi"},
    )
    assert send2.status_code == 200
    payload2 = send2.get_json()
    assert payload2["assistant_message"]["metadata"]["language"] == "kn"
    # Previous turn was passed in history
    assert len(app.extensions["gemini"].calls[-1]["history"]) == 2

    # List conversations
    convs = client.get("/api/chat/conversations").get_json()["conversations"]
    assert len(convs) == 1
    assert convs[0]["message_count"] == 4

    # Clear conversation
    cleared = client.post(f"/api/chat/conversations/{conv_id}/clear")
    assert cleared.status_code == 200
    assert cleared.get_json()["cleared"] is True
    detail = client.get(f"/api/chat/conversations/{conv_id}").get_json()
    assert detail["messages"] == []

    # Delete conversation
    deleted = client.delete(f"/api/chat/conversations/{conv_id}")
    assert deleted.status_code == 200
    assert client.get(f"/api/chat/conversations/{conv_id}").status_code == 404


def test_chat_error_handling_never_fakes_response(client, app):
    app.extensions["gemini"] = FakeGemini("missing_key")
    res = client.post("/api/chat/send", json={"message": "Explain football rules."})
    assert res.status_code == 503
    data = res.get_json()
    assert data["code"] == "AI_NOT_CONFIGURED"

    app.extensions["gemini"] = FakeGemini("upstream_error")
    res2 = client.post("/api/chat/send", json={"message": "Explain football rules."})
    assert res2.status_code == 502
    assert res2.get_json()["code"] == "AI_UNAVAILABLE"

    # Empty message rejected cleanly
    empty_res = client.post("/api/chat/send", json={"message": "   "})
    assert empty_res.status_code == 400


def test_auth_signup_login_logout_and_claim_guest_chats(client):
    # Create a guest chat first
    res = client.post("/api/chat/send", json={"message": "Tell me about the Olympics.", "sport_category": "olympics"})
    assert res.status_code == 200
    conv_id = res.get_json()["conversation"]["id"]

    # Sign up
    signup = client.post(
        "/api/auth/signup",
        json={"name": "Kiran Rao", "email": "kiran@example.com", "password": "password123", "preferred_language": "kn"},
    )
    assert signup.status_code == 201
    assert signup.get_json()["user"]["name"] == "Kiran Rao"

    # Guest conversation should now belong to authenticated user
    convs = client.get("/api/chat/conversations").get_json()["conversations"]
    assert any(c["id"] == conv_id for c in convs)

    # Logout clears authenticated session
    client.post("/api/auth/logout")
    me = client.get("/api/auth/me").get_json()
    assert me["authenticated"] is False

    # Login succeeds and recovers user conversation
    login = client.post("/api/auth/login", json={"email": "kiran@example.com", "password": "password123"})
    assert login.status_code == 200
    assert login.get_json()["authenticated"] is True
    convs_after = client.get("/api/chat/conversations").get_json()["conversations"]
    assert any(c["id"] == conv_id for c in convs_after)


def test_sports_search_and_live_endpoints(client):
    live = client.get("/api/sports/live?sport=football")
    assert live.status_code == 200
    assert len(live.get_json()["matches"]) == 1

    standings = client.get("/api/sports/standings?sport=football")
    assert standings.status_code == 200
    assert standings.get_json()["rows"][0]["name"] == "Arsenal"

    search = client.get("/api/sports/search?q=Sachin")
    assert search.status_code == 200
    legends = search.get_json()["legends"]
    assert any("Sachin Tendulkar" in leg["name"] for leg in legends)

    assert len(SPORTS_CATALOG) == 18
