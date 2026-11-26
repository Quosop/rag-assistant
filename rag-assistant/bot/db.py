"""SQLite: история диалогов по chat_id и обратная связь 👍/👎."""
import sqlite3
import time
from contextlib import closing

from rag.config import BOT_DB_PATH


def _conn():
    BOT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(BOT_DB_PATH)


def init():
    with closing(_conn()) as c, c:
        c.execute(
            """CREATE TABLE IF NOT EXISTS messages(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER, role TEXT, content TEXT, ts REAL)"""
        )
        c.execute(
            """CREATE TABLE IF NOT EXISTS feedback(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id INTEGER, chat_id INTEGER, value INTEGER, ts REAL)"""
        )


def add_message(chat_id: int, role: str, content: str) -> int:
    with closing(_conn()) as c, c:
        cur = c.execute(
            "INSERT INTO messages(chat_id, role, content, ts) VALUES (?,?,?,?)",
            (chat_id, role, content, time.time()),
        )
        return cur.lastrowid


def get_history(chat_id: int, limit: int = 4) -> list[dict]:
    with closing(_conn()) as c:
        rows = c.execute(
            "SELECT role, content FROM messages WHERE chat_id=? ORDER BY id DESC LIMIT ?",
            (chat_id, limit),
        ).fetchall()
    return [{"role": r, "content": t} for r, t in reversed(rows)]


def clear_history(chat_id: int):
    with closing(_conn()) as c, c:
        c.execute("DELETE FROM messages WHERE chat_id=?", (chat_id,))


def save_feedback(message_id: int, chat_id: int, value: int):
    with closing(_conn()) as c, c:
        c.execute(
            "INSERT INTO feedback(message_id, chat_id, value, ts) VALUES (?,?,?,?)",
            (message_id, chat_id, value, time.time()),
        )
