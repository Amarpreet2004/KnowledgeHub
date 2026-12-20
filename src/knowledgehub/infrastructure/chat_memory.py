"""SQLite-backed, bounded conversation memory for the RAG chat endpoint."""
from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3
from threading import RLock
import time

from knowledgehub.config.settings import get_settings


class PersistentChatHistory:
    """Persist recent user/assistant turns in SQLite, isolated by user and session."""

    def __init__(
        self,
        *,
        db_path: Path | None = None,
        max_sessions: int = 512,
        max_messages: int = 20,
    ):
        self._db_path = db_path
        self.max_sessions = max_sessions
        self.max_messages = max_messages
        self._lock = RLock()
        self._initialised_paths: set[Path] = set()

    @contextmanager
    def _connect(self):
        path = self._db_path or get_settings().sqlite_database_path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(path)) as connection:
            with connection:
                if path not in self._initialised_paths:
                    self._initialise(connection)
                    self._initialised_paths.add(path)
                yield connection

    def _initialise(self, con: sqlite3.Connection) -> None:
        con.execute(
            """CREATE TABLE IF NOT EXISTS chat_sessions (
                user_id TEXT NOT NULL,
                role TEXT NOT NULL,
                session_id TEXT NOT NULL,
                updated_at REAL NOT NULL,
                PRIMARY KEY (user_id, role, session_id)
            )"""
        )
        con.execute(
            """CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                role TEXT NOT NULL,
                session_id TEXT NOT NULL,
                message_role TEXT NOT NULL,
                content TEXT NOT NULL
            )"""
        )
        con.execute(
            """CREATE INDEX IF NOT EXISTS idx_chat_messages_session
            ON chat_messages (user_id, role, session_id, id)"""
        )

    def get(self, user_id: str, role: str, session_id: str) -> list[dict[str, str]]:
        with self._lock, self._connect() as con:
            rows = con.execute(
                """SELECT message_role, content
                FROM chat_messages
                WHERE user_id = ? AND role = ? AND session_id = ?
                ORDER BY id ASC""",
                (user_id, role, session_id),
            ).fetchall()
            if rows:
                con.execute(
                    """UPDATE chat_sessions SET updated_at = ?
                    WHERE user_id = ? AND role = ? AND session_id = ?""",
                    (time.time(), user_id, role, session_id),
                )
            return [{"role": message_role, "content": content} for message_role, content in rows]

    def add_exchange(
        self, user_id: str, role: str, session_id: str, question: str, answer: str
    ) -> None:
        now = time.time()
        with self._lock, self._connect() as con:
            con.execute(
                """INSERT INTO chat_sessions (user_id, role, session_id, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id, role, session_id) DO UPDATE SET updated_at = excluded.updated_at""",
                (user_id, role, session_id, now),
            )
            con.executemany(
                """INSERT INTO chat_messages (user_id, role, session_id, message_role, content)
                VALUES (?, ?, ?, ?, ?)""",
                [
                    (user_id, role, session_id, "user", question),
                    (user_id, role, session_id, "assistant", answer),
                ],
            )
            con.execute(
                """DELETE FROM chat_messages
                WHERE user_id = ? AND role = ? AND session_id = ?
                  AND id NOT IN (
                      SELECT id FROM chat_messages
                      WHERE user_id = ? AND role = ? AND session_id = ?
                      ORDER BY id DESC
                      LIMIT ?
                  )""",
                (user_id, role, session_id, user_id, role, session_id, self.max_messages),
            )
            stale = con.execute(
                """SELECT user_id, role, session_id
                FROM chat_sessions
                ORDER BY updated_at DESC
                LIMIT -1 OFFSET ?""",
                (self.max_sessions,),
            ).fetchall()
            for stale_user, stale_role, stale_session in stale:
                con.execute(
                    "DELETE FROM chat_messages WHERE user_id = ? AND role = ? AND session_id = ?",
                    (stale_user, stale_role, stale_session),
                )
                con.execute(
                    "DELETE FROM chat_sessions WHERE user_id = ? AND role = ? AND session_id = ?",
                    (stale_user, stale_role, stale_session),
                )

    def clear(self, user_id: str, role: str, session_id: str) -> None:
        with self._lock, self._connect() as con:
            con.execute(
                "DELETE FROM chat_messages WHERE user_id = ? AND role = ? AND session_id = ?",
                (user_id, role, session_id),
            )
            con.execute(
                "DELETE FROM chat_sessions WHERE user_id = ? AND role = ? AND session_id = ?",
                (user_id, role, session_id),
            )


InMemoryChatHistory = PersistentChatHistory
chat_history = PersistentChatHistory()
