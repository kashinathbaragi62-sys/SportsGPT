"""AI chatbot & conversation history API endpoints."""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request

from backend.auth import get_identity_context
from backend.data.sports_catalog import SPORTS_BY_ID
from backend.services.gemini_service import GeminiAPIError, GeminiConfigError

chat_bp = Blueprint("chat", __name__, url_prefix="/api/chat")


def _derive_title(text: str) -> str:
    cleaned = " ".join((text or "").strip().split())
    if len(cleaned) <= 48:
        return cleaned or "New Sports Chat"
    return cleaned[:45].rstrip() + "..."


@chat_bp.get("/conversations")
def list_conversations():
    db = current_app.extensions["db"]
    user_id, guest_token = get_identity_context()
    conversations = db.list_conversations(user_id=user_id, guest_token=guest_token)
    return jsonify({"conversations": conversations})


@chat_bp.post("/conversations")
def create_conversation():
    db = current_app.extensions["db"]
    user_id, guest_token = get_identity_context()
    payload = request.get_json(silent=True) or {}

    sport_category = (payload.get("sport_category") or "all").strip().lower()
    if sport_category != "all" and sport_category not in SPORTS_BY_ID:
        sport_category = "all"

    language = (payload.get("language") or "auto").strip().lower()
    if language not in {"auto", "en", "kn"}:
        language = "auto"

    title = (payload.get("title") or "New Sports Chat").strip()[:80]
    conv = db.create_conversation(
        user_id=user_id,
        guest_token=guest_token,
        title=title,
        sport_category=sport_category,
        language=language,
    )
    return jsonify({"conversation": conv}), 201


@chat_bp.get("/conversations/<conv_id>")
def get_conversation(conv_id: str):
    db = current_app.extensions["db"]
    user_id, guest_token = get_identity_context()
    conv = db.get_conversation(conv_id, user_id=user_id, guest_token=guest_token)
    if not conv:
        return jsonify({"error": "Conversation not found."}), 404
    messages = db.get_messages(conv_id)
    return jsonify({"conversation": conv, "messages": messages})


@chat_bp.patch("/conversations/<conv_id>")
def update_conversation(conv_id: str):
    db = current_app.extensions["db"]
    user_id, guest_token = get_identity_context()
    conv = db.get_conversation(conv_id, user_id=user_id, guest_token=guest_token)
    if not conv:
        return jsonify({"error": "Conversation not found."}), 404

    payload = request.get_json(silent=True) or {}
    sport_category = payload.get("sport_category")
    if sport_category is not None:
        sport_category = sport_category.strip().lower()
        if sport_category != "all" and sport_category not in SPORTS_BY_ID:
            sport_category = conv["sport_category"]

    language = payload.get("language")
    if language is not None:
        language = language.strip().lower()
        if language not in {"auto", "en", "kn"}:
            language = conv["language"]

    title = payload.get("title")
    if title is not None:
        title = title.strip()[:80] or conv["title"]

    db.update_conversation(conv_id, title=title, sport_category=sport_category, language=language)
    updated = db.get_conversation(conv_id, user_id=user_id, guest_token=guest_token)
    return jsonify({"conversation": updated})


@chat_bp.post("/conversations/<conv_id>/clear")
def clear_conversation(conv_id: str):
    db = current_app.extensions["db"]
    user_id, guest_token = get_identity_context()
    cleared = db.clear_conversation_messages(conv_id, user_id=user_id, guest_token=guest_token)
    if not cleared:
        return jsonify({"error": "Conversation not found."}), 404
    conv = db.get_conversation(conv_id, user_id=user_id, guest_token=guest_token)
    return jsonify({"cleared": True, "conversation": conv})


@chat_bp.delete("/conversations/<conv_id>")
def delete_conversation(conv_id: str):
    db = current_app.extensions["db"]
    user_id, guest_token = get_identity_context()
    deleted = db.delete_conversation(conv_id, user_id=user_id, guest_token=guest_token)
    if not deleted:
        return jsonify({"error": "Conversation not found."}), 404
    return jsonify({"deleted": True})


@chat_bp.post("/send")
def send_message():
    db = current_app.extensions["db"]
    gemini = current_app.extensions["gemini"]
    sports_api = current_app.extensions["sports_api"]
    user_id, guest_token = get_identity_context()

    payload = request.get_json(silent=True) or {}
    raw_message = (payload.get("message") or "").strip()
    if not raw_message:
        return jsonify({"error": "Message cannot be empty."}), 400
    if len(raw_message) > 4000:
        return jsonify({"error": "Message is too long (maximum 4,000 characters)."}), 400

    sport_category = (payload.get("sport_category") or "all").strip().lower()
    if sport_category != "all" and sport_category not in SPORTS_BY_ID:
        sport_category = "all"

    language = (payload.get("language") or "auto").strip().lower()
    if language not in {"auto", "en", "kn"}:
        language = "auto"

    conv_id = (payload.get("conversation_id") or "").strip() or None
    conv = None
    if conv_id:
        conv = db.get_conversation(conv_id, user_id=user_id, guest_token=guest_token)
        if not conv:
            return jsonify({"error": "Conversation not found."}), 404
    else:
        conv = db.create_conversation(
            user_id=user_id,
            guest_token=guest_token,
            title=_derive_title(raw_message),
            sport_category=sport_category,
            language=language,
        )
        conv_id = conv["id"]

    history = db.get_messages(conv_id, limit=20)
    live_context, live_sources = sports_api.build_live_context_for_chat(raw_message, sport_category)

    try:
        ai_result = gemini.generate_reply(
            user_message=raw_message,
            history=history,
            sport_category=sport_category,
            language=language,
            live_context=live_context,
        )
    except GeminiConfigError as exc:
        return (
            jsonify(
                {
                    "error": str(exc),
                    "code": "AI_NOT_CONFIGURED",
                    "conversation": conv,
                }
            ),
            503,
        )
    except GeminiAPIError as exc:
        return (
            jsonify(
                {
                    "error": str(exc),
                    "code": "AI_UNAVAILABLE",
                    "conversation": conv,
                }
            ),
            502,
        )

    user_msg = db.add_message(
        conv_id,
        role="user",
        content=raw_message,
        metadata={"sport_category": sport_category, "language": language},
    )
    assistant_msg = db.add_message(
        conv_id,
        role="assistant",
        content=ai_result["text"],
        metadata={
            "model": ai_result["model"],
            "language": ai_result["language"],
            "sport_category": sport_category,
            "live_grounded": bool(live_sources),
            "live_sources": live_sources,
        },
    )

    new_title = _derive_title(raw_message) if conv.get("title") in ("New Sports Chat", "") else None
    db.update_conversation(
        conv_id,
        title=new_title,
        sport_category=sport_category,
        language=language,
    )
    updated_conv = db.get_conversation(conv_id, user_id=user_id, guest_token=guest_token)

    return jsonify(
        {
            "conversation": updated_conv,
            "user_message": user_msg,
            "assistant_message": assistant_msg,
        }
    )
