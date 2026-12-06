"""Sports knowledge catalog and live sports feeds API endpoints."""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request

from backend.data.sports_catalog import (
    FEATURED_QUESTIONS,
    KANNADA_QUICK_QUESTIONS,
    SPORTS_BY_ID,
    SPORTS_CATALOG,
    get_sport_summary_list,
)

sports_bp = Blueprint("sports", __name__, url_prefix="/api/sports")


@sports_bp.get("")
def list_sports():
    return jsonify(
        {
            "sports": get_sport_summary_list(),
            "featured_questions": FEATURED_QUESTIONS,
            "kannada_questions": KANNADA_QUICK_QUESTIONS,
        }
    )


@sports_bp.get("/live")
def live_scores():
    sport = request.args.get("sport", "all").strip().lower()
    league = request.args.get("league", "").strip() or None
    service = current_app.extensions["sports_api"]
    return jsonify(service.get_live_scores(sport=sport, league=league))


@sports_bp.get("/standings")
def standings():
    sport = request.args.get("sport", "football").strip().lower()
    league = request.args.get("league", "").strip() or None
    service = current_app.extensions["sports_api"]
    return jsonify(service.get_standings(sport=sport, league=league))


@sports_bp.get("/search")
def search_players_teams():
    query = request.args.get("q", "").strip()
    if len(query) < 2:
        return jsonify({"error": "Please enter at least 2 characters to search."}), 400

    service = current_app.extensions["sports_api"]
    api_results = service.search_entities(query)

    q_lower = query.lower()
    catalog_matches = []
    for sp in SPORTS_CATALOG:
        for player in sp.get("famous_players", []):
            if q_lower in player["name"].lower() or q_lower in player["country"].lower():
                catalog_matches.append(
                    {
                        "name": player["name"],
                        "country": player["country"],
                        "sport": sp["name"],
                        "sport_id": sp["id"],
                        "highlight": player["highlight"],
                    }
                )

    api_results["legends"] = catalog_matches[:8]
    return jsonify(api_results)


@sports_bp.get("/<sport_id>")
def get_sport_detail(sport_id: str):
    sport = SPORTS_BY_ID.get(sport_id.lower().strip())
    if not sport:
        return jsonify({"error": f"Sport '{sport_id}' not found."}), 404
    return jsonify({"sport": sport})
