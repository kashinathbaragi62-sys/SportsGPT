"""Dual SQLite / PostgreSQL persistence layer for Sportify AI."""

from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

try:
    import psycopg
    from psycopg.rows import dict_row
except ImportError:  # pragma: no cover - optional when running SQLite-only
    psycopg = None
    dict_row = None


def utc_now_iso() -> str:
    """Return an ISO-8601 UTC timestamp string."""
    return datetime.now(timezone.utc).isoformat()


class Database:
    """Thread-safe repository abstracting SQLite and PostgreSQL operations."""

    def __init__(self, sqlite_path: str, database_url: str = "") -> None:
        self.sqlite_path = sqlite_path
        self.database_url = database_url.strip()
        self.is_postgres = self.database_url.startswith(("postgres://", "postgresql://"))
        if self.is_postgres and psycopg is None:
            raise RuntimeError(
                "DATABASE_URL is set to PostgreSQL, but psycopg is not installed. "
                "Install dependencies from requirements.txt."
            )

    @property
    def backend_name(self) -> str:
        return "postgresql" if self.is_postgres else "sqlite"

    def _adapt_sql(self, sql: str) -> str:
        if self.is_postgres:
            return sql.replace("?", "%s")
        return sql

    @contextmanager
    def connection(self) -> Iterator[Any]:
        if self.is_postgres:
            conn = psycopg.connect(self.database_url, row_factory=dict_row)
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()
        else:
            db_file = Path(self.sqlite_path)
            db_file.parent.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(str(db_file), check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

    def _row_to_dict(self, row: Any) -> dict[str, Any] | None:
        if row is None:
            return None
        return dict(row)

    def init_db(self) -> None:
        """Create schema tables and indexes if they do not exist."""
        id_col = "SERIAL PRIMARY KEY" if self.is_postgres else "INTEGER PRIMARY KEY AUTOINCREMENT"
        statements = [
            f"""
            CREATE TABLE IF NOT EXISTS users (
                id {id_col},
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                preferred_language TEXT NOT NULL DEFAULT 'auto',
                created_at TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                user_id INTEGER NULL REFERENCES users(id) ON DELETE CASCADE,
                guest_token TEXT NULL,
                title TEXT NOT NULL,
                sport_category TEXT NOT NULL DEFAULT 'all',
                language TEXT NOT NULL DEFAULT 'auto',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                conversation_id TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                metadata_json TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL
            )
            """,
            "CREATE INDEX IF NOT EXISTS idx_conversations_user ON conversations(user_id)",
            "CREATE INDEX IF NOT EXISTS idx_conversations_guest ON conversations(guest_token)",
            "CREATE INDEX IF NOT EXISTS idx_messages_conv ON messages(conversation_id, created_at)",
        ]
        with self.connection() as conn:
            cur = conn.cursor()
            for stmt in statements:
                cur.execute(stmt)

    # ------------------------------------------------------------------
    # Users
    # ------------------------------------------------------------------
    def create_user(
        self,
        name: str,
        email: str,
        password_hash: str,
        preferred_language: str = "auto",
    ) -> dict[str, Any]:
        now = utc_now_iso()
        normalized_email = email.strip().lower()
        with self.connection() as conn:
            cur = conn.cursor()
            if self.is_postgres:
                cur.execute(
                    """
                    INSERT INTO users (name, email, password_hash, preferred_language, created_at)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id, name, email, preferred_language, created_at
                    """,
                    (name.strip(), normalized_email, password_hash, preferred_language, now),
                )
                row = cur.fetchone()
                return dict(row)

            cur.execute(
                """
                INSERT INTO users (name, email, password_hash, preferred_language, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name.strip(), normalized_email, password_hash, preferred_language, now),
            )
            user_id = cur.lastrowid
            return {
                "id": user_id,
                "name": name.strip(),
                "email": normalized_email,
                "preferred_language": preferred_language,
                "created_at": now,
            }

    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        normalized_email = email.strip().lower()
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                self._adapt_sql(
                    "SELECT id, name, email, password_hash, preferred_language, created_at "
                    "FROM users WHERE email = ?"
                ),
                (normalized_email,),
            )
            return self._row_to_dict(cur.fetchone())

    def get_user_by_id(self, user_id: int) -> dict[str, Any] | None:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                self._adapt_sql(
                    "SELECT id, name, email, preferred_language, created_at FROM users WHERE id = ?"
                ),
                (user_id,),
            )
            return self._row_to_dict(cur.fetchone())

    def update_user_language(self, user_id: int, language: str) -> None:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                self._adapt_sql("UPDATE users SET preferred_language = ? WHERE id = ?"),
                (language, user_id),
            )

    def claim_guest_conversations(self, guest_token: str, user_id: int) -> int:
        if not guest_token:
            return 0
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                self._adapt_sql(
                    "UPDATE conversations SET user_id = ? WHERE guest_token = ? AND user_id IS NULL"
                ),
                (user_id, guest_token),
            )
            return cur.rowcount or 0

    # ------------------------------------------------------------------
    # Conversations & Messages
    # ------------------------------------------------------------------
    def _owner_filter(self, user_id: int | None, guest_token: str | None) -> tuple[str, tuple[Any, ...]]:
        if user_id is not None and guest_token:
            return "(c.user_id = ? OR (c.user_id IS NULL AND c.guest_token = ?))", (user_id, guest_token)
        if user_id is not None:
            return "c.user_id = ?", (user_id,)
        if guest_token:
            return "(c.user_id IS NULL AND c.guest_token = ?)", (guest_token,)
        return "1 = 0", ()

    def create_conversation(
        self,
        user_id: int | None = None,
        guest_token: str | None = None,
        title: str = "New Sports Chat",
        sport_category: str = "all",
        language: str = "auto",
    ) -> dict[str, Any]:
        conv_id = str(uuid.uuid4())
        now = utc_now_iso()
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                self._adapt_sql(
                    """
                    INSERT INTO conversations
                        (id, user_id, guest_token, title, sport_category, language, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """
                ),
                (conv_id, user_id, guest_token, title.strip() or "New Sports Chat", sport_category, language, now, now),
            )
        return {
            "id": conv_id,
            "user_id": user_id,
            "title": title.strip() or "New Sports Chat",
            "sport_category": sport_category,
            "language": language,
            "created_at": now,
            "updated_at": now,
            "message_count": 0,
            "last_message_preview": "",
        }

    def list_conversations(
        self,
        user_id: int | None = None,
        guest_token: str | None = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        where_clause, owner_params = self._owner_filter(user_id, guest_token)
        sql = f"""
            SELECT
                c.id,
                c.user_id,
                c.title,
                c.sport_category,
                c.language,
                c.created_at,
                c.updated_at,
                COUNT(m.id) AS message_count,
                COALESCE(
                    (
                        SELECT m2.content
                        FROM messages m2
                        WHERE m2.conversation_id = c.id
                        ORDER BY m2.created_at DESC
                        LIMIT 1
                    ),
                    ''
                ) AS last_message_preview
            FROM conversations c
            LEFT JOIN messages m ON m.conversation_id = c.id
            WHERE {where_clause}
            GROUP BY c.id
            ORDER BY c.updated_at DESC
            LIMIT ?
        """
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(self._adapt_sql(sql), (*owner_params, limit))
            rows = [dict(r) for r in cur.fetchall()]
        for row in rows:
            preview = row.get("last_message_preview") or ""
            row["last_message_preview"] = (preview[:90] + "...") if len(preview) > 90 else preview
        return rows

    def get_conversation(
        self,
        conversation_id: str,
        user_id: int | None = None,
        guest_token: str | None = None,
    ) -> dict[str, Any] | None:
        where_clause, owner_params = self._owner_filter(user_id, guest_token)
        sql = f"""
            SELECT c.id, c.user_id, c.title, c.sport_category, c.language, c.created_at, c.updated_at
            FROM conversations c
            WHERE c.id = ? AND {where_clause}
        """
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(self._adapt_sql(sql), (conversation_id, *owner_params))
            return self._row_to_dict(cur.fetchone())

    def update_conversation(
        self,
        conversation_id: str,
        title: str | None = None,
        sport_category: str | None = None,
        language: str | None = None,
    ) -> None:
        fields: list[str] = ["updated_at = ?"]
        params: list[Any] = [utc_now_iso()]
        if title is not None:
            fields.append("title = ?")
            params.append(title[:80])
        if sport_category is not None:
            fields.append("sport_category = ?")
            params.append(sport_category)
        if language is not None:
            fields.append("language = ?")
            params.append(language)
        params.append(conversation_id)

        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                self._adapt_sql(f"UPDATE conversations SET {', '.join(fields)} WHERE id = ?"),
                tuple(params),
            )

    def delete_conversation(
        self,
        conversation_id: str,
        user_id: int | None = None,
        guest_token: str | None = None,
    ) -> bool:
        conv = self.get_conversation(conversation_id, user_id=user_id, guest_token=guest_token)
        if not conv:
            return False
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(self._adapt_sql("DELETE FROM conversations WHERE id = ?"), (conversation_id,))
            return (cur.rowcount or 0) > 0

    def clear_conversation_messages(
        self,
        conversation_id: str,
        user_id: int | None = None,
        guest_token: str | None = None,
    ) -> bool:
        conv = self.get_conversation(conversation_id, user_id=user_id, guest_token=guest_token)
        if not conv:
            return False
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(self._adapt_sql("DELETE FROM messages WHERE conversation_id = ?"), (conversation_id,))
            cur.execute(
                self._adapt_sql("UPDATE conversations SET updated_at = ?, title = ? WHERE id = ?"),
                (utc_now_iso(), "New Sports Chat", conversation_id),
            )
        return True

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        msg_id = str(uuid.uuid4())
        now = utc_now_iso()
        meta = metadata or {}
        meta_json = json.dumps(meta, ensure_ascii=False)
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                self._adapt_sql(
                    """
                    INSERT INTO messages (id, conversation_id, role, content, metadata_json, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """
                ),
                (msg_id, conversation_id, role, content, meta_json, now),
            )
            cur.execute(
                self._adapt_sql("UPDATE conversations SET updated_at = ? WHERE id = ?"),
                (now, conversation_id),
            )
        return {
            "id": msg_id,
            "conversation_id": conversation_id,
            "role": role,
            "content": content,
            "metadata": meta,
            "created_at": now,
        }

    def get_messages(self, conversation_id: str, limit: int = 100) -> list[dict[str, Any]]:
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(
                self._adapt_sql(
                    """
                    SELECT id, conversation_id, role, content, metadata_json, created_at
                    FROM messages
                    WHERE conversation_id = ?
                    ORDER BY created_at ASC
                    LIMIT ?
                    """
                ),
                (conversation_id, limit),
            )
            results: list[dict[str, Any]] = []
            for row in cur.fetchall():
                item = dict(row)
                raw_meta = item.pop("metadata_json", "{}") or "{}"
                try:
                    item["metadata"] = json.loads(raw_meta)
                except json.JSONDecodeError:
                    item["metadata"] = {}
                results.append(item)
            return results
