from __future__ import annotations

from datetime import datetime, timezone

from app.services.roadmap import get_topics


def recommend_session_mode() -> str:
    due = due_revision_topics()
    if due:
        return "revision"
    return "learn"


def due_revision_topics() -> list[dict]:
    now = datetime.now(timezone.utc).isoformat()
    return [
        topic
        for topic in get_topics()
        if topic.get("next_revision_at") and topic["next_revision_at"] <= now
    ]


def pick_next_topic(subject_id: str | None = None) -> dict | None:
    topics = get_topics(subject_id)
    due = [
        topic
        for topic in topics
        if topic.get("next_revision_at")
        and topic["next_revision_at"] <= datetime.now(timezone.utc).isoformat()
    ]
    if due:
        return sorted(due, key=lambda item: item["next_revision_at"])[0]

    candidates = [
        topic
        for topic in topics
        if topic.get("status") in (None, "not-started", "weak", "needs-revision")
    ]
    if not candidates:
        candidates = topics
    return candidates[0] if candidates else None
