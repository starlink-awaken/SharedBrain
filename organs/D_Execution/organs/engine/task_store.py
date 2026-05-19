from __future__ import annotations

"""
---
domain: D-Execution
layer: organ
status: active
Version: 1.1.0 (Aligned)
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Task Store ≡ Module
# 内涵 ≝ {Task, Store}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TaskStore)}
# 功能 ⊢ {Task_Store, Init_Task, Validate_Store}
# =============================================================================



import asyncio
import json
import logging
import sqlite3
import threading
import time
from collections.abc import Mapping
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
    decomposed = "decomposed"  # [RFC-026] Legacy compatibility for visions


@dataclass
class TaskRecord:
    """Persistent snapshot of a task's lifecycle (RFC-013/026 Aligned)."""

    task_id: str
    intent: str
    state: TaskState = TaskState.pending
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    result: str = ""
    error: str = ""
    retry_count: int = 0
    max_retries: int = 3
    retry_delay: float = 1.0
    backoff_factor: float = 2.0
    next_retry_at: float | None = None
    priority: int = 5
    deadline: float | None = None
    worker_id: str = ""
    estimated_eu: float = 1.0
    role_id: str = ""
    task_type: str = ""
    parent_id: str = ""  # Link to parent vision or task
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not (1 <= self.priority <= 10):
            msg = f"priority must be 1-10, got {self.priority}"
            raise ValueError(msg)

    def to_row(self) -> dict[str, Any]:
        d = asdict(self)
        d["state"] = self.state.value
        d["metadata"] = json.dumps(self.metadata)
        return d

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> TaskRecord:
        raw_meta = row.get("metadata")
        metadata = json.loads(raw_meta) if raw_meta else {}
        return cls(
            task_id=row["task_id"],
            intent=row["intent"],
            state=TaskState(row["state"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            result=row["result"],
            error=row["error"],
            retry_count=row["retry_count"],
            max_retries=row.get("max_retries", 3),
            retry_delay=row.get("retry_delay", 1.0),
            backoff_factor=row.get("backoff_factor", 2.0),
            next_retry_at=row.get("next_retry_at"),
            priority=row.get("priority", 5),
            deadline=row.get("deadline"),
            worker_id=row.get("worker_id", ""),
            estimated_eu=row.get("estimated_eu", 1.0),
            role_id=row.get("role_id", ""),
            task_type=row.get("task_type", ""),
            parent_id=row.get("parent_id", ""),
            metadata=metadata,
        )


LEGACY_VISION_STATUS_MAP: dict[str, TaskState] = {
    "PENDING": TaskState.pending,
    "ACTIVE": TaskState.running,
    "DECOMPOSED": TaskState.decomposed,
}

LEGACY_TASK_STATUS_MAP: dict[str, TaskState] = {
    "PENDING": TaskState.pending,
    "ACTIVE": TaskState.running,
    "DISPATCHED": TaskState.running,
}


def _legacy_status_case(column_name: str, status_map: dict[str, TaskState]) -> str:
    cases = " ".join(
        f"WHEN '{legacy_state}' THEN '{normalized_state.value}'"
        for legacy_state, normalized_state in status_map.items()
    )
    return f"CASE {column_name} {cases} END"


def _legacy_status_filter(status_map: dict[str, TaskState]) -> str:
    return ", ".join(f"'{legacy_state}'" for legacy_state in status_map)


_CREATE_TABLE_SQL = """\
CREATE TABLE IF NOT EXISTS task_records (
    task_id        TEXT PRIMARY KEY,
    intent         TEXT NOT NULL,
    state          TEXT NOT NULL DEFAULT 'pending',
    created_at     REAL NOT NULL,
    updated_at     REAL NOT NULL,
    result         TEXT NOT NULL DEFAULT '',
    error          TEXT NOT NULL DEFAULT '',
    retry_count    INTEGER NOT NULL DEFAULT 0,
    max_retries    INTEGER NOT NULL DEFAULT 3,
    retry_delay    REAL NOT NULL DEFAULT 1.0,
    backoff_factor REAL NOT NULL DEFAULT 2.0,
    next_retry_at  REAL,
    priority       INTEGER NOT NULL DEFAULT 5,
    deadline       REAL,
    worker_id      TEXT NOT NULL DEFAULT '',
    estimated_eu   REAL NOT NULL DEFAULT 1.0,
    role_id        TEXT NOT NULL DEFAULT '',
    task_type      TEXT NOT NULL DEFAULT '',
    parent_id      TEXT NOT NULL DEFAULT '',
    metadata       TEXT NOT NULL DEFAULT '{}'
)
"""

_MIGRATE_COLUMNS = [
    ("max_retries", "INTEGER NOT NULL DEFAULT 3"),
    ("retry_delay", "REAL NOT NULL DEFAULT 1.0"),
    ("backoff_factor", "REAL NOT NULL DEFAULT 2.0"),
    ("next_retry_at", "REAL"),
    ("priority", "INTEGER NOT NULL DEFAULT 5"),
    ("deadline", "REAL"),
    ("worker_id", "TEXT NOT NULL DEFAULT ''"),
    ("estimated_eu", "REAL NOT NULL DEFAULT 1.0"),
    ("role_id", "TEXT NOT NULL DEFAULT ''"),
    ("task_type", "TEXT NOT NULL DEFAULT ''"),
    ("parent_id", "TEXT NOT NULL DEFAULT ''"),
    ("metadata", "TEXT NOT NULL DEFAULT '{}'"),
]

_TERMINAL_TASK_STATES = frozenset(
    {
        TaskState.completed,
        TaskState.failed,
        TaskState.dead_letter,
        TaskState.cancelled,
    }
)
_TRANSITION_UPDATE_FIELDS = ("result", "error", "retry_count", "next_retry_at", "worker_id")


def _existing_columns(conn: sqlite3.Connection, table_name: str) -> set[str]:
    rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    return {row[1] for row in rows}


def _apply_transition_updates(record: TaskRecord, updates: Mapping[str, object]) -> None:
    for key in _TRANSITION_UPDATE_FIELDS:
        if key in updates:
            setattr(record, key, updates[key])


def _migrate_legacy_rows(
    conn: sqlite3.Connection,
    *,
    source_table: str,
    insert_sql: str,
    success_message: str,
) -> None:
    try:
        conn.execute(insert_sql)
        conn.execute(f"DROP TABLE {source_table}")
        _log.info(success_message)
    except sqlite3.OperationalError:
        pass


class TaskStore:
    """SQLite-backed persistent store for task lifecycle records."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self._db_path = str(db_path)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute(_CREATE_TABLE_SQL)
        self._migrate_schema()
        self._auto_migrate_from_legacy()  # [RFC-026] 自动从旧表搬运数据
        self._conn.commit()
        self._task_event: asyncio.Event | None = None
        _log.debug("[TaskStore] Initialised (db=%s)", self._db_path)

    def _auto_migrate_from_legacy(self) -> None:
        """[RFC-026] 自动检测旧表并迁移 pending/queued 任务，完成后销毁旧表。"""
        vision_state_case = _legacy_status_case("status", LEGACY_VISION_STATUS_MAP)
        vision_status_filter = _legacy_status_filter(LEGACY_VISION_STATUS_MAP)
        task_state_case = _legacy_status_case("status", LEGACY_TASK_STATUS_MAP)
        task_status_filter = _legacy_status_filter(LEGACY_TASK_STATUS_MAP)

        _migrate_legacy_rows(
            self._conn,
            source_table="visions",
            insert_sql=f"""
                INSERT OR IGNORE INTO task_records (task_id, intent, state, task_type, created_at, updated_at)
                SELECT id, content, {vision_state_case}, 'vision', created_at, created_at FROM visions
                WHERE status IN ({vision_status_filter})
                """,
            success_message="[TaskStore] Migrated and DROPPED legacy 'visions' table.",
        )
        _migrate_legacy_rows(
            self._conn,
            source_table="tasks",
            insert_sql=f"""
                INSERT OR IGNORE INTO task_records (task_id, parent_id, intent, state, task_type, created_at, updated_at)
                SELECT id, parent_id, summary, {task_state_case}, 'task', created_at, updated_at FROM tasks
                WHERE status IN ({task_status_filter})
                """,
            success_message="[TaskStore] Migrated and DROPPED legacy 'tasks' table.",
        )

    def _migrate_schema(self) -> None:
        """Add missing columns to an existing table (idempotent)."""
        existing = _existing_columns(self._conn, "task_records")
        for col_name, col_def in _MIGRATE_COLUMNS:
            if col_name not in existing:
                self._conn.execute(f"ALTER TABLE task_records ADD COLUMN {col_name} {col_def}")
                _log.info("[TaskStore] Migrated: added column %s", col_name)

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def fetch_one(
        self, query: str, params: tuple[Any, ...] = ()
    ) -> sqlite3.Row | None:
        """Execute a read query and return a single row."""
        with self._lock:
            cur = self._conn.execute(query, params)
            return cur.fetchone()

    def fetch_all(
        self, query: str, params: tuple[Any, ...] = ()
    ) -> list[sqlite3.Row]:
        """Execute a read query and return all rows."""
        with self._lock:
            cur = self._conn.execute(query, params)
            return cur.fetchall()

    def save(self, record: TaskRecord) -> None:
        """Upsert a task record."""
        record.updated_at = time.time()
        row = record.to_row()
        with self._lock:
            self._conn.execute(
                """\
                INSERT INTO task_records
                    (task_id, intent, state, created_at, updated_at,
                     result, error, retry_count,
                     max_retries, retry_delay, backoff_factor, next_retry_at,
                     priority, deadline, worker_id,
                     estimated_eu, role_id, task_type, parent_id, metadata)
                VALUES
                    (:task_id, :intent, :state, :created_at, :updated_at,
                     :result, :error, :retry_count,
                     :max_retries, :retry_delay, :backoff_factor, :next_retry_at,
                     :priority, :deadline, :worker_id,
                     :estimated_eu, :role_id, :task_type, :parent_id, :metadata)
                ON CONFLICT(task_id) DO UPDATE SET
                    intent         = excluded.intent,
                    state          = excluded.state,
                    updated_at     = excluded.updated_at,
                    result         = excluded.result,
                    error          = excluded.error,
                    retry_count    = excluded.retry_count,
                    max_retries    = excluded.max_retries,
                    retry_delay    = excluded.retry_delay,
                    backoff_factor = excluded.backoff_factor,
                    next_retry_at  = excluded.next_retry_at,
                    priority       = excluded.priority,
                    deadline       = excluded.deadline,
                    worker_id      = excluded.worker_id,
                    estimated_eu   = excluded.estimated_eu,
                    role_id        = excluded.role_id,
                    task_type      = excluded.task_type,
                    parent_id      = excluded.parent_id,
                    metadata       = excluded.metadata
                """,
                row,
            )
            self._conn.commit()
        self._notify_task()

    def get(self, task_id: str) -> TaskRecord | None:
        """Fetch a single task record by ID, or ``None`` if missing."""
        row = self.fetch_one("SELECT * FROM task_records WHERE task_id = ?", (task_id,))
        if row is None:
            return None
        return TaskRecord.from_row(dict(row))

    def list_by_state(self, state: TaskState) -> list[TaskRecord]:
        """Return all records matching *state*."""
        rows = self.fetch_all(
            "SELECT * FROM task_records WHERE state = ? ORDER BY created_at",
            (state.value,),
        )
        return [TaskRecord.from_row(dict(r)) for r in rows]

    # ── State machine helpers ─────────────────────────────────────────────────

    def transition(self, task_id: str, new_state: TaskState, **kwargs: object) -> None:
        """Atomically move a task to *new_state* and apply extra field updates. (RFC-028 Guarded)

        Accepted keyword arguments: ``result``, ``error``, ``retry_count``,
        ``worker_id``.
        Raises ``ValueError`` if transition is illegal.
        Raises ``KeyError`` if the task does not exist.
        """
        record = self.get(task_id)
        if record is None:
            raise KeyError(f"TaskStore: unknown task_id={task_id!r}")

        # [RFC-028] Invariant Guard: Prevent movement out of terminal states
        if record.state in _TERMINAL_TASK_STATES and new_state not in _TERMINAL_TASK_STATES:
            _log.warning(
                f"🛑 [TaskStore] Illegal transition attempt: {task_id} {record.state.value} -> {new_state.value}"
            )
            raise ValueError(
                f"Cannot transition task {task_id} from terminal state {record.state.value} to {new_state.value}"
            )

        record.state = new_state
        record.updated_at = time.time()
        _apply_transition_updates(record, kwargs)
        self.save(record)
        _log.debug("[TaskStore] %s → %s %s", task_id, new_state.value, kwargs or "")

    def claim_next_priority(self, worker_id: str) -> TaskRecord | None:
        """Atomically claim the highest-priority pending task.

        Priority 1 = highest.  Within equal priority, earlier deadlines
        come first (``NULL`` deadlines sort last).  Ties broken by
        ``created_at`` ascending.

        Returns the claimed :class:`TaskRecord` or ``None``.
        """
        with self._lock:
            cur = self._conn.execute(
                """\
                SELECT * FROM task_records
                WHERE state = ?
                ORDER BY priority ASC,
                         CASE WHEN deadline IS NULL THEN 1 ELSE 0 END,
                         deadline ASC,
                         created_at ASC
                LIMIT 1
                """,
                (TaskState.pending.value,),
            )
            row = cur.fetchone()
            if row is None:
                return None

            task_id = row["task_id"]
            now = time.time()
            updated = self._conn.execute(
                """\
                UPDATE task_records
                SET state = ?, worker_id = ?, updated_at = ?
                WHERE task_id = ? AND state = ?
                """,
                (TaskState.running.value, worker_id, now, task_id, TaskState.pending.value),
            )
            self._conn.commit()

        if updated.rowcount == 0:
            return None

        record = self.get(task_id)
        return record

    # ── Retry with exponential backoff ───────────────────────────────────────

    def schedule_retry(self, task_id: str) -> bool:
        """Schedule a retry with exponential backoff.

        Returns ``True`` if the task was scheduled for retry, ``False`` if
        max retries have been exceeded (task moves to ``dead_letter``).
        """
        record = self.get(task_id)
        if record is None:
            raise KeyError(f"TaskStore: unknown task_id={task_id!r}")

        if record.retry_count >= record.max_retries:
            record.state = TaskState.dead_letter
            record.updated_at = time.time()
            self.save(record)
            _log.warning(
                "[TaskStore] %s → dead_letter (retries exhausted: %d/%d)",
                task_id,
                record.retry_count,
                record.max_retries,
            )
            return False

        delay = record.retry_delay * (record.backoff_factor**record.retry_count)
        record.retry_count += 1
        record.next_retry_at = time.time() + delay
        record.state = TaskState.retrying
        record.updated_at = time.time()
        self.save(record)
        _log.info(
            "[TaskStore] %s → retrying (attempt %d/%d, delay=%.1fs)",
            task_id,
            record.retry_count,
            record.max_retries,
            delay,
        )
        return True

    def get_retryable_tasks(self) -> list[TaskRecord]:
        """Get tasks where status='retrying' AND next_retry_at <= now."""
        now = time.time()
        rows = self.fetch_all(
            "SELECT * FROM task_records "
            "WHERE state = ? AND next_retry_at IS NOT NULL AND next_retry_at <= ? "
            "ORDER BY next_retry_at",
            (TaskState.retrying.value, now),
        )
        return [TaskRecord.from_row(dict(r)) for r in rows]

    # ── Recovery ──────────────────────────────────────────────────────────────

    def recover_pending(self) -> list[TaskRecord]:
        """Find tasks stuck in ``running`` or ``retrying`` (likely crashed).

        Returns them ordered by ``created_at`` so the oldest crash is processed
        first.
        """
        rows = self.fetch_all(
            "SELECT * FROM task_records WHERE state IN (?, ?) ORDER BY created_at",
            (TaskState.running.value, TaskState.retrying.value),
        )
        return [TaskRecord.from_row(dict(r)) for r in rows]

    # ── Event notification ────────────────────────────────────────────────────

    def _ensure_event(self) -> asyncio.Event:
        """Lazily create the asyncio.Event bound to the current loop."""
        if self._task_event is None:
            self._task_event = asyncio.Event()
        return self._task_event

    def _notify_task(self) -> None:
        """Signal that a task was saved (thread-safe)."""
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            return
        evt = self._ensure_event()
        loop.call_soon_threadsafe(evt.set)

    async def wait_for_task(self, timeout: float = 5.0) -> bool:
        """Wait for a task notification or until *timeout* elapses.

        Returns ``True`` if a notification was received, ``False`` on timeout.
        The event is cleared after returning so subsequent waits block again.
        """
        evt = self._ensure_event()
        try:
            await asyncio.wait_for(evt.wait(), timeout=timeout)
            return True
        except TimeoutError:
            return False
        finally:
            evt.clear()

    def count_by_state(self, state: TaskState) -> int:
        """[RFC-034] 统计特定状态的任务数量。"""
        row = self.fetch_one("SELECT COUNT(*) FROM task_records WHERE state = ?", (state.value,))
        return row[0] if row is not None else 0

    def cancel_task(self, task_id: str) -> bool:
        """[RFC-035] 物理撤销/杀死一个任务。"""
        try:
            self.transition(task_id, TaskState.cancelled)
            _log.info(f"🚫 [TaskStore] Task {task_id} manually CANCELLED via Command Center.")
            return True
        except (KeyError, ValueError):
            return False

    # ── Housekeeping ──────────────────────────────────────────────────────────

    def close(self) -> None:
        with self._lock:
            self._conn.close()
