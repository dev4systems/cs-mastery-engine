import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "learning_agent.db"


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS subjects (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            priority INTEGER NOT NULL,
            description TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS topics (
            id TEXT PRIMARY KEY,
            subject_id TEXT NOT NULL,
            name TEXT NOT NULL,
            position INTEGER NOT NULL DEFAULT 0,
            difficulty INTEGER NOT NULL,
            prerequisites TEXT NOT NULL DEFAULT '[]',
            FOREIGN KEY(subject_id) REFERENCES subjects(id)
        )
        """
    )
    cur.execute("PRAGMA table_info(topics)")
    topic_columns = {row["name"] for row in cur.fetchall()}
    if "position" not in topic_columns:
        cur.execute("ALTER TABLE topics ADD COLUMN position INTEGER NOT NULL DEFAULT 0")
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_type TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            output_summary TEXT NOT NULL,
            model TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    cur.execute("PRAGMA table_info(sessions)")
    session_columns = {row["name"] for row in cur.fetchall()}
    if "model" not in session_columns:
        cur.execute("ALTER TABLE sessions ADD COLUMN model TEXT")
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS topic_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'not-started',
            confidence INTEGER NOT NULL DEFAULT 0,
            conceptual_score INTEGER NOT NULL DEFAULT 0,
            practical_score INTEGER NOT NULL DEFAULT 0,
            last_studied_at TEXT,
            last_tested_at TEXT,
            next_revision_at TEXT,
            FOREIGN KEY(topic_id) REFERENCES topics(id)
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS weak_points (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id TEXT NOT NULL,
            description TEXT NOT NULL,
            source TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            resolved INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY(topic_id) REFERENCES topics(id)
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS quiz_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id TEXT NOT NULL,
            answers TEXT NOT NULL,
            evaluation TEXT NOT NULL,
            conceptual_score INTEGER NOT NULL DEFAULT 0,
            depth_score INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(topic_id) REFERENCES topics(id)
        )
        """
    )
    conn.commit()
    conn.close()
