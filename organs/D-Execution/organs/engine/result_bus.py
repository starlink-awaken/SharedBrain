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
import threading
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
