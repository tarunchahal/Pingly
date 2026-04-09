import sqlite3
from typing import List, Dict, Optional
from datetime import datetime
from config import DB_PATH
from utils.helpers import setup_logger

logger = setup_logger(__name__)

def get_connection():
    """Return a database connection. Using a new connection per call prevents thread issues."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    """Create the reminders table if it doesn't exist."""
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id TEXT NOT NULL,
                    task TEXT NOT NULL,
                    remind_at DATETIME NOT NULL,
                    repeat_type TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            logger.info("Database table verified/created successfully.")
    except Exception as e:
        logger.error(f"Error creating table: {str(e)}")

def add_reminder(chat_id: str, task: str, remind_at: datetime, repeat_type: Optional[str] = None) -> int:
    """Add a new reminder to the database and return its auto-incremented ID."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO reminders (chat_id, task, remind_at, repeat_type, status) 
               VALUES (?, ?, ?, ?, 'pending')''',
            (str(chat_id), task, remind_at.isoformat(), repeat_type)
        )
        conn.commit()
        return cursor.lastrowid

def get_user_reminders(chat_id: str) -> List[Dict]:
    """Get all pending reminders for a specific user."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM reminders WHERE chat_id = ? AND status = 'pending' ORDER BY remind_at",
            (str(chat_id),)
        )
        return [dict(row) for row in cursor.fetchall()]

def get_pending_reminders() -> List[Dict]:
    """Get all pending reminders for all users (used during bot startup)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM reminders WHERE status = 'pending'")
        return [dict(row) for row in cursor.fetchall()]

def delete_reminder(reminder_id: int) -> bool:
    """Delete a reminder by its ID."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
        conn.commit()
        return cursor.rowcount > 0

def clear_user_reminders(chat_id: str) -> bool:
    """Clear all pending reminders for a specific user."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM reminders WHERE chat_id = ?", (str(chat_id),))
        conn.commit()
        return cursor.rowcount > 0

def mark_sent(reminder_id: int):
    """Mark a reminder as successfully sent."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE reminders SET status = 'sent' WHERE id = ?", (reminder_id,))
        conn.commit()

# Initialize database schema automatically when the module is imported
create_table()
