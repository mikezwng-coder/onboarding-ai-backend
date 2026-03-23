"""
Helpers for determining which profile fields are still needed.

A profile is considered complete when name, email, company, and role are all non-empty.
"""
from __future__ import annotations

from ..models import User


def missing_profile_fields(user: User) -> list[str]:
    """Return field keys that are missing or blank (order: name, email, company, role)."""
    missing: list[str] = []
    if not (user.name or "").strip():
        missing.append("name")
    if not (user.email or "").strip():
        missing.append("email")
    if not (user.company or "").strip():
        missing.append("company")
    if not (user.role or "").strip():
        missing.append("role")
    return missing


def is_profile_fully_complete(user: User) -> bool:
    return len(missing_profile_fields(user)) == 0
