"""
JARVIS GOAT — Memory System
SQLite-based conversation persistence and context recall.
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

from utils.logger import logger
from utils.error_handler import handle_errors


class Memory:
    """Persistent memory system for JARVIS using SQLite."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._conn = None
        self._init_db()
        logger.info(f"Memory initialized — db={db_path}")

    def _init_db(self):
        """Initialize database tables."""
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        cursor = self._conn.cursor()

        # Conversations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                source TEXT DEFAULT 'LOCAL',
                metadata TEXT DEFAULT '{}'
            )
        """)

        # Actions log table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                action_type TEXT NOT NULL,
                details TEXT,
                source TEXT DEFAULT 'LOCAL',
                success BOOLEAN DEFAULT 1
            )
        """)

        # User preferences table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_preferences (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        # Routines/Patterns table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS routines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hour INTEGER,
                day_of_week INTEGER,
                action TEXT,
                frequency INTEGER DEFAULT 1,
                last_seen TEXT
            )
        """)

        self._conn.commit()
        logger.debug("Database tables initialized")

    # ── Conversation Memory ──────────────────────────────────────

    def save_message(
        self,
        role: str,
        content: str,
        source: str = "LOCAL",
        metadata: dict = None,
    ):
        """Save a conversation message."""
        cursor = self._conn.cursor()
        cursor.execute(
            "INSERT INTO conversations (timestamp, role, content, source, metadata) VALUES (?, ?, ?, ?, ?)",
            (
                datetime.now().isoformat(),
                role,
                content,
                source,
                json.dumps(metadata or {}),
            ),
        )
        self._conn.commit()
        logger.debug(f"Saved message: [{role}] {content[:60]}...")

    def get_recent_messages(self, count: int = 20) -> List[Dict[str, str]]:
        """Get the most recent conversation messages for LLM context."""
        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT role, content FROM conversations ORDER BY id DESC LIMIT ?",
            (count,),
        )
        rows = cursor.fetchall()
        # Reverse to get chronological order
        messages = [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]
        return messages

    def search_conversations(self, query: str, limit: int = 10) -> List[Dict]:
        """Search conversations containing a query string."""
        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT timestamp, role, content FROM conversations WHERE content LIKE ? ORDER BY id DESC LIMIT ?",
            (f"%{query}%", limit),
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_conversation_count(self) -> int:
        """Get total number of conversation messages."""
        cursor = self._conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM conversations")
        return cursor.fetchone()["count"]

    # ── Actions Log ──────────────────────────────────────────────

    def log_action(
        self,
        action_type: str,
        details: str = "",
        source: str = "LOCAL",
        success: bool = True,
    ):
        """Log an action performed by JARVIS."""
        cursor = self._conn.cursor()
        cursor.execute(
            "INSERT INTO actions (timestamp, action_type, details, source, success) VALUES (?, ?, ?, ?, ?)",
            (datetime.now().isoformat(), action_type, details, source, success),
        )
        self._conn.commit()

    def get_recent_actions(self, count: int = 10) -> List[Dict]:
        """Get recent actions."""
        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT * FROM actions ORDER BY id DESC LIMIT ?", (count,)
        )
        return [dict(row) for row in cursor.fetchall()]

    # ── User Preferences ─────────────────────────────────────────

    def set_preference(self, key: str, value: str):
        """Set a user preference."""
        cursor = self._conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO user_preferences (key, value, updated_at) VALUES (?, ?, ?)",
            (key, value, datetime.now().isoformat()),
        )
        self._conn.commit()
        logger.debug(f"Preference set: {key}={value}")

    def get_preference(self, key: str, default: str = None) -> Optional[str]:
        """Get a user preference."""
        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT value FROM user_preferences WHERE key = ?", (key,)
        )
        row = cursor.fetchone()
        return row["value"] if row else default

    # ── Context Building ─────────────────────────────────────────

    def build_context(self, user_input: str, window: int = 20) -> List[Dict[str, str]]:
        """
        Build conversation context for the LLM.
        Includes recent messages and any relevant past context.
        """
        messages = self.get_recent_messages(window)

        # Check if user references something old
        keywords = ["pehle", "kal", "last time", "yaad", "remember", "previous"]
        if any(kw in user_input.lower() for kw in keywords):
            # Search for relevant past conversations
            search_results = self.search_conversations(user_input, limit=5)
            if search_results:
                context_summary = "Relevant past conversations:\n"
                for r in search_results[:3]:
                    context_summary += f"  [{r['timestamp'][:10]}] {r['role']}: {r['content'][:100]}\n"

                messages.insert(0, {
                    "role": "system",
                    "content": context_summary,
                })

        return messages

    # ── Cleanup ──────────────────────────────────────────────────

    def close(self):
        """Close database connection."""
        if self._conn:
            self._conn.close()
            logger.debug("Memory database closed")

    def clear_all(self):
        """Clear all memory (use with caution)."""
        cursor = self._conn.cursor()
        cursor.execute("DELETE FROM conversations")
        cursor.execute("DELETE FROM actions")
        self._conn.commit()
        logger.warning("All memory cleared")
