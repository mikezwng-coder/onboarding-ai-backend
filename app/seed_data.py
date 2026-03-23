"""
Sample articles for development and demos. Tags are comma-separated, lowercase.
"""

from __future__ import annotations


def _full_article_body(summary: str, core_paragraph: str) -> str:
    """Turn a one-line core idea into a full article for the detail view (multiple paragraphs)."""
    intro = (
        f"{summary.rstrip('.')}. Below we unpack how to apply this in real day-to-day work—not as theory, "
        "but as habits you can try this week and refine as you learn what fits your team."
    )
    bridge = (
        f"{core_paragraph} Use this as the spine of your plan, then adapt the specifics to your constraints: "
        "team size, release cadence, and how much process your culture will tolerate."
    )
    practice = (
        "Pick one change to run as a time-boxed experiment—two weeks is enough to learn something useful. "
        "Write down what you expected to happen, what actually happened, and what you will try next."
    )
    close = (
        "When tradeoffs are unclear, bias toward clarity: document decisions, make ownership explicit, "
        "and revisit assumptions on a regular cadence. Small improvements compound when you keep the loop short."
    )
    return "\n\n".join([intro, bridge, practice, close])


# Short “core” lines; expanded to full bodies via _full_article_body for API + DB.
_ARTICLE_SEEDS_RAW: list[dict[str, str]] = [
    {
        "title": "First 90 Days as a Software Engineer",
        "summary": "A practical checklist for engineers joining a new team: codebase, tooling, and relationships.",
        "content": "Focus on shipping small wins, reading code before rewriting it, and clarifying expectations with your manager early.",
        "tags": "engineer,developer,onboarding,backend",
    },
    {
        "title": "System Design Primer for Backend Engineers",
        "summary": "Core concepts: caching, queues, sharding, and tradeoffs when scaling services.",
        "content": "Start from user-facing latency, identify bottlenecks, then choose patterns that fit your consistency needs.",
        "tags": "engineer,developer,backend,system-design,ai",
    },
    {
        "title": "Frontend Performance on a Budget",
        "summary": "Quick wins: bundle splitting, image lazy loading, and measuring Core Web Vitals.",
        "content": "Measure first, optimize second. Use Lighthouse and real-user metrics to prioritize work.",
        "tags": "engineer,developer,frontend,onboarding",
    },
    {
        "title": "Writing RFCs That Get Read",
        "summary": "Structure proposals so reviewers can decide quickly: context, options, and rollout.",
        "content": "Keep RFCs short, link to data, and end with explicit questions for stakeholders.",
        "tags": "engineer,developer,product,leadership",
    },
    {
        "title": "Product Discovery in Two Weeks",
        "summary": "Lightweight discovery for PMs: interviews, prototype tests, and decision logs.",
        "content": "Bias toward learning over polish; capture assumptions and invalidate them with evidence.",
        "tags": "product,strategy,roadmap,startup",
    },
    {
        "title": "Roadmaps Without the Drama",
        "summary": "Communicate outcomes, not just dates; handle dependencies and scope changes transparently.",
        "content": "Separate commitments from forecasts; use now/next/later for flexibility.",
        "tags": "product,roadmap,leadership,manager",
    },
    {
        "title": "Leading Engineers Without Micromanaging",
        "summary": "Managers: set clarity, remove blockers, and coach through 1:1s.",
        "content": "Trust but verify with lightweight checkpoints; celebrate learning, not just output.",
        "tags": "manager,leadership,engineer,onboarding",
    },
    {
        "title": "Founder Mode: Staying Close to Customers",
        "summary": "Why early-stage founders should keep a weekly customer cadence and what to ask.",
        "content": "Ask about workflows and pain, not feature wishlists; synthesize patterns across calls.",
        "tags": "founder,startup,growth,sales",
    },
    {
        "title": "Fundraising Basics: Narrative and Metrics",
        "summary": "Align story with numbers; show retention, growth, and unit economics clearly.",
        "content": "Investors pattern-match; make it easy to see why your market and team win.",
        "tags": "founder,startup,fundraising,marketing",
    },
    {
        "title": "Hiring Your First Five Engineers",
        "summary": "Signals to look for, interview loops that scale, and onboarding that compounds.",
        "content": "Prioritize learning velocity and communication; document decisions from day one.",
        "tags": "founder,startup,hiring,engineer",
    },
    {
        "title": "Outbound That Feels Human",
        "summary": "Sales: research-first outreach, concise value props, and respectful follow-ups.",
        "content": "Personalize one sentence; propose a clear next step; track outcomes to improve.",
        "tags": "sales,outbound,pipeline,startup",
    },
    {
        "title": "CRM Hygiene for Small Teams",
        "summary": "Keep stages consistent, automate logging, and review pipeline weekly.",
        "content": "A clean CRM reduces forecast surprises and helps marketing align on ICP.",
        "tags": "sales,crm,pipeline,marketing",
    },
    {
        "title": "Content-Led Growth for B2B",
        "summary": "Use educational content to shorten sales cycles and improve inbound quality.",
        "content": "Map content to buyer questions; measure assisted conversions, not just traffic.",
        "tags": "marketing,content,growth,seo",
    },
    {
        "title": "SEO Foundations for Technical Products",
        "summary": "Indexing, structured data, and developer docs that rank.",
        "content": "Solve search intent; avoid thin pages; monitor crawl errors in Search Console.",
        "tags": "marketing,seo,growth,engineer",
    },
    {
        "title": "AI Copilots in the Workplace",
        "summary": "Practical tips: prompting, privacy boundaries, and measuring productivity gains.",
        "content": "Start with high-friction tasks; keep humans in the loop for risky decisions.",
        "tags": "ai,engineer,developer,product,onboarding",
    },
    {
        "title": "Responsible AI: A Starter Checklist",
        "summary": "Bias testing, monitoring drift, and clear user disclosures for AI features.",
        "content": "Document limitations; plan for failures; iterate with user feedback loops.",
        "tags": "ai,product,engineer,startup",
    },
    {
        "title": "Onboarding New Hires Remotely",
        "summary": "Rituals, documentation, and buddy systems that work async.",
        "content": "Week-one goals, office hours, and a single source of truth reduce confusion.",
        "tags": "onboarding,manager,startup,marketing",
    },
    {
        "title": "Startup Metrics That Matter Early",
        "summary": "North stars, activation, and retention—what to track before Series A.",
        "content": "Pick one core loop; instrument it; review weekly with the whole team.",
        "tags": "startup,growth,founder,product",
    },
    {
        "title": "Design Critique Without Ego",
        "summary": "How designers and PMs give feedback that improves outcomes.",
        "content": "Frame problems, not people; tie feedback to user goals and constraints.",
        "tags": "product,leadership,marketing,design",
    },
    {
        "title": "Security Basics for Application Teams",
        "summary": "Authn/z, secrets management, and dependency updates engineers should not skip.",
        "content": "Threat model common flows; rotate keys; automate patching for critical CVEs.",
        "tags": "engineer,developer,backend,startup",
    },
    {
        "title": "Data Contracts Between Teams",
        "summary": "Align analytics and engineering with schemas, SLAs, and ownership.",
        "content": "Treat data like a product: versioning, docs, and deprecation policies.",
        "tags": "engineer,product,manager,ai",
    },
    {
        "title": "Customer Success for Product-Led Growth",
        "summary": "Identify at-risk accounts early and scale playbooks with clear triggers.",
        "content": "Combine usage data with qualitative signals; automate nudges, not relationships.",
        "tags": "sales,marketing,growth,product",
    },
    {
        "title": "Intro to AI Systems for Engineers",
        "summary": "LLM basics, evaluation, and where AI fits in production systems.",
        "content": "Separate hype from patterns: retrieval, guardrails, observability, and cost controls matter more than model choice alone.",
        "tags": "ai,engineer,developer,backend,system-design",
    },
    {
        "title": "Backend Scalability Basics",
        "summary": "Horizontal scaling, statelessness, and database bottlenecks in plain language.",
        "content": "Profile before optimizing; add caching and read replicas when metrics justify the complexity.",
        "tags": "backend,engineer,developer,system-design,growth",
    },
    {
        "title": "System Design Foundations",
        "summary": "Load balancers, caches, queues, and consistency tradeoffs for interviews and real systems.",
        "content": "Draw boundaries between services early; document failure modes and retry policies.",
        "tags": "system-design,backend,engineer,developer,ai",
    },
    {
        "title": "Product Roadmapping Essentials",
        "summary": "Themes, outcomes, and communicating change without overcommitting.",
        "content": "Anchor the roadmap to customer problems; revisit assumptions each quarter.",
        "tags": "product,manager,leadership,strategy,growth",
    },
    {
        "title": "Startup Hiring for Founders",
        "summary": "Interview loops, reference checks, and closing candidates on a budget.",
        "content": "Write scorecards before interviews; align hiring managers on what great looks like.",
        "tags": "founder,startup,hiring,leadership,growth",
    },
    {
        "title": "Growth Metrics Every Marketer Should Know",
        "summary": "CAC, LTV, activation, and cohort retention explained without jargon walls.",
        "content": "Pick one north star per funnel stage; avoid dashboard sprawl early on.",
        "tags": "marketing,growth,seo,content,ai",
    },
    {
        "title": "Building an Effective Sales Pipeline",
        "summary": "Stages, exit criteria, and forecast hygiene for small teams.",
        "content": "Define stage definitions in writing; review slipped deals weekly.",
        "tags": "sales,pipeline,crm,growth,startup",
    },
    {
        "title": "AI Tools for Product Teams",
        "summary": "Where copilots help in discovery, specs, and analytics—and where they do not.",
        "content": "Use AI to draft and summarize; keep human review for customer commitments.",
        "tags": "ai,product,manager,strategy,onboarding",
    },
    {
        "title": "Modern Onboarding Best Practices",
        "summary": "First-week clarity, documentation, and measuring time-to-productivity.",
        "content": "Pair new hires with buddies; track blockers in a single place.",
        "tags": "onboarding,manager,leadership,product,engineer",
    },
    {
        "title": "Leading Cross-Functional Teams",
        "summary": "RACI-light, async rituals, and resolving conflicts between eng, design, and GTM.",
        "content": "Make decisions explicit; document who owns what and revisit when teams grow.",
        "tags": "leadership,manager,product,engineer,strategy",
    },
]

