"""
JARVIS GOAT — Memory Database
SQLite-based conversation persistence and context recall.
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from utils.logger import logger
from utils.error_handler import handle_errors


class MemoryDB:
    """SQLite-backed conversation memory for JARVIS."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn: Optional[sqlite3.Connection] = None
        self._session_id: Optional[str] = None

    def initialize(self):
        """Create database and tables."""
        self._conn = sqlite3.connect(str(self.db_path))
        self._conn.row_factory = sqlite3.Row
        self._create_tables()
        self._session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        logger.info(f"✓ Memory DB initialized — session: {self._session_id}")

    def _create_tables(self):
        cursor = self._conn.cursor()

        # Conversations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                metadata TEXT DEFAULT '{}'
            )
        """)

        # User preferences table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS preferences (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        # Action history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS action_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action_type TEXT NOT NULL,
                params TEXT DEFAULT '{}',
                result TEXT DEFAULT '',
                timestamp TEXT NOT NULL
            )
        """)

        # Learned patterns table — stores successful command→action mappings
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS learned_patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                command TEXT NOT NULL,
                action TEXT NOT NULL,
                params TEXT DEFAULT '{}',
                success_count INTEGER DEFAULT 1,
                timestamp TEXT NOT NULL
            )
        """)

        # Create indexes for fast retrieval
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_conversations_session
            ON conversations(session_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_conversations_timestamp
            ON conversations(timestamp)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_learned_patterns_command
            ON learned_patterns(command)
        """)

        self._conn.commit()

    # ── Conversation Storage ───────────────────────────────────
    @handle_errors(user_message="Memory save problem, Boss.")
    def save_message(self, role: str, content: str, metadata: dict = None):
        """
        Save a conversation message.

        Args:
            role: 'user' or 'assistant'
            content: Message text
            metadata: Optional extra data (action, intent, etc.)
        """
        cursor = self._conn.cursor()
        cursor.execute(
            """INSERT INTO conversations
               (session_id, role, content, timestamp, metadata)
               VALUES (?, ?, ?, ?, ?)""",
            (
                self._session_id,
                role,
                content,
                datetime.now().isoformat(),
                json.dumps(metadata or {}),
            ),
        )
        self._conn.commit()

    def get_recent_messages(self, limit: int = 20) -> list[dict]:
        """
        Get the most recent conversation messages for LLM context.

        Returns list of {"role": "user"|"assistant", "content": "..."}
        """
        cursor = self._conn.cursor()
        cursor.execute(
            """SELECT role, content FROM conversations
               ORDER BY id DESC LIMIT ?""",
            (limit,),
        )
        rows = cursor.fetchall()
        # Reverse to chronological order
        return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]

    def get_session_messages(self, session_id: str = None) -> list[dict]:
        """Get all messages from a specific session."""
        sid = session_id or self._session_id
        cursor = self._conn.cursor()
        cursor.execute(
            """SELECT role, content, timestamp FROM conversations
               WHERE session_id = ? ORDER BY id""",
            (sid,),
        )
        return [dict(r) for r in cursor.fetchall()]

    # ── Preferences ────────────────────────────────────────────
    def set_preference(self, key: str, value: str):
        """Save or update a user preference."""
        cursor = self._conn.cursor()
        cursor.execute(
            """INSERT OR REPLACE INTO preferences (key, value, updated_at)
               VALUES (?, ?, ?)""",
            (key, value, datetime.now().isoformat()),
        )
        self._conn.commit()

    def get_preference(self, key: str, default: str = None) -> Optional[str]:
        """Retrieve a user preference."""
        cursor = self._conn.cursor()
        cursor.execute("SELECT value FROM preferences WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row["value"] if row else default

    # ── Action History ─────────────────────────────────────────
    def log_action(self, action_type: str, params: dict = None, result: str = ""):
        """Log an executed action for auditing."""
        cursor = self._conn.cursor()
        cursor.execute(
            """INSERT INTO action_history
               (action_type, params, result, timestamp)
               VALUES (?, ?, ?, ?)""",
            (
                action_type,
                json.dumps(params or {}),
                result,
                datetime.now().isoformat(),
            ),
        )
        self._conn.commit()

    # ── Learned Patterns ───────────────────────────────────────
    def save_learned_pattern(self, command: str, action: str, params: dict = None):
        """Save a successful command→action mapping for learning."""
        cursor = self._conn.cursor()
        # Check if similar pattern exists
        cursor.execute(
            """SELECT id, success_count FROM learned_patterns
               WHERE command = ? AND action = ?""",
            (command, action),
        )
        row = cursor.fetchone()
        if row:
            # Increment the success count
            cursor.execute(
                """UPDATE learned_patterns SET success_count = ?, timestamp = ?
                   WHERE id = ?""",
                (row["success_count"] + 1, datetime.now().isoformat(), row["id"]),
            )
        else:
            cursor.execute(
                """INSERT INTO learned_patterns
                   (command, action, params, timestamp)
                   VALUES (?, ?, ?, ?)""",
                (command, action, json.dumps(params or {}), datetime.now().isoformat()),
            )
        self._conn.commit()

    def get_learned_patterns(self, limit: int = 10) -> list[dict]:
        """Get most recent successful command→action patterns."""
        cursor = self._conn.cursor()
        cursor.execute(
            """SELECT command, action, params, success_count FROM learned_patterns
               ORDER BY success_count DESC, timestamp DESC LIMIT ?""",
            (limit,),
        )
        return [
            {
                "command": r["command"],
                "action": r["action"],
                "params": json.loads(r["params"]),
                "count": r["success_count"],
            }
            for r in cursor.fetchall()
        ]

    # ── Stats ──────────────────────────────────────────────────
    def get_stats(self) -> dict:
        """Get memory database statistics."""
        cursor = self._conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM conversations")
        total_messages = cursor.fetchone()["count"]
        cursor.execute(
            "SELECT COUNT(DISTINCT session_id) as count FROM conversations"
        )
        total_sessions = cursor.fetchone()["count"]
        return {
            "total_messages": total_messages,
            "total_sessions": total_sessions,
            "current_session": self._session_id,
        }

    # ── Cleanup ────────────────────────────────────────────────
    def close(self):
        """Close the database connection."""
        if self._conn:
            self._conn.close()
            self._conn = None
            logger.debug("Memory DB closed")
