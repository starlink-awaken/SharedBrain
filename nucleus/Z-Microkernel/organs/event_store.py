from __future__ import annotations

"""
---
Type: Organ
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Updated: 2026-03-08
Authority: 1
Keywords: [event, store, sqlite, cognitive-bus, persistence, replay, dead-letter]
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# EventStore ≡ System_Component
# 内涵 ≝ {topic, payload, publisher, subscribers, published_at, processed}
# 外延 ≝ {e | e ∈ Z-Microkernel ∧ bus_event(e)}
# 功能 ⊢ {Publish, Get, ListByTopic, ListUnprocessed, MarkProcessed, Replay, Prune}
# =============================================================================

import json
import logging
import sqlite3
import threading
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# BusEvent dataclass
# ---------------------------------------------------------------------------


@dataclass
class BusEvent:
    """Represents a single CognitiveBus event persisted to the store."""

    id: str
    topic: str
    payload: dict
    publisher: str
    subscribers: list[str]
    published_at: str
    processed: bool

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "topic": self.topic,
            "payload": self.payload,
            "publisher": self.publisher,
            "subscribers": self.subscribers,
            "published_at": self.published_at,
            "processed": self.processed,
        }


# ---------------------------------------------------------------------------
# EventStore
# ---------------------------------------------------------------------------


class EventStore:
    """Persistent event store for CognitiveBus.

    SQLite at ``data/db/core/event_store.db``.
    Enables event replay, dead-letter queue, and audit trail.
    Thread-safe: per-instance Lock.
    """

    _DEFAULT_DB: str = "data/db/core/event_store.db"
    _lock: threading.Lock

    def __init__(self, db_path: str | None = None) -> None:
        import os

        root = os.environ.get("BOS_ROOT", ".")
        resolved = db_path or self._DEFAULT_DB
        self._db_path = str(Path(root) / resolved)
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()
        _log.debug("[EventStore] db=%s", self._db_path)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self._db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS bus_events (
                    id           TEXT PRIMARY KEY,
                    topic        TEXT NOT NULL,
                    payload      TEXT NOT NULL DEFAULT '{}',
                    publisher    TEXT NOT NULL DEFAULT 'system',
                    subscribers  TEXT NOT NULL DEFAULT '[]',
                    published_at TEXT NOT NULL,
                    processed    INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_event_topic        ON bus_events(topic)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_event_published_at ON bus_events(published_at)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_event_processed    ON bus_events(processed)"
            )
            conn.commit()

    @staticmethod
    def _now() -> str:
        return datetime.now(UTC).isoformat()

    def _row_to_event(self, row: sqlite3.Row) -> BusEvent:
        return BusEvent(
            id=row["id"],
            topic=row["topic"],
            payload=json.loads(row["payload"]),
            publisher=row["publisher"],
            subscribers=json.loads(row["subscribers"]),
            published_at=row["published_at"],
            processed=bool(row["processed"]),
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def publish(
        self,
        topic: str,
        payload: dict,
        publisher: str,
        subscribers: list[str] | None = None,
    ) -> BusEvent:
        """Persist a new bus event and return it."""
        event = BusEvent(
            id=str(uuid.uuid4()),
            topic=topic,
            payload=payload,
            publisher=publisher,
            subscribers=subscribers or [],
            published_at=self._now(),
            processed=False,
        )
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO bus_events
                    (id, topic, payload, publisher, subscribers, published_at, processed)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.id,
                    event.topic,
                    json.dumps(event.payload),
                    event.publisher,
                    json.dumps(event.subscribers),
                    event.published_at,
                    int(event.processed),
                ),
            )
            conn.commit()
        _log.debug("[EventStore] published event %s topic=%s", event.id, topic)
        return event

    def get(self, event_id: str) -> BusEvent | None:
        """Return a single event by id, or *None* if not found."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM bus_events WHERE id = ?", (event_id,)
            ).fetchone()
        return self._row_to_event(row) if row else None

    def list_by_topic(self, topic: str, limit: int = 50) -> list[BusEvent]:
        """Return events for *topic*, newest first."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM bus_events WHERE topic = ? ORDER BY published_at DESC LIMIT ?",
                (topic, limit),
            ).fetchall()
        return [self._row_to_event(r) for r in rows]

    def list_unprocessed(self, topic: str | None = None) -> list[BusEvent]:
        """Return unprocessed events, optionally filtered by topic."""
        if topic is not None:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT * FROM bus_events
                    WHERE processed = 0 AND topic = ?
                    ORDER BY published_at ASC
                    """,
                    (topic,),
                ).fetchall()
        else:
            with self._connect() as conn:
                rows = conn.execute(
                    "SELECT * FROM bus_events WHERE processed = 0 ORDER BY published_at ASC"
                ).fetchall()
        return [self._row_to_event(r) for r in rows]

    def mark_processed(self, event_id: str) -> bool:
        """Mark an event as processed.

        Returns *True* if a row was updated, *False* if the event was not found.
        """
        with self._lock, self._connect() as conn:
            cur = conn.execute(
                "UPDATE bus_events SET processed = 1 WHERE id = ?", (event_id,)
            )
            conn.commit()
        updated = cur.rowcount > 0
        if updated:
            _log.debug("[EventStore] marked processed event %s", event_id)
        return updated

    def replay(self, topic: str, since: str | None = None) -> list[BusEvent]:
        """Replay all events for *topic*, optionally from *since* (inclusive).

        Returns events in chronological order (oldest first).
        """
        if since is not None:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT * FROM bus_events
                    WHERE topic = ? AND published_at >= ?
                    ORDER BY published_at ASC
                    """,
                    (topic, since),
                ).fetchall()
        else:
            with self._connect() as conn:
                rows = conn.execute(
                    "SELECT * FROM bus_events WHERE topic = ? ORDER BY published_at ASC",
                    (topic,),
                ).fetchall()
        return [self._row_to_event(r) for r in rows]

    def prune(self, older_than_days: int = 30) -> int:
        """Delete processed events older than *older_than_days* days.

        Returns the number of pruned rows.
        """
        cutoff = (datetime.now(UTC) - timedelta(days=older_than_days)).isoformat()
        with self._lock, self._connect() as conn:
            cur = conn.execute(
                "DELETE FROM bus_events WHERE processed = 1 AND published_at < ?",
                (cutoff,),
            )
            conn.commit()
        pruned = cur.rowcount
        _log.debug("[EventStore] pruned %d events older than %d days", pruned, older_than_days)
        return pruned


# ---------------------------------------------------------------------------
# CognitiveBus integration — lazy singleton, non-invasive
# ---------------------------------------------------------------------------

_event_store: EventStore | None = None


def _get_event_store() -> EventStore:
    """Lazy singleton factory for the shared EventStore."""
    global _event_store  # noqa: PLW0603
    if _event_store is None:
        _event_store = EventStore()
    return _event_store


def _wrap_cognitive_bus() -> None:
    """Non-invasively patch CognitiveBus.publish() to also persist events."""
    try:
        from nucleus.Z_Microkernel.mesh.bus.cognitive_bus import (
            CognitiveBus,  # type: ignore[import]
        )

        if getattr(CognitiveBus, "_event_store_patched", False):
            return  # already patched

        _original_publish = CognitiveBus.publish  # type: ignore[attr-defined]

        def _patched_publish(self, topic: str, payload: dict, **kwargs):  # type: ignore[no-untyped-def]
            result = _original_publish(self, topic, payload, **kwargs)
            try:
                publisher = getattr(self, "name", "cognitive_bus")
                _get_event_store().publish(topic, payload, publisher=publisher)
            except (KeyError, AttributeError) as exc:
                _log.debug("[EventStore] CognitiveBus wrap error (non-fatal): %s", exc)
            return result

        CognitiveBus.publish = _patched_publish  # type: ignore[method-assign]
        CognitiveBus._event_store_patched = True  # type: ignore[attr-defined]
        _log.debug("[EventStore] CognitiveBus.publish() wrapped for event persistence")
    except (ImportError, KeyError, AttributeError) as exc:
        _log.debug("[EventStore] CognitiveBus integration skipped: %s", exc)


# Attempt integration at import time (best-effort, non-blocking)
_wrap_cognitive_bus()
