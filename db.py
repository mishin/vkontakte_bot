"""Хранение истории диалогов в SQLite.

Соединение открывается лениво при первом обращении, поэтому модуль можно
использовать и внутри бота, и в отдельных скриптах. Для асинхронной работы
используется aiosqlite.
"""

from __future__ import annotations

import asyncio

import aiosqlite

from config import AI_MAX_HISTORY, DB_PATH

_SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    peer_id    INTEGER NOT NULL,
    role       TEXT    NOT NULL,
    content    TEXT    NOT NULL,
    created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_messages_peer_id ON messages (peer_id, id);
"""


class Database:
    """Простое хранилище сообщений с ограничением истории на диалог."""

    def __init__(self, path: str = DB_PATH, max_history: int = AI_MAX_HISTORY) -> None:
        self.path = path
        self.max_history = max_history
        self._conn: aiosqlite.Connection | None = None
        self._connect_lock = asyncio.Lock()
        self._write_lock = asyncio.Lock()

    async def connect(self) -> None:
        """Открыть соединение и создать схему (идемпотентно)."""
        async with self._connect_lock:
            if self._conn is not None:
                return
            conn = await aiosqlite.connect(self.path)
            conn.row_factory = aiosqlite.Row
            await conn.executescript(_SCHEMA)
            await conn.commit()
            self._conn = conn

    async def close(self) -> None:
        async with self._connect_lock:
            if self._conn is not None:
                await self._conn.close()
                self._conn = None

    async def _connection(self) -> aiosqlite.Connection:
        if self._conn is None:
            await self.connect()
        assert self._conn is not None
        return self._conn

    async def add_message(self, peer_id: int, role: str, content: str) -> None:
        """Добавить сообщение и оставить только последние max_history."""
        conn = await self._connection()
        async with self._write_lock:
            await conn.execute(
                "INSERT INTO messages (peer_id, role, content) VALUES (?, ?, ?)",
                (peer_id, role, content),
            )
            await conn.execute(
                """
                DELETE FROM messages
                WHERE peer_id = ?
                  AND id NOT IN (
                      SELECT id FROM messages
                      WHERE peer_id = ?
                      ORDER BY id DESC
                      LIMIT ?
                  )
                """,
                (peer_id, peer_id, self.max_history),
            )
            await conn.commit()

    async def get_history(
        self,
        peer_id: int,
        limit: int | None = None,
    ) -> list[dict[str, str]]:
        """Вернуть последние сообщения диалога в хронологическом порядке."""
        conn = await self._connection()
        limit = limit or self.max_history
        cursor = await conn.execute(
            "SELECT role, content FROM messages "
            "WHERE peer_id = ? ORDER BY id DESC LIMIT ?",
            (peer_id, limit),
        )
        rows = await cursor.fetchall()
        await cursor.close()
        return [
            {"role": row["role"], "content": row["content"]}
            for row in reversed(rows)
        ]

    async def clear_history(self, peer_id: int) -> None:
        """Удалить всю историю диалога."""
        conn = await self._connection()
        async with self._write_lock:
            await conn.execute("DELETE FROM messages WHERE peer_id = ?", (peer_id,))
            await conn.commit()


db = Database()
