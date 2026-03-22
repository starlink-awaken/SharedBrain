# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

import asyncio
import logging
import sqlite3
import threading
import time

from nucleus.Z_Microkernel.mesh.protocols import bos_agent_router_bridge

_log = logging.getLogger(__name__)
logger = logging.getLogger("bos.arterial_orchestrator")

try:
    from nucleus.interfaces.structured_error import ErrorCatalog as _ErrorCatalog

    _STRUCTURED_ERRORS_AVAILABLE = True
except ImportError:  # pragma: no cover
    _STRUCTURED_ERRORS_AVAILABLE = False


class WorkerDispatcher:
    """Worker dispatch, swarm lifecycle, and result aggregation."""

    def __init__(self, store, registry, semantic_orchestrator=None) -> None:
        self._store = store
        self._registry = registry
        self._semantic_orchestrator = semantic_orchestrator
        self._swarm_manager = None
        self._swarm_lock = threading.Lock()

    def recruit_symphony_master(self, vision_id: str) -> str | None:
        if self._semantic_orchestrator and hasattr(self._semantic_orchestrator, "_matcher"):
            try:
                master = self._semantic_orchestrator._matcher.match_from_registry(
                    "symphony_master,coordination"
                )
                if master:
                    logger.info(
                        f"🎭 [Orchestrator] Recruited Symphony Master: {master.worker_id} for {vision_id}"
                    )
                    return master.worker_id
            except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
                logger.error(f"⚠️ [Orchestrator] Failed to recruit Master: {e}")
        logger.warning("⚠️ [Orchestrator] No virtual Master found, using System Proxy.")
        return "W-SYSTEM-PROXY"

    def resolve_target(self, task_id: str, capability: str) -> str | None:
        from organs.D_Execution.organs.engine.capability_registry import TaskRequest

        if self._registry is not None:
            try:
                req = TaskRequest(task_id=task_id, required_capabilities=[capability], priority=5)
                target = self._registry.find_best_agent(req)
                if target:
                    return target
            except sqlite3.Error as exc:
                _log.debug("CapabilityRegistry lookup failed: %s", exc)
        try:
            from nucleus.Z_Microkernel.mesh.synapse.registry import get_synapse_registry

            worker = get_synapse_registry().select_for_task(
                task_type=capability, eu_budget=50.0, required_capabilities=[capability]
            )
            if worker:
                return worker.synapse_id
        except ImportError:
            _log.debug("SynapseRegistry not available for dispatch fallback")
        except (RuntimeError, OSError, ValueError) as exc:
            _log.warning("SynapseRegistry query failed: %s", exc)
        return None

    async def send_single_task(self, tid: str, summary: str, cap: str) -> bool:
        from organs.D_Execution.organs.engine.task_store import TaskState

        target = self.resolve_target(tid, cap)
        if target:
            _log.info("📡 [Orchestrator] 发射物理任务: %s → %s", summary, target)
            from nucleus.interfaces.synapse import MessageEnvelope

            envelope = MessageEnvelope(
                source="Orchestrator",
                target=target,
                type="COMMAND",
                payload={"task_id": tid, "summary": summary, "action": "execute"},
                eu_budget=50.0,
            )
            msg_id = await asyncio.get_running_loop().run_in_executor(
                None, bos_agent_router_bridge.agent_send_envelope, envelope
            )
            if msg_id:
                self._store.transition(tid, TaskState.running, worker_id=target)
                return True
        return False

    async def dispatch_tasks(self, vision_id: str) -> None:
        try:
            cur = self._store._conn.execute(
                "SELECT task_id, intent, role_id FROM task_records "
                "WHERE parent_id=? OR parent_id IN "
                "(SELECT task_id FROM task_records WHERE parent_id=?)",
                (vision_id, vision_id),
            )
            tasks = cur.fetchall()
        except sqlite3.Error:
            tasks = []
        coros = [self.send_single_task(t["task_id"], t["intent"], t["role_id"]) for t in tasks]
        if coros:
            results = await asyncio.gather(*coros)
            _log.info(
                "✅ [Orchestrator] Successfully dispatched %d/%d tasks.",
                sum(1 for r in results if r),
                len(tasks),
            )

    def get_swarm_manager(self):
        from organs.D_Execution.organs.agent_orchestrator import SwarmDispatchError

        with self._swarm_lock:
            if self._swarm_manager is None:
                try:
                    try:
                        from organs.D_Execution.organs.swarm_lifecycle_manager import (
                            SwarmLifecycleManager,
                        )
                    except ImportError:
                        from swarm_lifecycle_manager import (
                            SwarmLifecycleManager,  # type: ignore[no-redef]
                        )
                    self._swarm_manager = SwarmLifecycleManager()
                    logger.info("[Orchestrator] SwarmLifecycleManager initialised.")
                except Exception as exc:
                    raise SwarmDispatchError(
                        f"[Orchestrator] SwarmLifecycleManager unavailable: {exc}"
                    ) from exc
        return self._swarm_manager

    def dispatch_to_swarm(self, task_prompt: str, capability: str = "*", eu_budget: float = 1.0):
        from organs.D_Execution.organs.agent_orchestrator import SwarmDispatchError

        try:
            swarm = self.get_swarm_manager()
        except SwarmDispatchError:
            raise
        try:
            handle = swarm.spawn(capability, eu_budget, task_prompt)
            logger.info(
                "[Orchestrator] Dispatched to swarm: worker='%s' capability='%s'",
                handle.worker_id,
                capability,
            )
            return handle
        except Exception as exc:
            raise SwarmDispatchError(
                f"[Orchestrator] Swarm dispatch failed (capability='{capability}'): {exc}"
            ) from exc

    def get_swarm_results(self, worker_id: str):
        if self._swarm_manager is None:
            return None
        try:
            from nucleus.interfaces.swarm import WorkerBundle, WorkerState

            handle = self._swarm_manager.get_handle(worker_id)
            if handle.state in (WorkerState.REAPED, WorkerState.CRYSTALLIZING):
                task_results = list(getattr(handle, "_task_results", []))
                total_eu = sum(r.eu_consumed for r in task_results)
                return WorkerBundle(
                    handle=handle,
                    task_results=task_results,
                    total_eu_consumed=total_eu,
                    total_tasks=len(task_results),
                    successful_tasks=sum(1 for r in task_results if r.success),
                )
            return None
        except (ImportError, KeyError, AttributeError):
            return None

    def wait_for_swarm(self, worker_id: str, timeout_s: float = 30.0):
        _ResultBus = None
        try:
            try:
                from organs.D_Execution.organs.engine.result_bus import ResultBus as _ResultBus
            except ImportError:
                from engine.result_bus import ResultBus as _ResultBus  # type: ignore[no-redef]
        except ImportError:
            _ResultBus = None
        deadline = time.monotonic() + timeout_s
        accumulated_extra: list = []
        while time.monotonic() < deadline:
            if _ResultBus is not None:
                try:
                    accumulated_extra.extend(_ResultBus.get_instance().drain_results(worker_id))
                except (sqlite3.Error, OSError, ValueError) as e:
                    _log.warning("cleanup failed: %s", e)
            bundle = self.get_swarm_results(worker_id)
            if bundle is not None:
                if accumulated_extra:
                    existing_ids = {r.task_id for r in bundle.task_results}
                    for r in accumulated_extra:
                        if r.task_id not in existing_ids:
                            bundle.task_results.append(r)
                            bundle.total_tasks += 1
                            bundle.total_eu_consumed += r.eu_consumed
                            if r.success:
                                bundle.successful_tasks += 1
                logger.info(
                    "[Orchestrator] Worker '%s' completed: tasks=%d eu=%.2f",
                    worker_id,
                    bundle.total_tasks,
                    bundle.total_eu_consumed,
                )
                return bundle
            time.sleep(0.5)
        if _STRUCTURED_ERRORS_AVAILABLE:
            raise _ErrorCatalog.task_timeout(worker_id, timeout_s=timeout_s)
        raise TimeoutError(
            f"[Orchestrator] Swarm worker '{worker_id}' did not complete within {timeout_s:.1f}s."
        )

    def aggregate_results(self, worker_ids: list[str], task_id: str = ""):
        try:
            try:
                from organs.D_Execution.organs.result_aggregator import ResultAggregator
            except ImportError:
                from result_aggregator import ResultAggregator  # type: ignore[no-redef]
        except ImportError as exc:
            logger.error("[Orchestrator] ResultAggregator not available: %s", exc)
            raise
        _ResultBus = None
        try:
            try:
                from organs.D_Execution.organs.engine.result_bus import ResultBus as _ResultBus
            except ImportError:
                from engine.result_bus import ResultBus as _ResultBus  # type: ignore[no-redef]
        except ImportError:
            _ResultBus = None
        all_results: list = []
        for wid in worker_ids:
            if _ResultBus is not None:
                try:
                    all_results.extend(_ResultBus.get_instance().drain_results(wid))
                except (sqlite3.Error, OSError, ValueError) as e:
                    _log.warning("agent shutdown failed: %s", e)
            if self._swarm_manager is not None:
                try:
                    handle = self._swarm_manager.get_handle(wid)
                    handle_results = list(getattr(handle, "_task_results", []))
                    existing_ids = {getattr(r, "task_id", None) for r in all_results}
                    for r in handle_results:
                        if getattr(r, "task_id", None) not in existing_ids:
                            all_results.append(r)
                except (KeyError, AttributeError) as e:
                    _log.warning("agent cleanup failed: %s", e)
        aggregator = ResultAggregator()
        report = aggregator.aggregate(all_results, task_id=task_id)
        logger.info(
            "[Orchestrator] Aggregated %d results for %d workers — success=%.1f%% eu=%.2f",
            len(all_results),
            len(worker_ids),
            report.success_rate * 100,
            report.eu_consumed,
        )
        return report
