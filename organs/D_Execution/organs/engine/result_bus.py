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

import json
import logging
import sqlite3
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, ClassVar

_log = logging.getLogger(__name__)
_RESULT_CALLBACK_RUNTIME_ERRORS = (OSError, RuntimeError, TimeoutError, ValueError)

# TYPE_CHECKING guard keeps TaskResult out of the runtime namespace
# (it is referenced only in docstrings via ~nucleus.Z_Spore.interfaces.swarm.TaskResult).
if TYPE_CHECKING:
    from nucleus.Z_Spore.interfaces.swarm import TaskResult  # noqa: F401

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane  # noqa: F401
from nucleus.Z_Spore.interfaces.paths import ProjectPaths


@dataclass(frozen=True, slots=True)
class _ResultBusSubscription:
    callback: Callable[[object], None]
    task_id: str | None = None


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

    def __init__(
        self,
        *,
        max_pending_per_worker: int = 1000,
        result_ttl_seconds: float = 3600.0,
    ) -> None:
        # worker_id → list[TaskResult]
        super().__init__()
        self._pending: dict[str, list] = {}
        # worker_id → list of post timestamps (float seconds since epoch)
        self._pending_timestamps: dict[str, list[float]] = {}
        # worker_id → list[_ResultBusSubscription]
        self._callbacks: dict[str, list[_ResultBusSubscription]] = {}
        self._rlock = threading.RLock()
        self._db_path = ProjectPaths.get_db_path("execution", "tasks.db")
        self._max_pending = max_pending_per_worker
        self._result_ttl = result_ttl_seconds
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
            result: A :class:`~nucleus.Z_Spore.interfaces.swarm.TaskResult` (or any
                    object with a ``worker_id`` attribute).
        """
        worker_id: str = getattr(result, "worker_id", "unknown")
        with self._rlock:
            if worker_id not in self._pending:
                self._pending[worker_id] = []
                self._pending_timestamps[worker_id] = []
            self._pending[worker_id].append(result)
            self._pending_timestamps[worker_id].append(time.time())
            # Enforce max_pending: evict oldest results if limit exceeded
            while len(self._pending[worker_id]) > self._max_pending:
                self._pending[worker_id].pop(0)
                self._pending_timestamps[worker_id].pop(0)
            # Copy callbacks before releasing the lock so we don't hold it
            # while executing potentially slow user callbacks.
            callbacks = [
                subscription.callback
                for subscription in self._callbacks.get(worker_id, [])
            ]

        _log.debug("[ResultBus] Posted result for worker='%s'.", worker_id)
        self._persist_result(self._serialize_result(result))

        for cb in callbacks:
            try:
                cb(result)
            except _RESULT_CALLBACK_RUNTIME_ERRORS as exc:
                _log.warning(
                    "[ResultBus] Subscriber callback error for worker '%s': %s",
                    worker_id,
                    exc,
                )

    def subscribe(
        self,
        worker_id: str,
        callback: Callable[[object], None],
        *,
        task_id: str | None = None,
    ) -> None:
        """Register a callback invoked whenever a result arrives for *worker_id*.

        Args:
            worker_id: ID of the worker to subscribe to.
            callback:  Callable accepting a single :class:`TaskResult` argument.
            task_id: Optional task-scoped metadata used only for deterministic
                lifecycle cleanup. Delivery remains worker-scoped.
        """
        normalized_task_id: str | None = None
        if task_id is not None:
            normalized_task_id = str(task_id).strip() or None
        with self._rlock:
            if worker_id not in self._callbacks:
                self._callbacks[worker_id] = []
            self._callbacks[worker_id].append(
                _ResultBusSubscription(callback=callback, task_id=normalized_task_id)
            )
        _log.debug("[ResultBus] Callback registered for worker='%s'.", worker_id)

    def unsubscribe(self, worker_id: str, callback: Callable[[object], None]) -> bool:
        """Remove a previously registered callback for ``worker_id``."""
        with self._rlock:
            callbacks = self._callbacks.get(worker_id)
            if not callbacks:
                return False
            index = next(
                (
                    idx
                    for idx, subscription in enumerate(callbacks)
                    if subscription.callback == callback
                ),
                None,
            )
            if index is None:
                return False
            callbacks.pop(index)
            if not callbacks:
                self._callbacks.pop(worker_id, None)
        _log.debug("[ResultBus] Callback removed for worker='%s'.", worker_id)
        return True

    def unsubscribe_task(self, worker_id: str, task_id: str) -> bool:
        """Remove all task-scoped subscriptions for ``task_id`` under ``worker_id``."""
        normalized_task_id = str(task_id).strip()
        if not normalized_task_id:
            return False

        with self._rlock:
            callbacks = self._callbacks.get(worker_id)
            if not callbacks:
                return False

            remaining = [
                subscription
                for subscription in callbacks
                if subscription.task_id != normalized_task_id
            ]
            if len(remaining) == len(callbacks):
                return False

            if remaining:
                self._callbacks[worker_id] = remaining
            else:
                self._callbacks.pop(worker_id, None)

        _log.debug(
            "[ResultBus] Task callback removed for worker='%s', task='%s'.",
            worker_id,
            normalized_task_id,
        )
        return True

    def subscription_count(self, worker_id: str | None = None) -> int:
        """Return the number of active callback subscriptions."""
        with self._rlock:
            if worker_id is None:
                return sum(len(callbacks) for callbacks in self._callbacks.values())
            return len(self._callbacks.get(worker_id, []))

    def _evict_expired(self, worker_id: str) -> None:
        """Remove TTL-exceeded results for *worker_id* (internal, caller holds _rlock)."""
        timestamps = self._pending_timestamps.get(worker_id)
        if not timestamps:
            return
        cutoff = time.time() - self._result_ttl
        expired = sum(1 for ts in timestamps if ts < cutoff)
        if expired:
            self._pending[worker_id] = self._pending[worker_id][expired:]
            self._pending_timestamps[worker_id] = timestamps[expired:]
            _log.debug(
                "[ResultBus] Evicted %d expired result(s) for worker='%s'.",
                expired,
                worker_id,
            )

    def drain_results(self, worker_id: str) -> list:
        """Pop and return all buffered results for *worker_id*.

        Returns an empty list if no results are pending.  After draining,
        no results remain buffered for the given worker (they are consumed).

        Stale entries (TTL-exceeded) are evicted before draining.

        Args:
            worker_id: Target worker identifier.

        Returns:
            List of :class:`~nucleus.Z_Spore.interfaces.swarm.TaskResult` objects
            (may be empty).
        """
        with self._rlock:
            self._evict_expired(worker_id)
            return self._pending.pop(worker_id, [])

    def drain_task_results(self, worker_id: str, task_id: str) -> list:
        """Pop and return only buffered results for ``task_id`` under ``worker_id``."""
        with self._rlock:
            self._evict_expired(worker_id)
            worker_results = self._pending.get(worker_id, [])
            if not worker_results:
                return []

            matched: list = []
            remaining: list = []
            for result in worker_results:
                if str(getattr(result, "task_id", "")) == task_id:
                    matched.append(result)
                else:
                    remaining.append(result)

            if remaining:
                self._pending[worker_id] = remaining
            else:
                self._pending.pop(worker_id, None)
            return matched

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
                result for worker_results in self._pending.values() for result in worker_results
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
            self._pending_timestamps.pop(worker_id, None)
            self._callbacks.pop(worker_id, None)
        _log.debug("[ResultBus] State cleared for worker='%s'.", worker_id)

    def apply_governance_action(
        self,
        *,
        task_id: str,
        worker_id: str | None,
        action: str,
        actor_id: str,
        reason: str,
    ) -> dict[str, object]:
        """Apply a governance action to persisted/in-memory result records."""
        from nucleus.Z_Spore.interfaces.lineage_compat import lineage_from_result_record
        from nucleus.Z_Spore.interfaces.lineage_governance import GovernanceAction

        with sqlite3.connect(self._db_path) as conn:
            conn.row_factory = sqlite3.Row
            if worker_id:
                rows = conn.execute(
                    """
                    SELECT id, task_id, worker_id, governance_status, governance_history,
                           orchestration_target, control_plane, controller_session_id,
                           controller_node_id
                    FROM task_results
                    WHERE task_id = ? AND worker_id = ?
                    ORDER BY created_at DESC, id DESC
                    """,
                    (task_id, worker_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT id, task_id, worker_id, governance_status, governance_history,
                           orchestration_target, control_plane, controller_session_id,
                           controller_node_id
                    FROM task_results
                    WHERE task_id = ?
                    ORDER BY created_at DESC, id DESC
                    """,
                    (task_id,),
                ).fetchall()

            if not rows:
                raise KeyError(f"No persisted results found for task_id={task_id!r}")

            affected_workers = sorted(
                {str(row["worker_id"]) for row in rows if str(row["worker_id"]).strip()}
            )
            target_scope = "worker" if worker_id else "task"

            projected = lineage_from_result_record(
                {
                    "worker_id": rows[0]["worker_id"],
                    "orchestration_target": rows[0]["orchestration_target"],
                    "control_plane": rows[0]["control_plane"],
                    "controller_session_id": rows[0]["controller_session_id"],
                    "controller_node_id": rows[0]["controller_node_id"],
                    "governance_status": rows[0]["governance_status"],
                    "governance_history": json.loads(rows[0]["governance_history"] or "[]"),
                }
            )
            normalized_action = GovernanceAction(str(action).upper())
            event = projected.record_action(
                normalized_action,
                actor_id=actor_id,
                reason=reason,
            )
            governance_status = projected.governance.status.value
            governance_history = json.dumps(
                [history_event.to_dict() for history_event in projected.governance.history],
                ensure_ascii=False,
            )

            row_ids = [row["id"] for row in rows]
            placeholders = ",".join("?" for _ in row_ids)
            conn.execute(
                f"""
                UPDATE task_results
                SET governance_status = ?, governance_history = ?
                WHERE id IN ({placeholders})
                """,
                (governance_status, governance_history, *row_ids),
            )

        with self._rlock:
            pending_targets = affected_workers if target_scope == "task" else affected_workers[:1]
            for pending_worker_id in pending_targets:
                for result in self._pending.get(str(pending_worker_id), []):
                    if getattr(result, "task_id", "") != task_id:
                        continue
                    result.governance_status = governance_status
                    result.governance_history = [
                        history_event.to_dict() for history_event in projected.governance.history
                    ]

        return {
            "task_id": task_id,
            "worker_id": worker_id or "",
            "target_scope": target_scope,
            "affected_count": len(affected_workers),
            "affected_workers": affected_workers,
            "governance_status": governance_status,
            "last_action": str(event.action),
            "last_reason": event.reason,
        }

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
            "orchestration_id": str(getattr(result, "orchestration_id", "")),
            "orchestration_target": str(getattr(result, "orchestration_target", "")),
            "orchestration_goal": str(getattr(result, "orchestration_goal", "")),
            "control_plane": str(getattr(result, "control_plane", "")),
            "controller_session_id": str(getattr(result, "controller_session_id", "")),
            "controller_node_id": str(getattr(result, "controller_node_id", "")),
            "governance_status": str(getattr(result, "governance_status", "")),
            "governance_history": list(getattr(result, "governance_history", [])),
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
                    orchestration_id TEXT NOT NULL DEFAULT '',
                    orchestration_target TEXT NOT NULL DEFAULT '',
                    orchestration_goal TEXT NOT NULL DEFAULT '',
                    control_plane TEXT NOT NULL DEFAULT '',
                    controller_session_id TEXT NOT NULL DEFAULT '',
                    controller_node_id TEXT NOT NULL DEFAULT '',
                    governance_status TEXT NOT NULL DEFAULT '',
                    governance_history TEXT NOT NULL DEFAULT '[]',
                    created_at REAL NOT NULL
                )
                """
            )
            columns = {row[1] for row in conn.execute("PRAGMA table_info(task_results)").fetchall()}
            for column_name, column_type in {
                "orchestration_id": "TEXT NOT NULL DEFAULT ''",
                "orchestration_target": "TEXT NOT NULL DEFAULT ''",
                "orchestration_goal": "TEXT NOT NULL DEFAULT ''",
                "control_plane": "TEXT NOT NULL DEFAULT ''",
                "controller_session_id": "TEXT NOT NULL DEFAULT ''",
                "controller_node_id": "TEXT NOT NULL DEFAULT ''",
                "governance_status": "TEXT NOT NULL DEFAULT ''",
                "governance_history": "TEXT NOT NULL DEFAULT '[]'",
            }.items():
                if column_name not in columns:
                    conn.execute(
                        f"ALTER TABLE task_results ADD COLUMN {column_name} {column_type}"
                    )

    def _persist_result(self, result: dict[str, object]) -> None:
        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                """
                INSERT INTO task_results (
                    task_id, worker_id, success, output, eu_consumed,
                    duration_s, quality_score, error, orchestration_id,
                    orchestration_target, orchestration_goal, control_plane,
                    controller_session_id, controller_node_id, governance_status,
                    governance_history, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                    result["orchestration_id"],
                    result["orchestration_target"],
                    result["orchestration_goal"],
                    result["control_plane"],
                    result["controller_session_id"],
                    result["controller_node_id"],
                    result["governance_status"],
                    json.dumps(result["governance_history"], ensure_ascii=False),
                    time.time(),
                ),
            )

            # [FIX] Bridge to task_records table (Cross-process state sync)
            state = "completed" if result["success"] else "failed"
            # Backward compatibility: some isolated test DBs only create task_results.
            # In that case, task_records sync should be skipped without breaking result posting.
            # NOTE: keep the insert into task_results authoritative.
            try:
                conn.execute(
                    "UPDATE task_records SET state = ?, result = ?, error = ?, updated_at = ? WHERE task_id = ?",
                    (
                        state,
                        str(result["output"]),
                        str(result["error"]),
                        time.time(),
                        str(result["task_id"]),
                    ),
                )
            except sqlite3.OperationalError:
                _log.debug(
                    "[ResultBus] task_records table unavailable; skipped cross-table state sync"
                )
            conn.commit()

    def _load_persisted_results(self) -> list[dict[str, object]]:
        with sqlite3.connect(self._db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT task_id, worker_id, success, output, eu_consumed,
                       duration_s, quality_score, error,
                       orchestration_id, orchestration_target, orchestration_goal,
                       control_plane, controller_session_id, controller_node_id,
                       governance_status, governance_history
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
                "orchestration_id": row["orchestration_id"],
                "orchestration_target": row["orchestration_target"],
                "orchestration_goal": row["orchestration_goal"],
                "control_plane": row["control_plane"],
                "controller_session_id": row["controller_session_id"],
                "controller_node_id": row["controller_node_id"],
                "governance_status": row["governance_status"],
                "governance_history": json.loads(row["governance_history"] or "[]"),
            }
            for row in rows
        ]
