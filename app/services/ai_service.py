"""
OpenAI-backed profile completion assistant with deterministic fallbacks.
"""
from __future__ import annotations

import logging
import os
import re
from typing import TYPE_CHECKING, Any

from openai import APIConnectionError, APIError, AuthenticationError, OpenAI, RateLimitError

from .profile_completion import missing_profile_fields

if TYPE_CHECKING:
    from ..models import User

logger = logging.getLogger(__name__)

MODEL = "gpt-4o-mini"


def get_openai_client() -> OpenAI | None:
    key = os.getenv("OPENAI_API_KEY", "").strip()

    if not key:
        return None
    return OpenAI(api_key=key)


def _normalize_msg(text: str) -> str:
    return " ".join(text.strip().lower().split())


def _looks_like_greeting(text: str) -> bool:
    t = _normalize_msg(text)
    if not t:
        return False
    if len(t) > 40:
        return False
    greetings = frozenset(
        {
            "hello",
            "hi",
            "hey",
            "hi there",
            "hello there",
            "hey there",
            "yo",
            "sup",
            "good morning",
            "good afternoon",
            "good evening",
        }
    )
    if t in greetings:
        return True
    if re.match(r"^(hi|hey|hello)[!.\s]*$", t):
        return True
    return False


def _asks_what_to_do_or_help(text: str) -> bool:
    t = _normalize_msg(text)
    if not t:
        return False
    needles = (
        "what do i have to do",
        "what should i do",
        "what to do",
        "what do i need to do",
        "what can i do",
        "what is this page",
        "how do i",
        "help me",
        "what am i supposed",
        "where do i start",
        "confused",
        "explain this page",
    )
    return any(n in t for n in needles)


def fallback_assistant_response(user: Any, latest_message: str = "") -> str:
    """
    Deterministic reply when no API key is set or the OpenAI request fails.
    Natural tone: greetings → short hello; “what do I do here?” → Company + Role clearly.
    """
    missing = missing_profile_fields(user)
    msg = latest_message or ""

    if not missing:
        if _looks_like_greeting(msg):
            return "Hi! How can I help you? Your profile looks complete — you can open recommendations when you’re ready."
        return (
            "Nice — your profile looks complete from here. Head to recommendations for reads picked for you."
        )

    if _looks_like_greeting(msg) and not _asks_what_to_do_or_help(msg):
        return "Hi! How can I help you?"

    if _asks_what_to_do_or_help(msg):
        if "name" in missing or "email" in missing:
            return (
                "On this page you’re finishing your profile. First add your name and email in the form on the left, "
                "then Save profile. After that you’ll fill in two fields — Company and Role — and save again."
            )
        if "company" in missing and "role" in missing:
            return (
                "You need to fill out two fields: Company and Role. Type them in the form on the left, "
                "then click Save profile."
            )
        if "company" in missing:
            return (
                "Almost there — add your company in the Company field, then Save profile. "
                "After that, fill in Role the same way."
            )
        if "role" in missing:
            return (
                "Last step: add your role in the Role field on the left, then click Save profile."
            )

    first = missing[0]
    if first == "name":
        return "What should we call you? Add your name in the form on the left, then Save profile."
    if first == "email":
        return "What email should we use? Put it in the Email field, then Save profile."
    if first == "company":
        return (
            "Where do you work? Add your company in the Company field, then Save profile — "
            "we’ll do Role next."
        )
    if first == "role":
        return "What’s your role? Add it in the Role field, then Save profile."
    return "Fill in the next empty field on the form, then Save profile."


def _fallback_with_api_note(user: Any, note: str, latest_message: str = "") -> str:
    """Prefix a short system note, then the normal offline assistant line."""
    return f"{note}\n\n{fallback_assistant_response(user, latest_message)}"


