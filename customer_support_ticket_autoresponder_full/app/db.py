import sqlite3
from app.config import DB_PATH

def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            customer_email TEXT,
            category TEXT NOT NULL,
            confidence REAL NOT NULL,
            suggested_reply TEXT NOT NULL,
            sources_json TEXT NOT NULL,
            generation_mode TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending_review',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """)

def save_ticket(message, customer_email, category, confidence, reply, sources_json, generation_mode):
    with get_conn() as conn:
        cur = conn.execute(
            """INSERT INTO tickets
            (message, customer_email, category, confidence, suggested_reply, sources_json, generation_mode)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (message, customer_email, category, confidence, reply, sources_json, generation_mode)
        )
        return cur.lastrowid

def list_tickets(limit=100):
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM tickets ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]

def update_status(ticket_id, status):
    with get_conn() as conn:
        cur = conn.execute("UPDATE tickets SET status=? WHERE id=?", (status, ticket_id))
        return cur.rowcount > 0