ARTICLE_SEEDS: list[dict[str, str]] = [
    {
        **row,
        "content": _full_article_body(row["summary"], row["content"]),
    }
    for row in _ARTICLE_SEEDS_RAW
]


def seed_article_count() -> int:
    return len(ARTICLE_SEEDS)


def seed_articles_if_empty(db) -> tuple[int, int]:
    """Insert sample articles when the table is empty. Returns (inserted_count, total_count)."""
    from .models import Article  # local import avoids circular deps at import time

    total_existing = db.query(Article).count()
    if total_existing > 0:
        return 0, total_existing

    inserted = 0
    for row in ARTICLE_SEEDS:
        db.add(
            Article(
                title=row["title"],
                summary=row["summary"],
                content=row["content"],
                tags=row["tags"],
            )
        )
        inserted += 1
    db.commit()
    return inserted, db.query(Article).count()


def sync_article_bodies_from_seeds(db) -> int:
    """
    Update article.content (and summary/tags) from ARTICLE_SEEDS when titles match.
    Fixes older DB rows that only had one-line stubs or empty bodies after seed changes.
    """
    from .models import Article

    by_title = {row["title"]: row for row in ARTICLE_SEEDS}
    updated = 0
    for article in db.query(Article).all():
        seed = by_title.get(article.title)
        if not seed:
            continue
        new_content = seed["content"]
        if (article.content or "").strip() == new_content.strip():
            continue
        article.content = new_content
        article.summary = seed["summary"]
        article.tags = seed["tags"]
        updated += 1
    if updated:
        db.commit()
    return updated
