import sqlite3
import time

from .config import AUDIT_DB

COLUMNS = ("ts", "user_id", "question", "decision", "sources")


def connect():
    c = sqlite3.connect(AUDIT_DB)
    c.execute("CREATE TABLE IF NOT EXISTS audit (ts TEXT, user_id TEXT, question TEXT, decision TEXT, sources TEXT)")
    return c


def log(user_id, question, decision, sources=()):
    with connect() as c:
        c.execute("INSERT INTO audit VALUES (?, ?, ?, ?, ?)",
                  (time.strftime("%Y-%m-%d %H:%M:%S"), user_id, question, decision, ", ".join(sources)))


def recent(limit=100):
    with connect() as c:
        rows = c.execute("SELECT * FROM audit ORDER BY rowid DESC LIMIT ?", (limit,))
        return [dict(zip(COLUMNS, r)) for r in rows]


def clear():
    with connect() as c:
        c.execute("DELETE FROM audit")
