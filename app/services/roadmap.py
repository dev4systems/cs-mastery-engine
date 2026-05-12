import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUBJECTS_PATH = ROOT / "config" / "subjects.json"
ROADMAP_PATH = ROOT / "config" / "roadmap.json"


def load_subjects() -> list[dict]:
    data = json.loads(ROADMAP_PATH.read_text(encoding="utf-8"))
    return data["subjects"]


def pick_default_subject(subjects: list[dict]) -> str:
    ordered = sorted(subjects, key=lambda item: item["priority"])
    return ordered[0]["name"]


def seed_roadmap() -> None:
    from app.db import get_connection

    subjects = load_subjects()
    conn = get_connection()
    cur = conn.cursor()
    for subject in subjects:
        cur.execute(
            """
            INSERT OR REPLACE INTO subjects (id, name, priority, description)
            VALUES (?, ?, ?, ?)
            """,
            (
                subject["id"],
                subject["name"],
                subject["priority"],
                subject["description"],
            ),
        )
        for position, topic in enumerate(subject["topics"], start=1):
            cur.execute(
                """
                INSERT OR REPLACE INTO topics
                    (id, subject_id, name, position, difficulty, prerequisites)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    topic["id"],
                    subject["id"],
                    topic["name"],
                    position,
                    topic["difficulty"],
                    json.dumps(topic.get("prerequisites", [])),
                ),
            )
            cur.execute(
                """
                INSERT OR IGNORE INTO topic_progress (topic_id)
                VALUES (?)
                """,
                (topic["id"],),
            )
    conn.commit()
    conn.close()


def get_subjects() -> list[dict]:
    from app.db import get_connection

    conn = get_connection()
    rows = conn.execute(
        """
        SELECT id, name, priority, description
        FROM subjects
        ORDER BY priority
        """
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_topics(subject_id: str | None = None) -> list[dict]:
    from app.db import get_connection

    conn = get_connection()
    params: tuple[str, ...] = ()
    where = ""
    if subject_id:
        where = "WHERE t.subject_id = ?"
        params = (subject_id,)
    rows = conn.execute(
        f"""
        SELECT
            t.id,
            t.subject_id,
            s.name AS subject_name,
            t.name,
            t.position,
            t.difficulty,
            t.prerequisites,
            p.status,
            p.confidence,
            p.conceptual_score,
            p.practical_score,
            p.next_revision_at
        FROM topics t
        JOIN subjects s ON s.id = t.subject_id
        LEFT JOIN topic_progress p ON p.topic_id = t.id
        {where}
        ORDER BY s.priority, t.position
        """,
        params,
    ).fetchall()
    conn.close()
    topics = []
    for row in rows:
        item = dict(row)
        item["prerequisites"] = json.loads(item["prerequisites"])
        topics.append(item)
    return topics


def get_topic(topic_id: str) -> dict | None:
    matches = [topic for topic in get_topics() if topic["id"] == topic_id]
    return matches[0] if matches else None
