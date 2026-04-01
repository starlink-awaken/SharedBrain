# ---
# domain: D-Memory
# layer: organ
# status: active
# ---
from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Summary: NKSTaskPlanner — parallel-probe task planning with ConsensusMonitor early-stopping.
Tags:
  - nks
  - parallel-probe
  - consensus
  - task-planning
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# NKSTaskPlanner ≡ Organ
# 内涵 ≝ {ParallelProbe, ConsensusMonitor, TaskPlanning}
# 外延 ≝ {e | e ∈ D-Memory ∧ plans(e, NKSTasks)}
# 功能 ⊢ {Plan, Execute, ConsensusCheck, Emit}
# =============================================================================

import importlib
import logging
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

_log = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

        def initialize(self) -> None:
            pass

        def shutdown(self) -> None:
            pass

        def _deduct_metabolic_tax(self, amount: float = 1.0) -> None:
            pass


def _emit_event(event_type: str, payload: dict) -> bool:
    """Emit an EventBus event — best-effort; never raises into caller.

    使用统一的 Z-Microkernel EventBus，解耦跨模块依赖。
    """
    try:
        from nucleus.Z_Microkernel.organs.event_bus import BosEvent, EventType, get_event_bus
    except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
        _log.debug("[NKSTaskPlanner] EventBus unavailable: %s", exc)
        return False

    try:
        # 将字符串事件类型映射到 EventType 枚举
        event_map = {
            "task.planned": EventType.TASK_SUBMITTED,
            "task.started": EventType.TASK_STARTED,
            "task.completed": EventType.TASK_COMPLETED,
            "task.failed": EventType.TASK_FAILED,
            "nks.task.started": EventType.TASK_STARTED,
            "nks.task.completed": EventType.TASK_COMPLETED,
            "nks.task.failed": EventType.TASK_FAILED,
            "nks.worker.completed": EventType.TASK_COMPLETED,
            "nks.worker.failed": EventType.TASK_FAILED,
            "consensus.achieved": EventType.TASK_COMPLETED,
        }
        evt_type = event_map.get(event_type, EventType.TASK_SUBMITTED)

        event = BosEvent(
            event_type=evt_type,
            source="nks_task_planner",
            target="execution",
            payload=payload,
        )
        get_event_bus().publish_sync(event)
    except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
        _log.debug("[NKSTaskPlanner] Failed to emit %s: %s", event_type, exc)
        return False
    return True


