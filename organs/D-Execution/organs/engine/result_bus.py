from __future__ import annotations

"""
---
Type: Engine Component
Status: Active
Layer: L3
Summary: In-process result routing bus — SwarmResultCollector → possessing agent context
Owner: bos-core
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# ResultBus ≡ Module
# 内涵 ≝ {Result, Bus, Routing}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, ResultBus)}
# 功能 ⊢ {Post_Result, Subscribe, Drain_Results, Clear}
# =============================================================================

import logging
import sqlite3
import threading
import time
from collections.abc import Callable
from typing import ClassVar

_log = logging.getLogger(__name__)

# Lazy import — avoid circular dependency at module load time
try:
    from nucleus.interfaces.swarm import TaskResult  # noqa: F401
except ImportError:
    TaskResult = None  # type: ignore[assignment,misc]

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

from nucleus.Z_Microkernel.organs.paths import ProjectPaths


class ResultBus(BaseMembrane):
    """In-process result routing: SwarmResultCollector → possessing session.

    Thread-safe singleton for the process lifetime. Workers post
    :class:`TaskResult` objects here; possessing agents drain or subscribe
    to receive them without touching the message bus.

    Usage::

        # Producer (SwarmResultCollector)
        ResultBus.get_instance().post_result(task_result)

        # Consumer (AgentOrchestrator / possessing agent)
        results = ResultBus.get_instance().drain_results(worker_id)
    """

    _instance: ClassVar[ResultBus | None] = None
    _lock: ClassVar[threading.Lock] = threading.Lock()

    def __init__(self) -> None:
        # worker_id → list[TaskResult]
        super().__init__()
        self._pending: dict[str, list] = {}
        # worker_id → list[Callable[[TaskResult], None]]
        self._callbacks: dict[str, list[Callable]] = {}
        self._rlock = threading.RLock()
        self._db_path = ProjectPaths.get_db_path("execution", "tasks.db")
        self._ensure_schema()

    # ─── Singleton factory ────────────────────────────────────────────────────

    @classmethod
    def get_instance(cls) -> ResultBus:
        """Return (or create) the process-wide singleton instance."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Destroy the singleton and release all state.

        .. warning::
            FOR TESTING ONLY.  Do not call in production code.
        """
        with cls._lock:
            cls._instance = None

    # ─── Public API ───────────────────────────────────────────────────────────

    def post_result(self, result: object) -> None:
        """Called by SwarmResultCollector when a TaskResult arrives.

        Buffers the result for :meth:`drain_results` and fires any
        :meth:`subscribe` callbacks registered for the worker.

        Args:
            result: A :class:`~nucleus.interfaces.swarm.TaskResult` (or any
                    object with a ``worker_id`` attribute).
        """
        worker_id: str = getattr(result, "worker_id", "unknown")
        with self._rlock:
            if worker_id not in self._pending:
                self._pending[worker_id] = []
            self._pending[worker_id].append(result)
            # Copy callbacks before releasing the lock so we don't hold it
            # while executing potentially slow user callbacks.
            callbacks = list(self._callbacks.get(worker_id, []))

        _log.debug("[ResultBus] Posted result for worker='%s'.", worker_id)
        self._persist_result(self._serialize_result(result))

        for cb in callbacks:
            try:
                cb(result)
            except Exception as exc:  # noqa: BLE001
                _log.warning(
                    "[ResultBus] Subscriber callback error for worker '%s': %s",
                    worker_id,
                    exc,
                )

    def subscribe(self, worker_id: str, callback: Callable) -> None:
        """Register a callback invoked whenever a result arrives for *worker_id*.

        Args:
            worker_id: ID of the worker to subscribe to.
            callback:  Callable accepting a single :class:`TaskResult` argument.
        """
        with self._rlock:
            if worker_id not in self._callbacks:
                self._callbacks[worker_id] = []
            self._callbacks[worker_id].append(callback)
        _log.debug("[ResultBus] Callback registered for worker='%s'.", worker_id)

    def drain_results(self, worker_id: str) -> list:
        """Pop and return all buffered results for *worker_id*.

        Returns an empty list if no results are pending.  After draining,
        no results remain buffered for the given worker (they are consumed).

        Args:
            worker_id: Target worker identifier.

        Returns:
            List of :class:`~nucleus.interfaces.swarm.TaskResult` objects
            (may be empty).
        """
        with self._rlock:
            return self._pending.pop(worker_id, [])

    def list_results(self) -> list[dict[str, object]]:
        """Return a non-destructive snapshot of all buffered results.

        This provides the minimal read model needed by CLI/daemon compatibility
        layers that want to expose already-posted worker results without
        consuming them from the in-process bus.
        """
        persisted = self._load_persisted_results()
        if persisted:
            return persisted

        with self._rlock:
            snapshot = [
                result
                for worker_results in self._pending.values()
                for result in worker_results
            ]
        return [self._serialize_result(result) for result in snapshot]

    def clear(self, worker_id: str) -> None:
        """Remove all buffered results *and* callbacks for a completed worker.

        Call this after a worker is fully reaped to prevent memory leaks.

        Args:
            worker_id: ID of the worker whose state should be purged.
        """
        with self._rlock:
            self._pending.pop(worker_id, None)
            self._callbacks.pop(worker_id, None)
        _log.debug("[ResultBus] State cleared for worker='%s'.", worker_id)

    @staticmethod
    def _serialize_result(result: object) -> dict[str, object]:
        return {
            "task_id": str(getattr(result, "task_id", "")),
            "worker_id": str(getattr(result, "worker_id", "")),
            "success": bool(getattr(result, "success", False)),
            "output": str(getattr(result, "output", "")),
            "eu_consumed": float(getattr(result, "eu_consumed", 0.0)),
            "duration_s": float(getattr(result, "duration_s", 0.0)),
            "quality_score": float(getattr(result, "quality_score", 0.0)),
            "error": str(getattr(result, "error", "")),
        }

    def _ensure_schema(self) -> None:
        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS task_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL,
                    worker_id TEXT NOT NULL,
                    success INTEGER NOT NULL,
                    output TEXT NOT NULL,
                    eu_consumed REAL NOT NULL,
                    duration_s REAL NOT NULL,
                    quality_score REAL NOT NULL,
                    error TEXT NOT NULL,
                    created_at REAL NOT NULL
                )
                """
            )

    def _persist_result(self, result: dict[str, object]) -> None:
        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                """
                INSERT INTO task_results (
                    task_id, worker_id, success, output, eu_consumed,
                    duration_s, quality_score, error, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    result["task_id"],
                    result["worker_id"],
                    int(bool(result["success"])),
                    result["output"],
                    result["eu_consumed"],
                    result["duration_s"],
                    result["quality_score"],
                    result["error"],
                    time.time(),
                ),
            )

    def _load_persisted_results(self) -> list[dict[str, object]]:
        with sqlite3.connect(self._db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT task_id, worker_id, success, output, eu_consumed,
                       duration_s, quality_score, error
                FROM task_results
                ORDER BY created_at DESC, id DESC
                """
            ).fetchall()
        return [
            {
                "task_id": row["task_id"],
                "worker_id": row["worker_id"],
                "success": bool(row["success"]),
                "output": row["output"],
                "eu_consumed": float(row["eu_consumed"]),
                "duration_s": float(row["duration_s"]),
                "quality_score": float(row["quality_score"]),
                "error": row["error"],
            }
            for row in rows
        ]
