from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


class Storage:
    def __init__(self, db_path: str) -> None:
        self.db_path = Path(db_path)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def _initialize(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sent_items (
                    item_id TEXT PRIMARY KEY,
                    title TEXT,
                    url TEXT NOT NULL,
                    sent_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.execute(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS idx_sent_items_item_id
                ON sent_items(item_id)
                """
            )

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        conn = self._connect()
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def has_item(self, item_id: str) -> bool:
        with self._connection() as conn:
            row = conn.execute(
                "SELECT 1 FROM sent_items WHERE item_id = ? LIMIT 1",
                (item_id,),
            ).fetchone()
            return row is not None

    def mark_sent(self, item_id: str, title: str, url: str) -> bool:
        try:
            with self._connection() as conn:
                conn.execute(
                    "INSERT INTO sent_items (item_id, title, url) VALUES (?, ?, ?)",
                    (item_id, title, url),
                )
            return True
        except sqlite3.IntegrityError:
            return False
