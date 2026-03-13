from __future__ import annotations

"""
---
Type: Engine Component
Status: Active
Layer: L3
Summary: ConsensusMonitor — Parallel-Probe inspired early-stopping for parallel agent groups.
  Cancels lagging workers once a majority threshold agrees on success/failure outcome.
Owner: bos-core
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# ConsensusMonitor ≡ Module
# 内涵 ≝ {Consensus, EarlyStopping, ParallelProbe}
# 外延 ≝ {e | e ∈ D-Execution ∧ monitors(e, ParallelGroup)}
# 功能 ⊢ {Create_Group, On_Result, Check_Consensus, Cancel_Lagging}
# =============================================================================

import logging
import threading
import time
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Best-effort telemetry helper — never raises into caller
# ---------------------------------------------------------------------------


def _emit(event_type: str, payload: dict) -> None:
    """Emit an event on the EventBus for observability.

    Failures are intentionally swallowed so telemetry never disrupts
    the core consensus logic.
    """
    try:
        from organs.D_Execution.organs.engine.event_bus import (  # noqa: PLC0415
            EventBus,
            make_event,
        )

        bus = EventBus.get_instance()
        bus.publish(make_event(event_type, "consensus_monitor", payload))
    except Exception:  # noqa: BLE001 — telemetry is best-effort; never disrupts core logic
        pass


# Lazy imports — avoid circular dependency at module load time
try:
    from nucleus.interfaces.swarm import TaskResult  # noqa: F401
except ImportError:
    TaskResult = None  # type: ignore[assignment,misc]

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    # Fallback for test environments where stubs are injected via conftest
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

# Module-level ResultBus reference — patchable in tests.
# We try several import paths so the module works whether loaded via the
# full package path or the sys.path-injected "bare" path used by tests.
try:
    from organs.D_Execution.organs.engine.result_bus import ResultBus
except ImportError:
    try:
        from result_bus import ResultBus  # type: ignore[no-redef]
    except ImportError:
        ResultBus = None  # type: ignore[assignment]


# ─── Data Transfer Objects ────────────────────────────────────────────────────


@dataclass
class ConsensusGroup:
    """Tracks the state of a parallel worker group for consensus-based early stopping."""

    group_id: str
    """Logical group identifier — e.g. a vision_id or batch_id."""

    worker_ids: list[str]
    """All worker IDs registered in this parallel group."""

    threshold: float = 0.5
    """Fraction of *total* workers (not just received) required for consensus.

    Default 0.5 means >50% of the full group must agree before cancellation.
    """

    results: dict[str, Any] = field(default_factory=dict)
    """Mapping of worker_id → TaskResult for results received so far."""

    cancelled_workers: set[str] = field(default_factory=set)
    """Set of worker IDs that have been cancelled by this monitor."""

    consensus_reached: bool = False
    """True once the threshold has been crossed and lagging workers cancelled."""

    consensus_result: Any | None = None
    """The first TaskResult that pushed the group over the consensus threshold."""

    created_at: float = field(default_factory=time.time)
    """Wall-clock creation time (seconds since epoch)."""


# ─── ConsensusMonitor ─────────────────────────────────────────────────────────


class ConsensusMonitor(BaseMembrane):
    """Implements Parallel-Probe consensus-based early stopping.

    When a majority of parallel workers in a :class:`ConsensusGroup` agree on
    the same outcome (success / failure), the monitor cancels all remaining
    workers via :meth:`Hatcher.terminate` to save compute.

    Based on: Parallel-Probe paper (arXiv:2602.03845) — consensus stabilises
    at an average of 0.31 of total compute time, meaning ≈69% can be saved.

    Thread-safety: all public methods are protected by a single ``RLock``.

    Usage::

        monitor = ConsensusMonitor(hatcher=my_hatcher)
        monitor.create_group("batch-42", ["w1", "w2", "w3", "w4", "w5"])
        # ResultBus callbacks are wired automatically — nothing else needed.
    """

    def __init__(
        self,
        threshold: float = 0.5,
        max_agents: int = 10,
        hatcher: Any = None,
    ) -> None:
        super().__init__(metadata_path="D-Execution/organs/engine/consensus_monitor.py")

        # Instance-level defaults — used as fallback in create_group().
        self.threshold: float = threshold
        self.max_agents: int = max_agents

        # Optional Hatcher instance for terminate() calls.
        # If None, a lazy import/get is attempted on first use.
        self._hatcher: Any = hatcher

        # group_id → ConsensusGroup
        self._groups: dict[str, ConsensusGroup] = {}

        # worker_id → group_id (reverse index for O(1) lookup in on_result)
        self._worker_to_group: dict[str, str] = {}

        self._lock = threading.RLock()

        _log.debug(
            "[ConsensusMonitor] Initialised (threshold=%.2f, max_agents=%d, hatcher=%s).",
            threshold,
            max_agents,
            type(hatcher).__name__,
        )

    # ─── Public API ───────────────────────────────────────────────────────────

    def create_group(
        self,
        group_id: str,
        worker_ids: list[str],
        threshold: float | None = None,
    ) -> ConsensusGroup:
        """Register a parallel worker group for consensus monitoring.

        Automatically subscribes to :class:`ResultBus` for every worker_id so
        that :meth:`on_result` is called whenever a result arrives.

        Args:
            group_id:   Logical identifier for this parallel batch.
            worker_ids: List of all worker IDs participating in the group.
            threshold:  Fraction of the *total* group size required for
                        consensus.  Defaults to ``self.threshold`` (set at
                        construction time; falls back to 0.5).

        Returns:
            The newly created :class:`ConsensusGroup`.
        """
        effective_threshold: float = threshold if threshold is not None else self.threshold

        if len(worker_ids) > self.max_agents:
            raise ValueError(
                f"[ConsensusMonitor] Group '{group_id}' has {len(worker_ids)} workers "
                f"but max_agents={self.max_agents}. Reduce the batch size or raise max_agents."
            )

        group = ConsensusGroup(
            group_id=group_id,
            worker_ids=list(worker_ids),
            threshold=effective_threshold,
        )

        with self._lock:
            self._groups[group_id] = group
            for wid in worker_ids:
                self._worker_to_group[wid] = group_id

        # Subscribe to ResultBus for each worker — outside the lock to avoid
        # holding it while calling into external code.
        # Use the module-level ResultBus reference (patchable in tests).
        if ResultBus is not None:
            bus = ResultBus.get_instance()
            for wid in worker_ids:
                try:
                    bus.subscribe(wid, self.on_result)
                except (OSError, ValueError, RuntimeError) as exc:
                    _log.warning(
                        "[ConsensusMonitor] Could not subscribe worker '%s': %s", wid, exc
                    )

        _log.info(
            "[ConsensusMonitor] Group '%s' created with %d workers (threshold=%.2f).",
            group_id,
            len(worker_ids),
            effective_threshold,
        )
        return group

    def on_result(self, result: Any) -> bool:
        """Called by ResultBus when any subscribed worker posts a result.

        Steps:
        1. Identify which group this worker belongs to.
        2. Record the result.
        3. Check whether the consensus threshold has been met.
        4. If yes: cancel remaining workers and mark ``consensus_reached``.

        Args:
            result: A :class:`~nucleus.interfaces.swarm.TaskResult`-like object
                    with ``worker_id`` and ``success`` attributes.

        Returns:
            ``True`` if consensus was *just* reached by this result,
            ``False`` otherwise (including if consensus was already reached
            before this call).
        """
        worker_id: str = getattr(result, "worker_id", "")

        with self._lock:
            group_id = self._worker_to_group.get(worker_id)
            if group_id is None:
                _log.debug(
                    "[ConsensusMonitor] Ignoring result for unknown worker '%s'.", worker_id
                )
                return False

            group = self._groups.get(group_id)
            if group is None:
                return False

            # Idempotent: don't double-count results from the same worker
            if worker_id in group.results:
                return False

            group.results[worker_id] = result
            _log.debug(
                "[ConsensusMonitor] Group '%s': received result from '%s' "
                "(success=%s, %d/%d received).",
                group_id,
                worker_id,
                getattr(result, "success", None),
                len(group.results),
                len(group.worker_ids),
            )

            # Telemetry: worker completed or failed
            _success = getattr(result, "success", None)
            if _success:
                _emit(
                    "consensus.worker_complete",
                    {
                        "group_id": group_id,
                        "worker_id": worker_id,
                        "result_summary": str(getattr(result, "output", ""))[:256],
                    },
                )
            else:
                _emit(
                    "consensus.worker_failed",
                    {
                        "group_id": group_id,
                        "worker_id": worker_id,
                        "error": str(
                            getattr(result, "error", getattr(result, "output", ""))
                        )[:256],
                    },
                )

            # Telemetry: all workers have reported
            if len(group.results) == len(group.worker_ids):
                _success_total = sum(
                    1 for r in group.results.values() if getattr(r, "success", False) is True
                )
                _emit(
                    "consensus.group_complete",
                    {
                        "group_id": group_id,
                        "total_workers": len(group.worker_ids),
                        "success_count": _success_total,
                        "failure_count": len(group.results) - _success_total,
                        "consensus_reached": group.consensus_reached,
                        "threshold": group.threshold,
                    },
                )

            if group.consensus_reached:
                # Consensus already acted on — nothing more to do
                return False

            if not self._check_consensus(group):
                return False

            # ── Consensus just reached ─────────────────────────────────────
            group.consensus_reached = True
            group.consensus_result = result
            cancelled = self._cancel_lagging_workers(group)

        _log.info(
            "[ConsensusMonitor] Consensus reached for group '%s'. "
            "Cancelled %d lagging workers.",
            group_id,
            cancelled,
        )

        # Telemetry: early-stopping fired
        with self._lock:
            _es_success = sum(
                1
                for r in self._groups.get(group_id, ConsensusGroup(group_id, [])).results.values()
                if getattr(r, "success", False) is True
            )
        _emit(
            "consensus.reached",
            {
                "group_id": group_id,
                "threshold": group.threshold,
                "success_count": _es_success,
                "cancelled_workers": cancelled,
            },
        )
        _emit(
            "consensus.early_stop",
            {
                "group_id": group_id,
                "threshold": group.threshold,
                "winner_count": _es_success,
                "cancelled_workers": cancelled,
            },
        )

        return True

    def get_group_status(self, group_id: str) -> dict:
        """Return a snapshot status dict for *group_id*.

        Keys: ``group_id``, ``total_workers``, ``results_received``,
        ``cancelled_workers``, ``consensus_reached``, ``threshold``,
        ``created_at``.

        Returns an empty dict if the group does not exist.
        """
        with self._lock:
            group = self._groups.get(group_id)
            if group is None:
                return {}
            return {
                "group_id": group.group_id,
                "total_workers": len(group.worker_ids),
                "results_received": len(group.results),
                "cancelled_workers": len(group.cancelled_workers),
                "consensus_reached": group.consensus_reached,
                "consensus_result": group.consensus_result,
                "threshold": group.threshold,
                "created_at": group.created_at,
            }

    def remove_group(self, group_id: str) -> None:
        """Clean up a finished group and release its reverse-index entries.

        Safe to call even if the group does not exist (no-op in that case).
        """
        with self._lock:
            group = self._groups.pop(group_id, None)
            if group is None:
                return
            for wid in group.worker_ids:
                self._worker_to_group.pop(wid, None)

        _log.debug("[ConsensusMonitor] Group '%s' removed.", group_id)

    # ─── Private helpers ──────────────────────────────────────────────────────

    def _check_consensus(self, group: ConsensusGroup) -> bool:
        """Return ``True`` if ≥ threshold fraction of *total* workers agree.

        Agreement is measured on the ``success`` boolean:

        * If ``success_count > len(group.worker_ids) * threshold`` → consensus
          (outcome = success).
        * If ``failure_count > len(group.worker_ids) * threshold`` → consensus
          (outcome = failure).
        * Tie or neither side has crossed the threshold → no consensus yet.

        .. note::
            The denominator is the *total* group size, not just results
            received so far.  This means workers that never respond do not
            count toward the majority.
        """
        total = len(group.worker_ids)
        if total == 0:
            return False

        required = total * group.threshold

        success_count = sum(
            1 for r in group.results.values() if getattr(r, "success", False) is True
        )
        failure_count = len(group.results) - success_count

        if success_count > required:
            return True
        if failure_count > required:
            return True

        return False

    def _cancel_lagging_workers(self, group: ConsensusGroup) -> int:
        """Cancel workers that have not yet posted a result.

        Calls ``self._hatcher.terminate(worker_id, "consensus_reached")`` for
        each uncompleted worker.  Exceptions are swallowed so that a single
        bad terminate does not abort the whole cancellation sweep.

        Returns:
            The number of workers successfully requested for cancellation.
        """
        hatcher = self._get_hatcher()
        cancelled = 0

        completed = set(group.results.keys())
        for wid in group.worker_ids:
            if wid in completed or wid in group.cancelled_workers:
                continue
            group.cancelled_workers.add(wid)
            if hatcher is not None:
                try:
                    hatcher.terminate(wid, "consensus_reached")
                    cancelled += 1
                    _log.debug(
                        "[ConsensusMonitor] Terminated lagging worker '%s'.", wid
                    )
                except KeyError:
                    # Worker already reaped / unknown — not an error
                    cancelled += 1
                    _log.debug(
                        "[ConsensusMonitor] Worker '%s' already gone (KeyError).", wid
                    )
                except (RuntimeError, OSError) as exc:
                    _log.warning(
                        "[ConsensusMonitor] Could not terminate worker '%s': %s", wid, exc
                    )

        return cancelled

    def _get_hatcher(self) -> Any:
        """Return the Hatcher instance, lazily importing if needed."""
        if self._hatcher is not None:
            return self._hatcher

        # Lazy import fallback
        try:
            from organs.D_Execution.organs.engine.hatcher import Hatcher  # noqa: PLC0415
            self._hatcher = Hatcher()
        except ImportError:
            try:
                from hatcher import Hatcher  # type: ignore[no-redef]  # noqa: PLC0415
                self._hatcher = Hatcher()
            except ImportError:
                _log.warning(
                    "[ConsensusMonitor] Hatcher not available — lagging workers "
                    "will not be cancelled."
                )
        return self._hatcher