def build_profile_assistant_messages(
    user: Any,
    recent_chat: list[tuple[str, str]],
    latest_user_message: str,
) -> list[dict[str, str]]:
    missing = missing_profile_fields(user)
    profile_lines = [
        f"name: {user.name or '(missing)'}",
        f"email: {user.email or '(missing)'}",
        f"company: {user.company or '(missing)'}",
        f"role: {user.role or '(missing)'}",
        f"missing_fields (priority: name, email, company, role): {', '.join(missing) if missing else 'none'}",
    ]
    system = (
        "You are a friendly teammate helping someone on the OnboardAI **profile** page. "
        "Sound natural and human — like chat, not a manual. Short lines, warm tone, no corporate filler. "
        "\n\n"
        "**Greetings** (e.g. “Hello”, “Hi”): Reply in a simple, friendly way, like "
        "“Hi! How can I help you?” — you may add one short sentence if useful. "
        "\n\n"
        "**What to do on this page** (e.g. “What do I have to do?”, “Help”, “What should I do here?”): "
        "Answer clearly. The main work left is usually filling **Company** and **Role** (two fields) in the form "
        "on the left, then **Save profile**. If name or email is still missing, say to fill those first, "
        "then Company and Role. Don’t sound robotic or like a bullet list unless they ask for steps. "
        "\n\n"
        "They must type in the form and click Save — you cannot save for them. "
        "Don’t claim you updated a database. "
        "If everything is already filled, say they’re done and can go to recommendations."
    )
    user_context = (
        "Current profile:\n"
        + "\n".join(profile_lines)
        + "\n\nRecent conversation (oldest first):\n"
    )
    for role, content in recent_chat:
        user_context += f"{role}: {content}\n"
    user_context += f"\nLatest user message:\n{latest_user_message}"

    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user_context},
    ]


def _openai_error_note(exc: APIError) -> str | None:
    """Map common OpenAI errors to a short user-visible note (no stack traces)."""
    code = getattr(exc, "code", None) or ""
    err = getattr(exc, "body", None)
    if isinstance(err, dict):
        inner = err.get("error") or {}
        code = inner.get("code") or code
    if code == "insufficient_quota" or isinstance(exc, RateLimitError):
        return (
            "[OpenAI: no quota or billing required — add credits or a payment method at "
            "platform.openai.com/account/billing. The app will keep working with these offline prompts.]"
        )
    if isinstance(exc, AuthenticationError):
        return (
            "[OpenAI: invalid API key — check OPENAI_API_KEY in backend/.env matches your key at "
            "platform.openai.com/api-keys.]"
        )
    if isinstance(exc, APIConnectionError):
        return "[Could not reach OpenAI — check your network connection.]"
    return None


def generate_assistant_reply(user: Any, recent_chat: list[tuple[str, str]], latest_user_message: str) -> str:
    """
    Returns assistant text. Uses OpenAI when configured; otherwise or on failure, uses fallback_assistant_response.
    """
    client = get_openai_client()
    if client is None:
        return fallback_assistant_response(user, latest_user_message)

    messages = build_profile_assistant_messages(user, recent_chat, latest_user_message)
    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.72,
            max_tokens=200,
        )
        text = (completion.choices[0].message.content or "").strip()
        if not text:
            return fallback_assistant_response(user, latest_user_message)
        return text
    except RateLimitError as e:
        logger.warning("OpenAI rate limit / quota: %s", getattr(e, "message", None) or str(e))
        note = _openai_error_note(e) or (
            "[OpenAI rate limit — try again later or check billing at platform.openai.com.]"
        )
        return _fallback_with_api_note(user, note, latest_user_message)
    except AuthenticationError as e:
        logger.warning("OpenAI authentication failed: %s", str(e))
        note = _openai_error_note(e) or "[OpenAI API key rejected.]"
        return _fallback_with_api_note(user, note, latest_user_message)
    except APIError as e:
        note = _openai_error_note(e)
        logger.warning("OpenAI API error: %s", str(e))
        if note:
            return _fallback_with_api_note(user, note, latest_user_message)
        return fallback_assistant_response(user, latest_user_message)
    except Exception:
        logger.exception("Unexpected error calling OpenAI; using fallback assistant response")
        return fallback_assistant_response(user, latest_user_message)
