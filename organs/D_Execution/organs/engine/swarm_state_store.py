from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Swarm State Store ≡ Module
# 内涵 ≝ {Swarm, State, Store}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SwarmStateStore)}
# 功能 ⊢ {Swarm_State, State_Store, Store_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
"""SQLite WAL-based persistence for swarm worker state."""


import json
import logging
import sqlite3
import time
from pathlib import Path
from threading import Lock

_log = logging.getLogger(__name__)

_CREATE_WORKERS_SQL = """\
CREATE TABLE IF NOT EXISTS workers (
    worker_id      TEXT PRIMARY KEY,
    spore_id       TEXT NOT NULL,
    pid            INTEGER,
    state          TEXT NOT NULL,
    eu_budget      REAL NOT NULL,
    eu_consumed    REAL DEFAULT 0.0,
    started_at     REAL,
    last_heartbeat REAL,
    capabilities   TEXT,
    context_file   TEXT,
    updated_at     REAL
)
"""

_CREATE_TASK_RESULTS_SQL = """\
CREATE TABLE IF NOT EXISTS task_results (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    worker_id   TEXT NOT NULL,
    task_id     TEXT,
    success     INTEGER,
    output      TEXT,
    eu_consumed REAL,
    duration_s  REAL,
    quality_score REAL,
    error       TEXT,
    created_at  REAL
)
"""

_CREATE_TRANSITIONS_SQL = """\
CREATE TABLE IF NOT EXISTS state_transitions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    worker_id   TEXT NOT NULL,
    from_state  TEXT,
    to_state    TEXT NOT NULL,
    reason      TEXT,
    timestamp   REAL NOT NULL
)
"""


class SwarmStateStore:
    """SQLite WAL-based persistence for swarm worker state."""

    def __init__(self, db_path: str | Path) -> None:
        self._db_path = str(db_path)
        self._lock = Lock()
        self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute(_CREATE_WORKERS_SQL)
        self._conn.execute(_CREATE_TASK_RESULTS_SQL)
        self._conn.execute(_CREATE_TRANSITIONS_SQL)
        self._conn.commit()
        _log.debug("[SwarmStateStore] Initialised (db=%s)", self._db_path)

    # ── Workers ──────────────────────────────────────────────────────────────

    def save_worker(self, handle: object) -> None:
        """Upsert worker state to DB.

        Accepts a WorkerHandle (or any object with the expected attributes).
        """
        caps = json.dumps(getattr(handle, "capabilities", []))
        state_val = handle.state  # type: ignore[union-attr]
        if hasattr(state_val, "value"):
            state_val = state_val.value
        with self._lock:
            self._conn.execute(
                """\
                INSERT INTO workers
                    (worker_id, spore_id, pid, state, eu_budget, eu_consumed,
                     started_at, last_heartbeat, capabilities, context_file, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(worker_id) DO UPDATE SET
                    spore_id=excluded.spore_id, pid=excluded.pid, state=excluded.state,
                    eu_budget=excluded.eu_budget, eu_consumed=excluded.eu_consumed,
                    started_at=excluded.started_at, last_heartbeat=excluded.last_heartbeat,
                    capabilities=excluded.capabilities, context_file=excluded.context_file,
                    updated_at=excluded.updated_at
                """,
                (
                    handle.worker_id,  # type: ignore[union-attr]
                    handle.spore_id,  # type: ignore[union-attr]
                    handle.pid,  # type: ignore[union-attr]
                    state_val,
                    handle.eu_budget,  # type: ignore[union-attr]
                    handle.eu_consumed,  # type: ignore[union-attr]
                    handle.started_at,  # type: ignore[union-attr]
                    handle.last_heartbeat,  # type: ignore[union-attr]
                    caps,
                    getattr(handle, "context_file", ""),
                    time.time(),
                ),
            )
            self._conn.commit()

    def load_workers(self) -> list[dict]:
        """Load all non-REAPED workers."""
        with self._lock:
            cur = self._conn.execute("SELECT * FROM workers WHERE state != 'REAPED'")
            rows = cur.fetchall()
        result = []
        for row in rows:
            d = dict(row)
            d["capabilities"] = json.loads(d.get("capabilities") or "[]")
            result.append(d)
        return result

    # ── Task results ─────────────────────────────────────────────────────────

    def save_task_result(self, worker_id: str, result: dict) -> None:
        """Persist a task result dict."""
        with self._lock:
            self._conn.execute(
                """\
                INSERT INTO task_results
                    (worker_id, task_id, success, output, eu_consumed,
                     duration_s, quality_score, error, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    worker_id,
                    result.get("task_id", ""),
                    int(result.get("success", False)),
                    result.get("output", ""),
                    result.get("eu_consumed", 0.0),
                    result.get("duration_s", 0.0),
                    result.get("quality_score", 0.0),
                    result.get("error", ""),
                    time.time(),
                ),
            )
            self._conn.commit()

    # ── Transitions ──────────────────────────────────────────────────────────

    def record_transition(
        self, worker_id: str, from_state: str, to_state: str, reason: str = ""
    ) -> None:
        """Audit trail of state changes."""
        with self._lock:
            self._conn.execute(
                """\
                INSERT INTO state_transitions
                    (worker_id, from_state, to_state, reason, timestamp)
                VALUES (?, ?, ?, ?, ?)
                """,
                (worker_id, from_state, to_state, reason, time.time()),
            )
            self._conn.commit()

    # ── Reap / Recovery ──────────────────────────────────────────────────────

    def mark_reaped(self, worker_id: str) -> None:
        """Mark worker as REAPED."""
        with self._lock:
            self._conn.execute(
                "UPDATE workers SET state = 'REAPED', updated_at = ? WHERE worker_id = ?",
                (time.time(), worker_id),
            )
            self._conn.commit()

    def get_recovery_candidates(self) -> list[dict]:
        """Workers that were ACTIVE or HATCHING when the system crashed."""
        with self._lock:
            cur = self._conn.execute("SELECT * FROM workers WHERE state IN ('ACTIVE', 'HATCHING')")
            rows = cur.fetchall()
        result = []
        for row in rows:
            d = dict(row)
            d["capabilities"] = json.loads(d.get("capabilities") or "[]")
            result.append(d)
        return result

    # ── Lifecycle ────────────────────────────────────────────────────────────

    def close(self) -> None:
        """Close DB connection."""
        try:
            self._conn.close()
        except (OSError, sqlite3.Error):  # noqa: BLE001
            pass
