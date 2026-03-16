"""
---
domain: D-Execution
layer: organ
status: active
---
"""
from __future__ import annotations

import logging
import sqlite3
import time
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


class TaskState(Enum):
    """Lifecycle states for a persisted task record."""

    pending = "pending"
    running = "running"
    retrying = "retrying"
    completed = "completed"
    failed = "failed"
    cancelled = "cancelled"
    dead_letter = "dead_letter"


@dataclass
class TaskRecord:
    """Persistent snapshot of a task's lifecycle."""

    task_id: str
    intent: str
    state: TaskState = TaskState.pending
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    result: str = ""
    error: str = ""
    retry_count: int = 0

    def to_row(self) -> dict[str, Any]:
        d = asdict(self)
        d["state"] = self.state.value
        return d

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> TaskRecord:
        return cls(
            task_id=row["task_id"],
            intent=row["intent"],
            state=TaskState(row["state"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            result=row["result"],
            error=row["error"],
            retry_count=row["retry_count"],
        )


_CREATE_TABLE_SQL = """\
CREATE TABLE IF NOT EXISTS task_records (
    task_id     TEXT PRIMARY KEY,
    intent      TEXT NOT NULL,
    state       TEXT NOT NULL DEFAULT 'pending',
    created_at  REAL NOT NULL,
    updated_at  REAL NOT NULL,
    result      TEXT NOT NULL DEFAULT '',
    error       TEXT NOT NULL DEFAULT '',
    retry_count INTEGER NOT NULL DEFAULT 0
)
"""


class TaskStore:
    """SQLite-backed persistent store for task lifecycle records."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self._db_path = str(db_path)
        self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute(_CREATE_TABLE_SQL)
        self._conn.commit()
        _log.debug("[TaskStore] Initialised (db=%s)", self._db_path)

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def save(self, record: TaskRecord) -> None:
        """Upsert a task record."""
        record.updated_at = time.time()
        row = record.to_row()
        self._conn.execute(
            """\
            INSERT INTO task_records
                (task_id, intent, state, created_at, updated_at, result, error, retry_count)
            VALUES
                (:task_id, :intent, :state, :created_at, :updated_at, :result, :error, :retry_count)
            ON CONFLICT(task_id) DO UPDATE SET
                intent      = excluded.intent,
                state       = excluded.state,
                updated_at  = excluded.updated_at,
                result      = excluded.result,
                error       = excluded.error,
                retry_count = excluded.retry_count
            """,
            row,
        )
        self._conn.commit()

    def get(self, task_id: str) -> TaskRecord | None:
        """Fetch a single task record by ID, or ``None`` if missing."""
        cur = self._conn.execute(
            "SELECT * FROM task_records WHERE task_id = ?", (task_id,)
        )
        row = cur.fetchone()
        if row is None:
            return None
        return TaskRecord.from_row(dict(row))

    def list_by_state(self, state: TaskState) -> list[TaskRecord]:
        """Return all records matching *state*."""
        cur = self._conn.execute(
            "SELECT * FROM task_records WHERE state = ? ORDER BY created_at",
            (state.value,),
        )
        return [TaskRecord.from_row(dict(r)) for r in cur.fetchall()]

    # ── State machine helpers ─────────────────────────────────────────────────

    def transition(self, task_id: str, new_state: TaskState, **kwargs: Any) -> None:
        """Atomically move a task to *new_state* and apply extra field updates.

        Accepted keyword arguments: ``result``, ``error``, ``retry_count``.
        Raises ``KeyError`` if the task does not exist.
        """
        record = self.get(task_id)
        if record is None:
            raise KeyError(f"TaskStore: unknown task_id={task_id!r}")

        record.state = new_state
        record.updated_at = time.time()
        for key in ("result", "error", "retry_count"):
            if key in kwargs:
                setattr(record, key, kwargs[key])
        self.save(record)
        _log.debug(
            "[TaskStore] %s → %s %s", task_id, new_state.value, kwargs or ""
        )

    # ── Recovery ──────────────────────────────────────────────────────────────

    def recover_pending(self) -> list[TaskRecord]:
        """Find tasks stuck in ``running`` or ``retrying`` (likely crashed).

        Returns them ordered by ``created_at`` so the oldest crash is processed
        first.
        """
        cur = self._conn.execute(
            "SELECT * FROM task_records WHERE state IN (?, ?) ORDER BY created_at",
            (TaskState.running.value, TaskState.retrying.value),
        )
        return [TaskRecord.from_row(dict(r)) for r in cur.fetchall()]

    # ── Housekeeping ──────────────────────────────────────────────────────────

    def close(self) -> None:
        self._conn.close()
