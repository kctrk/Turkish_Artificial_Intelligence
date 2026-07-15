import sqlite3
import os
from pathlib import Path
from datetime import datetime

#.env'den gelmezse proje kökünde bot_data.db oluştur
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = os.getenv("SQLITE_DB_PATH", str(BASE_DIR / "bot_data.db"))

def get_connection():
    """SQLite bağlantısı döndürür."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Gerekli tablolar yoksa oluşturur."""
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL,
                stock INTEGER
            )
        """)

        conn.commit()

def save_message(session_id: str, role: str, message: str):
    """Tek bir mesajı kaydeder."""
    if not message:
        return
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO chat_history (session_id, role, message) VALUES (?,?,?)",
            (session_id, role, message)
        )
        conn.commit()

def get_chat_history(session_id: str, limit: int = 20) -> list[dict]:
    """Belirli bir session'ın son N mesajını kronolojik olarak döndürür."""
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT role, message, created_at
               FROM chat_history
               WHERE session_id =?
               ORDER BY created_at DESC LIMIT?""",
            (session_id, limit)
        ).fetchall()
        return [dict(r) for r in reversed(rows)]