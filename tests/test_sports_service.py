"""Unit tests for SportsAPIService normalization, caching, and Gemini prompt construction."""

from __future__ import annotations

from types import SimpleNamespace

from backend.services.gemini_service import GeminiSportsAssistant
from backend.services.sports_api import SportsAPIService


def test_espn_event_normalization():
    raw = {
        "events": [
            {
                "id": "401",
                "name": "Manchester City vs Liverpool",
                "date": "2026-12-06T17:30:00Z",
                "competitions": [
                    {
                        "venue": {"fullName": "Etihad Stadium"},
                        "status": {"type": {"state": "in", "shortDetail": "72'"}},
                        "competitors": [
                            {"homeAway": "home", "score": "2", "team": {"displayName": "Manchester City", "abbreviation": "MCI"}},
                            {"homeAway": "away", "score": "2", "team": {"displayName": "Liverpool", "abbreviation": "LIV"}},
                        ],
                    }
                ],
            }
        ]
    }
    matches = SportsAPIService._normalize_espn_events(raw, "football", "English Premier League")
    assert len(matches) == 1
    m = matches[0]
    assert m["state"] == "live"
    assert m["home"]["name"] == "Manchester City"
    assert m["home"]["score"] == "2"
    assert m["away"]["name"] == "Liverpool"
    assert m["venue"] == "Etihad Stadium"


def test_gemini_language_detection_and_prompt_guardrails():
    assert GeminiSportsAssistant.detect_language("Explain football rules.", "auto") == "en"
    assert GeminiSportsAssistant.detect_language("ಕ್ರಿಕೆಟ್ ನಿಯಮಗಳನ್ನು ವಿವರಿಸಿ", "auto") == "kn"
    assert GeminiSportsAssistant.detect_language("Explain cricket", "kn") == "kn"

    prompt = GeminiSportsAssistant.build_system_instruction(
        sport_category="cricket",
        resolved_language="kn",
        live_context="[LIVE SPORTS API SNAPSHOT]\n- IND 180/3",
    )
    assert "Cricket" in prompt
    assert "Kannada" in prompt
    assert "NEVER fabricate" in prompt
    assert "IND 180/3" in prompt


def test_sports_api_handles_network_failure_gracefully(monkeypatch):
    cfg = SimpleNamespace(
        LIVE_CACHE_TTL=60,
        METADATA_CACHE_TTL=300,
        THESPORTSDB_API_KEY="123",
        CRICAPI_KEY="",
        PANDASCORE_API_KEY="",
    )
    service = SportsAPIService(cfg)

    def fail_get(*args, **kwargs):
        import requests
        raise requests.ConnectionError("offline")

    monkeypatch.setattr(service.session, "get", fail_get)
    res = service.get_live_scores("formula1")
    assert res["matches"] == []
    assert res["warnings"]
