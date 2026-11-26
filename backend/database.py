import json
import os
import sqlite3

DB_PATH = "data/mediquery.db"


def get_conn():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                sources TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_message(session_id, question, answer, sources):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO chat_history (session_id, question, answer, sources) VALUES (?, ?, ?, ?)",
            (session_id, question, answer, json.dumps(sources)),
        )


def get_history(session_id, limit=50):
    """Most recent messages for a session, oldest first."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT question, answer, sources FROM chat_history "
            "WHERE session_id = ? ORDER BY id DESC LIMIT ?",
            (session_id, limit),
        ).fetchall()
    return [
        {"question": r["question"], "answer": r["answer"],
         "sources": json.loads(r["sources"] or "[]")}
        for r in reversed(rows)
    ]