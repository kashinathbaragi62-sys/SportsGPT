"""Authentication utilities and Flask blueprint for Sportify AI."""

from __future__ import annotations

import re
import uuid
from typing import Any

from flask import Blueprint, current_app, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def get_identity_context() -> tuple[int | None, str]:
    """Return (user_id, guest_token), creating a persistent guest_token in session if needed."""
    if "guest_token" not in session:
        session["guest_token"] = str(uuid.uuid4())
    user_id = session.get("user_id")
    if isinstance(user_id, int):
        return user_id, session["guest_token"]
    return None, session["guest_token"]


def _serialize_user(user: dict[str, Any] | None) -> dict[str, Any] | None:
    if not user:
        return None
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "preferred_language": user.get("preferred_language", "auto"),
        "created_at": user.get("created_at"),
    }


@auth_bp.get("/me")
def get_current_user():
    db = current_app.extensions["db"]
    user_id, _ = get_identity_context()
    if user_id is None:
        return jsonify({"authenticated": False, "user": None})
    user = db.get_user_by_id(user_id)
    if not user:
        session.pop("user_id", None)
        return jsonify({"authenticated": False, "user": None})
    return jsonify({"authenticated": True, "user": _serialize_user(user)})


@auth_bp.post("/signup")
def signup():
    db = current_app.extensions["db"]
    payload = request.get_json(silent=True) or {}

    name = (payload.get("name") or "").strip()
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    preferred_language = (payload.get("preferred_language") or "auto").strip().lower()
    if preferred_language not in {"auto", "en", "kn"}:
        preferred_language = "auto"

    if len(name) < 2:
        return jsonify({"error": "Please enter your full name (at least 2 characters)."}), 400
    if not EMAIL_RE.match(email):
        return jsonify({"error": "Please enter a valid email address."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400

    if db.get_user_by_email(email):
        return jsonify({"error": "An account with this email already exists. Please log in."}), 409

    password_hash = generate_password_hash(password)
    user = db.create_user(name=name, email=email, password_hash=password_hash, preferred_language=preferred_language)

    _, guest_token = get_identity_context()
    db.claim_guest_conversations(guest_token, user["id"])
    session["user_id"] = user["id"]
    session.permanent = True

    return jsonify({"authenticated": True, "user": _serialize_user(user)}), 201


@auth_bp.post("/login")
def login():
    db = current_app.extensions["db"]
    payload = request.get_json(silent=True) or {}

    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = db.get_user_by_email(email)
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    _, guest_token = get_identity_context()
    db.claim_guest_conversations(guest_token, user["id"])
    session["user_id"] = user["id"]
    session.permanent = True

    return jsonify({"authenticated": True, "user": _serialize_user(user)})


@auth_bp.post("/logout")
def logout():
    session.pop("user_id", None)
    return jsonify({"authenticated": False, "user": None})