class NKSTaskPlanner(BaseMembrane):
    """Parallel-probe task planner for NKS operations.

    Dispatches independent NKS sub-tasks to a thread pool and uses
    :class:`ConsensusMonitor` for Parallel-Probe style early stopping:
    once a majority of workers agree on an outcome the remaining workers
    are skipped, saving compute.

    Usage::

        planner = NKSTaskPlanner(max_workers=5)
        results = planner.plan_and_execute(tasks)
    """

    def __init__(
        self,
        max_workers: int = 5,
        consensus_threshold: float = 0.5,
    ) -> None:
        super().__init__(metadata_path="organs/D-Memory/organs/nks_task_planner.py")
        self.max_workers = max_workers
        self.consensus_threshold = consensus_threshold
        self._deduct_metabolic_tax(amount=2.0)
        _log.debug(
            "[NKSTaskPlanner] Initialised (max_workers=%d, threshold=%.2f)",
            max_workers,
            consensus_threshold,
        )

    # ─── Public API ───────────────────────────────────────────────────────────

    def plan_and_execute(
        self,
        tasks: list[dict[str, Any]],
        worker_fn: Any = None,
    ) -> list[Any]:
        """Execute *tasks* in parallel with ConsensusMonitor early stopping.

        Parameters
        ----------
        tasks:
            List of task dicts.  Each dict should contain at minimum a
            ``"task_id"`` key; if absent one is generated.
        worker_fn:
            Callable ``(task: dict) -> Any`` to execute each task.
            Defaults to a passthrough that returns the task unchanged.

        Returns
        -------
        list[Any]
            Collected results (may be shorter than *tasks* when early
            stopping fires).
        """
        if not tasks:
            return []

        task_id = str(uuid.uuid4())
        _emit_event("nks.task.started", {"task_id": task_id, "task_count": len(tasks)})

        # Normalise tasks — ensure each has a worker_id
        normalised: list[dict[str, Any]] = []
        for i, t in enumerate(tasks):
            entry = dict(t)
            entry.setdefault("task_id", f"{task_id}-{i}")
            normalised.append(entry)

        worker_ids = [t["task_id"] for t in normalised]

        # Build ConsensusMonitor via importlib so D-Execution stays a soft dep
        monitor = self._build_consensus_monitor(worker_ids)
        _group_id = "nks-parallel"

        # Minimal TaskResult-like stub for on_result()
        class _Result:
            def __init__(self, worker_id: str, success: bool, output: Any = None) -> None:
                self.worker_id = worker_id
                self.success = success
                self.output = output

        if worker_fn is None:

            def worker_fn(t: dict) -> dict:  # type: ignore[misc]
                return t

        results: list[Any] = []
        early_stopped = False

        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            future_to_task = {pool.submit(worker_fn, t): t for t in normalised}

            for future in as_completed(future_to_task):
                task_entry = future_to_task[future]
                w_id = task_entry["task_id"]

                try:
                    result = future.result()
                    results.append(result)
                    success = not (isinstance(result, dict) and result.get("error"))
                    if monitor is not None:
                        monitor.on_result(_Result(w_id, success, result))
                    _emit_event(
                        "nks.worker.completed",
                        {"task_id": task_id, "worker_id": w_id, "success": success},
                    )
                except Exception as exc:  # noqa: BLE001
                    _log.warning("[NKSTaskPlanner] worker %s failed: %s", w_id, exc)
                    if monitor is not None:
                        monitor.on_result(_Result(w_id, False, {"error": str(exc)}))
                    _emit_event(
                        "nks.worker.failed",
                        {"task_id": task_id, "worker_id": w_id, "error": str(exc)},
                    )

                # Early-stop when consensus reached
                if monitor is not None:
                    status = monitor.get_group_status(_group_id)
                    if status.get("consensus_reached", False):
                        _log.info(
                            "[NKSTaskPlanner] Consensus reached after %d/%d workers — stopping early.",
                            len(results),
                            len(normalised),
                        )
                        early_stopped = True
                        # Cancel pending futures
                        for pending in future_to_task:
                            if not pending.done():
                                pending.cancel()
                        break

        _emit_event(
            "nks.task.completed",
            {
                "task_id": task_id,
                "result_count": len(results),
                "early_stopped": early_stopped,
            },
        )

        _log.info(
            "[NKSTaskPlanner] plan_and_execute done — %d/%d results, early_stopped=%s",
            len(results),
            len(tasks),
            early_stopped,
        )
        return results

    # ─── Internal helpers ─────────────────────────────────────────────────────

    def _build_consensus_monitor(self, worker_ids: list[str]) -> Any | None:
        """Instantiate a ConsensusMonitor via importlib (soft dependency).

        Returns ``None`` if the module is unavailable so callers can skip
        consensus checks gracefully.
        """
        try:
            _cm_mod = importlib.import_module("organs.D_Execution.organs.engine.consensus_monitor")
            monitor_cls = _cm_mod.ConsensusMonitor
        except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
            _log.debug("[NKSTaskPlanner] ConsensusMonitor unavailable: %s", exc)
            return None

        try:
            monitor = monitor_cls(threshold=self.consensus_threshold)
            monitor.create_group("nks-parallel", worker_ids, threshold=self.consensus_threshold)
            _log.debug(
                "[NKSTaskPlanner] ConsensusMonitor created for group 'nks-parallel' "
                "with %d workers.",
                len(worker_ids),
            )
            return monitor
        except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
            _log.debug("[NKSTaskPlanner] ConsensusMonitor unavailable: %s", exc)
            return None
