"""
Rule-based recommendations: map the user's role text to preferred tags, then score
articles by tag overlap. No ML—easy to read and extend.
"""
from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..models import Article, User

# When role is unknown or overlaps are weak, prefer broadly useful topics.
FALLBACK_TAG_POOL = frozenset(
    {"onboarding", "ai", "leadership", "growth", "product", "engineer", "startup"}
)

MIN_RECOMMENDATIONS = 3
MAX_RECOMMENDATIONS = 5
# If the best overlap count is below this, treat matches as weak and lean on fallback picks.
WEAK_MATCH_THRESHOLD = 1


def normalize_role(role: str | None) -> str:
    return (role or "").strip().lower()


def _tokenize_tags(tag_string: str) -> set[str]:
    parts = re.split(r"[,;]+", tag_string.lower())
    return {p.strip() for p in parts if p.strip()}


def preferred_tags_for_role(normalized_role: str) -> list[str]:
    """
    Map normalized role text to a prioritized tag list used for scoring.
    More specific rules are checked first (substring matches on the full role string).
    """
    r = normalized_role

    if not r:
        return ["onboarding", "ai", "leadership", "growth", "product"]

    if "product" in r and "manager" in r:
        return ["product", "manager", "leadership", "strategy", "ai"]

    if "backend" in r and "engineer" in r:
        return ["backend", "engineer", "developer", "ai", "system-design"]

    if "frontend" in r and "engineer" in r:
        return ["frontend", "engineer", "developer", "product", "design"]

    if "founder" in r or r.strip() == "ceo":
        return ["founder", "startup", "hiring", "leadership", "growth"]

    if "sales" in r:
        return ["sales", "pipeline", "crm", "growth"]

    if "marketing" in r:
        return ["marketing", "seo", "content", "growth", "ai"]

    if "engineer" in r or "developer" in r or "swe" in r or "devops" in r:
        return ["engineer", "developer", "backend", "frontend", "ai", "system-design"]

    if "manager" in r or "lead" in r:
        return ["manager", "leadership", "product", "strategy", "onboarding"]

    if "designer" in r or "design" in r:
        return ["design", "product", "frontend", "leadership"]

    return ["onboarding", "ai", "leadership", "growth", "product"]


def _score_article(preferred: set[str], article: Article) -> int:
    return len(preferred & _tokenize_tags(article.tags))


def _dedupe_preserve_order(articles: list[Article]) -> list[Article]:
    seen: set[int] = set()
    out: list[Article] = []
    for a in articles:
        if a.id not in seen:
            seen.add(a.id)
            out.append(a)
    return out


def pick_recommendations(user: User, articles: list[Article]) -> tuple[list[str], list[Article]]:
    """
    Returns (matched_tags, ordered articles to show).
    Scores by counting overlapping tags between the role-derived tag set and each article's tags.
    """
    norm = normalize_role(user.role)
    matched_tags = preferred_tags_for_role(norm)
    preferred = set(matched_tags)

    if not articles:
        return matched_tags, []

    scored = [(_score_article(preferred, a), a) for a in articles]
    scored.sort(key=lambda x: (-x[0], x[1].id))
    best_score = scored[0][0]

    if best_score < WEAK_MATCH_THRESHOLD:
        fallback_hits = [a for a in articles if _tokenize_tags(a.tags) & FALLBACK_TAG_POOL]
        fallback_hits.sort(key=lambda a: a.id)
        chosen = _dedupe_preserve_order(fallback_hits)[:MAX_RECOMMENDATIONS]
        if len(chosen) < MIN_RECOMMENDATIONS:
            rest = [a for a in articles if a.id not in {x.id for x in chosen}]
            chosen.extend(rest[: MAX_RECOMMENDATIONS - len(chosen)])
        return matched_tags, chosen[:MAX_RECOMMENDATIONS]

    positive = [a for s, a in scored if s > 0][:MAX_RECOMMENDATIONS]
    if len(positive) >= MIN_RECOMMENDATIONS:
        return matched_tags, positive

    # Pad with next-best articles (including zero overlap) to reach MIN_RECOMMENDATIONS when possible.
    seen_ids = {a.id for a in positive}
    for _, a in scored:
        if len(positive) >= MIN_RECOMMENDATIONS:
            break
        if a.id not in seen_ids:
            positive.append(a)
            seen_ids.add(a.id)

    if len(positive) < MIN_RECOMMENDATIONS:
        fb = [a for a in articles if _tokenize_tags(a.tags) & FALLBACK_TAG_POOL and a.id not in seen_ids]
        fb.sort(key=lambda a: a.id)
        for a in fb:
            if len(positive) >= MIN_RECOMMENDATIONS:
                break
            positive.append(a)
            seen_ids.add(a.id)

    return matched_tags, positive[:MAX_RECOMMENDATIONS]


def article_to_brief_dict(article: Article) -> dict:
    """Shape for Pydantic RecommendedArticleBrief."""
    return {
        "id": article.id,
        "title": article.title,
        "summary": article.summary,
        "tags": sorted(_tokenize_tags(article.tags)),
    }
