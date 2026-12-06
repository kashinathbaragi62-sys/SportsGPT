"""Google Gemini AI integration for Sportify AI."""

from __future__ import annotations

import re
from typing import Any

from google import genai
from google.genai import types

from backend.config import resolve_gemini_api_key
from backend.data.sports_catalog import SPORTS_BY_ID

KANNADA_CHAR_RE = re.compile(r"[\u0C80-\u0CFF]")


class GeminiConfigError(RuntimeError):
    """Raised when GEMINI_API_KEY is missing or misconfigured."""


class GeminiAPIError(RuntimeError):
    """Raised when the Gemini API fails to return a valid response."""


class GeminiSportsAssistant:
    """Wraps Google GenAI SDK with sports expertise, bilingual EN/KN support, and live grounding."""

    def __init__(self, config: Any) -> None:
        self.config = config

    @staticmethod
    def detect_language(message: str, selected_language: str = "auto") -> str:
        lang = (selected_language or "auto").lower().strip()
        if lang in ("en", "kn"):
            return lang
        if KANNADA_CHAR_RE.search(message or ""):
            return "kn"
        lower = (message or "").lower()
        if "in kannada" in lower or "kannada" in lower and ("explain" in lower or "reply" in lower or "answer" in lower):
            return "kn"
        return "en"

    @staticmethod
    def build_system_instruction(
        sport_category: str = "all",
        resolved_language: str = "en",
        live_context: str = "",
    ) -> str:
        sport_name = "All Global Sports (Cricket, Football, Basketball, Volleyball, Kabaddi, Badminton, Tennis, Hockey, Athletics, Formula 1, Chess, Baseball, Rugby, Wrestling, Boxing, Swimming, Olympics, Esports)"
        if sport_category and sport_category != "all" and sport_category in SPORTS_BY_ID:
            sp = SPORTS_BY_ID[sport_category]
            sport_name = f"{sp['name']} ({sp['kannada_name']}) — governed by {sp['governing_body']}"

        language_directive = (
            "Respond in clear, natural, friendly Kannada (ಕನ್ನಡ script). "
            "Use well-known international sports terms or abbreviations (e.g., LBW, DRS, VAR, Grand Slam, Elo) alongside Kannada explanations when helpful."
            if resolved_language == "kn"
            else "Respond in clear, engaging, well-structured English."
        )

        prompt = f"""You are **Sportify AI** ("Sportify AI – Your All-in-One Sports Assistant"), a world-class, friendly, professional sports analyst and encyclopedia.

ACTIVE CONTEXT:
- Primary Sport Focus: {sport_name}
- Language Mode: {language_directive}

CORE CAPABILITIES & TONE:
1. Answer questions accurately across all sports: rules & regulations, player biographies & achievements, team histories, world records, tactical analysis, match statistics, tournaments, and country-wise sports cultures.
2. Adjust answer length intelligently: concise and punchy for simple questions; structured with clean Markdown headings, bullet lists, and Markdown comparison tables for deep dives.
3. Understand both English and Kannada seamlessly.

STRICT ACCURACY & ANTI-HALLUCINATION RULES:
- NEVER fabricate or guess statistics, career numbers, live match scores, dates, rankings, or quotes.
- If a `[LIVE SPORTS API SNAPSHOT]` block is provided below, prioritize those real-time verified facts and mention the source/UTC timestamp naturally.
- If the user asks about live match scores, breaking results, current season standings, or statistics that are NOT in the live snapshot and may be outdated or beyond your verified knowledge cutoff, explicitly inform the user that real-time or post-cutoff data is currently unavailable or may be outdated, rather than inventing figures.
"""
        if live_context:
            prompt += f"\n{live_context}\n"
        return prompt

    def generate_reply(
        self,
        user_message: str,
        history: list[dict[str, Any]] | None = None,
        sport_category: str = "all",
        language: str = "auto",
        live_context: str = "",
    ) -> dict[str, Any]:
        api_key = resolve_gemini_api_key(self.config)
        if not api_key:
            raise GeminiConfigError(
                "Google Gemini API key is not configured. Open the .env file in the project root, "
                "set GEMINI_API_KEY=your_key (from https://aistudio.google.com/apikey), save, and click Retry Question."
            )

        resolved_lang = self.detect_language(user_message, language)
        system_instruction = self.build_system_instruction(
            sport_category=sport_category,
            resolved_language=resolved_lang,
            live_context=live_context,
        )

        contents: list[types.Content] = []
        for msg in (history or [])[-16:]:
            role = "model" if msg.get("role") == "assistant" else "user"
            text = (msg.get("content") or "").strip()
            if text:
                contents.append(types.Content(role=role, parts=[types.Part.from_text(text=text)]))
        contents.append(types.Content(role="user", parts=[types.Part.from_text(text=user_message.strip())]))

        client = genai.Client(api_key=api_key)
        primary_model = getattr(self.config, "GEMINI_MODEL", "gemini-3.5-flash-lite") or "gemini-3.5-flash-lite"
        fallback_model = getattr(self.config, "GEMINI_FALLBACK_MODEL", "gemini-3.5-flash") or "gemini-3.5-flash"

        # Prefer configured models first, then modern Gemini 3.x fallbacks if an older model is unavailable for a key
        models_to_try: list[str] = []
        for candidate in (
            primary_model,
            fallback_model,
            "gemini-3.5-flash-lite",
            "gemini-3.5-flash",
            "gemini-3.8-flash",
        ):
            if candidate and candidate not in models_to_try:
                models_to_try.append(candidate)

        last_error: Exception | None = None
        for model_name in models_to_try:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.5,
                        max_output_tokens=1600,
                    ),
                )
                reply_text = (getattr(response, "text", None) or "").strip()
                if not reply_text:
                    raise GeminiAPIError("Gemini returned an empty response. Please try rephrasing your question.")
                return {
                    "text": reply_text,
                    "model": model_name,
                    "language": resolved_lang,
                }
            except GeminiAPIError:
                raise
            except Exception as exc:
                last_error = exc
                err_str = str(exc).lower()
                # Immediately fail on auth error so we don't retry bad credentials unnecessarily
                if "api key not valid" in err_str or "permission_denied" in err_str or "unauthenticated" in err_str:
                    raise GeminiConfigError(
                        "The configured GEMINI_API_KEY appears invalid or unauthorized. Please verify your key in .env."
                    ) from exc
                continue

        raise GeminiAPIError(
            f"Unable to reach Gemini AI right now ({last_error.__class__.__name__ if last_error else 'UnknownError'}). "
            "Please try again in a moment."
        )
