from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone

from app.db import get_connection
from app.services.agent_runtime import DEFAULT_MODEL


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _next_revision(score: int) -> str:
    if score >= 8:
        days = 7
    elif score >= 6:
        days = 3
    else:
        days = 1
    return (_utc_now() + timedelta(days=days)).isoformat()


def record_session(
    session_type: str,
    subject: str,
    topic: str,
    output_summary: str,
    model: str = DEFAULT_MODEL,
) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO sessions (session_type, subject, topic, output_summary, model)
        VALUES (?, ?, ?, ?, ?)
        """,
        (session_type, subject, topic, output_summary, model),
    )
    session_id = int(cur.lastrowid)
    conn.commit()
    conn.close()
    return session_id


def get_recent_sessions(limit: int = 20) -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT id, session_type, subject, topic, output_summary, model, created_at
        FROM sessions
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_progress() -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT
            s.name AS subject,
            t.id AS topic_id,
            t.name AS topic,
            p.status,
            p.confidence,
            p.conceptual_score,
            p.practical_score,
            p.last_studied_at,
            p.last_tested_at,
            p.next_revision_at
        FROM topic_progress p
        JOIN topics t ON t.id = p.topic_id
        JOIN subjects s ON s.id = t.subject_id
        ORDER BY s.priority, t.difficulty, t.name
        """
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def mark_topic_studied(topic_id: str, status: str = "learning") -> None:
    conn = get_connection()
    conn.execute(
        """
        UPDATE topic_progress
        SET status = ?,
            last_studied_at = ?,
            next_revision_at = COALESCE(next_revision_at, ?)
        WHERE topic_id = ?
        """,
        (
            status,
            _utc_now().isoformat(),
            (_utc_now() + timedelta(days=1)).isoformat(),
            topic_id,
        ),
    )
    conn.commit()
    conn.close()


def mark_practical_assigned(topic_id: str) -> None:
    conn = get_connection()
    conn.execute(
        """
        UPDATE topic_progress
        SET status = CASE
                WHEN status IN ('strong', 'mastered') THEN status
                ELSE 'practical-assigned'
            END,
            last_studied_at = ?
        WHERE topic_id = ?
        """,
        (_utc_now().isoformat(), topic_id),
    )
    conn.commit()
    conn.close()


def _extract_json_object(text: str) -> dict | None:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def record_quiz_attempt(topic_id: str, answers: str, evaluation: str) -> dict:
    parsed = _extract_json_object(evaluation) or {}
    conceptual_score = int(parsed.get("conceptual_score") or parsed.get("score") or 0)
    depth_score = int(parsed.get("depth_score") or 0)
    weak_points = parsed.get("weak_points") or []
    if isinstance(weak_points, str):
        weak_points = [weak_points]

    average = round((conceptual_score + depth_score) / 2)
    if average >= 8:
        status = "strong"
    elif average >= 6:
        status = "tested"
    else:
        status = "weak"

    conn = get_connection()
    conn.execute(
        """
        INSERT INTO quiz_attempts
            (topic_id, answers, evaluation, conceptual_score, depth_score)
        VALUES (?, ?, ?, ?, ?)
        """,
        (topic_id, answers, evaluation, conceptual_score, depth_score),
    )
    conn.execute(
        """
        UPDATE topic_progress
        SET status = ?,
            conceptual_score = ?,
            confidence = ?,
            last_tested_at = ?,
            next_revision_at = ?
        WHERE topic_id = ?
        """,
        (
            status,
            conceptual_score,
            average,
            _utc_now().isoformat(),
            _next_revision(average),
            topic_id,
        ),
    )
    for weak_point in weak_points:
        conn.execute(
            """
            INSERT INTO weak_points (topic_id, description, source)
            VALUES (?, ?, ?)
            """,
            (topic_id, str(weak_point), "evaluation"),
        )
    conn.commit()
    conn.close()
    return {
        "conceptual_score": conceptual_score,
        "depth_score": depth_score,
        "status": status,
        "weak_points": weak_points,
        "next_revision_at": _next_revision(average),
    }
