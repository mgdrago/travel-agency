import sqlite3
from pathlib import Path
from datetime import datetime
import json

DB_PATH = Path(__file__).resolve().parent.parent / "data.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query TEXT NOT NULL,
    links TEXT NOT NULL,
    report TEXT NOT NULL,
    weather TEXT,
    created_at TEXT NOT NULL
)"""
    )
    conn.commit()
    conn.close()


def save_plan(goal: str, links: list, report: str, weather: dict | None) -> int:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    created_at = datetime.utcnow().isoformat()
    cur.execute(
        "INSERT INTO reports (query, links, report, weather, created_at) VALUES (?, ?, ?, ?, ?)",
        (goal, json.dumps(links, ensure_ascii=False), report, json.dumps(weather or {}, ensure_ascii=False), created_at),
    )
    conn.commit()
    rid = cur.lastrowid
    conn.close()
    return rid


def clear_plans():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM reports")
    conn.commit()
    conn.close()


def list_plans(limit: int = 100):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT id, query, created_at FROM reports ORDER BY id DESC LIMIT ?", (limit,))
    rows = cur.fetchall()
    conn.close()
    return [
        {"id": r["id"], "goal": r["query"], "created_at": r["created_at"]}
        for r in rows
    ]


def get_plan(plan_id: int):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM reports WHERE id = ?", (plan_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d["goal"] = d.get("query")
    d["links"] = json.loads(d.get("links") or "[]")
    d["weather"] = json.loads(d.get("weather") or "{}")
    return d