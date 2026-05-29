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
# Agent Orchestrator ≡ Orchestrator
# 内涵 ≝ {Agent, Orchestrator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AgentOrchestrator)}
# 功能 ⊢ {Agent_Orchestrator, Init_Agent, Validate_Orchestrator}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
ArterialOrchestrator facade — delegates to VisionManager, TaskDecomposer, WorkerDispatcher.
"""


import asyncio
import importlib  # noqa: F401 — tests patch this via module attribute
import logging
import os
import sqlite3
import time  # noqa: F401
import uuid  # noqa: F401
from abc import abstractmethod
from collections.abc import Callable
from typing import Any

from nucleus.Z_Microkernel.facades import get_path_resolver
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry
from nucleus.Z_Spore.interfaces.swarm import TaskResult
from organs.D_Execution.organs.engine.arena_protocol import ArenaReviewProtocol

resolver = get_path_resolver()
from organs.D_Execution.organs.engine.orchestration.vision_executor import VisionExecutor
from organs.D_Execution.organs.engine.orchestration.worker_manager import WorkerManager
from organs.D_Execution.organs.engine.task_store import TaskStore

_log = logging.getLogger(__name__)
logger = logging.getLogger("bos.arterial_orchestrator")

try:
    from nucleus.Z_Spore.interfaces.structured_error import ErrorCatalog as _ErrorCatalog

    _STRUCTURED_ERRORS_AVAILABLE = True
except ImportError:  # pragma: no cover
    _ErrorCatalog = None  # type: ignore[misc]
    _STRUCTURED_ERRORS_AVAILABLE = False


class SwarmDispatchError(RuntimeError):
    """Raised when swarm dispatch cannot complete."""


class AgentOrchestratorInterface(BaseMembrane):
    @abstractmethod
    def decompose_task(self, requirement: str) -> list[dict[str, Any]]:
        """Split a high-level requirement into executable tasks."""

    @abstractmethod
    def assign_worker(self, task_id: str, capabilities: list[str]) -> str:
        """Assign a worker for a task with required capabilities."""

    @abstractmethod
    def track_session(self, session_id: str) -> dict[str, Any]:
        """Return session lifecycle metadata."""


def _build_semantic_orchestrator() -> object:
    from organs.D_Execution.organs.semantic_orchestrator import SemanticOrchestrator

    return SemanticOrchestrator()


def _build_arena_engine() -> ArenaReviewProtocol:
    from organs.D_Execution.organs.engine.arena_factory import build_arena_engine

    return build_arena_engine()


def _load_evolver() -> type[Any] | None:
    try:
        evolver_module: Any = __import__(
            "organs.D_Genesis.organs.autonomous_evolver", fromlist=["Evolver"]
        )
        result: type[Any] | None = evolver_module.Evolver
        return result
    except (ImportError, AttributeError):
        return None


def _load_holo_memory() -> type[object] | None:
    try:
        return __import__("organs.D_Memory.organs.holo_memory", fromlist=["HoloMemory"]).HoloMemory
    except (ImportError, AttributeError):
        return None


class ArterialOrchestrator(BaseMembrane):
    """Thin orchestrator composing VisionManager, TaskDecomposer, WorkerDispatcher."""

    @property
    def DEFAULT_DB_PATH(self) -> str:
        return str(resolver.resolve_db("execution", "tasks.db"))

    def __init__(
        self,
        db_path: str | None = None,
        arena_factory: Callable[[], ArenaReviewProtocol] | None = None,
    ) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/agent_orchestrator.py")
        self.db_path = db_path or self.DEFAULT_DB_PATH
        self.hifi_path = os.environ.get("BOS_HIFI_PATH", "support/docs/full_system.hifi.json")
        self._registry = CapabilityRegistry()
        # Track fire-and-forget tasks for cancellation on shutdown
        self._pending_tasks: set[asyncio.Task[Any]] = set()

        # Initialize semantic orchestrator for dispatcher
        try:
            self._semantic_orchestrator = _build_semantic_orchestrator()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            _log.error("Semantic orchestrator init failed: %s", e)
            self._semantic_orchestrator = None

        self._bind_store_and_workers(self.db_path)

        self._arena: ArenaReviewProtocol | None = None
        try:
            build_arena = arena_factory or _build_arena_engine
            self._arena = build_arena()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.warning(f"⚠️ [Orchestrator] ArenaEngine init failed: {e}")
        try:
            self._evolver = _load_evolver()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.warning(f"⚠️ [Orchestrator] AutonomousEvolver init failed: {e}")

    def _normalize_db_path(self, db_path: str) -> str:
        if db_path == ":memory:":
            return db_path
        return os.path.abspath(db_path)

    def _bind_store_and_workers(self, db_path: str) -> None:
        from organs.D_Execution.organs.task_decomposer import TaskDecomposer
        from organs.D_Execution.organs.worker_dispatcher import WorkerDispatcher

        normalized = self._normalize_db_path(db_path)
        parent = os.path.dirname(normalized)
        if parent:
            os.makedirs(parent, exist_ok=True)

        previous_store = getattr(self, "_store", None)
        if previous_store is not None:
            try:
                previous_store.close()
            except (AttributeError, OSError):
                pass

        self.db_path = normalized
        self._store = TaskStore(normalized)
        self._vision_executor = VisionExecutor(self._store, normalized)
        self._decomposer = TaskDecomposer(self._store, normalized)
        self._dispatcher_impl = WorkerDispatcher(
            self._store, self._registry, self._semantic_orchestrator
        )
        self._worker_manager = WorkerManager(self._dispatcher_impl)

    def _ensure_schema(self) -> None:
        """Compatibility hook used by legacy tests after db_path mutation."""
        expected = self._normalize_db_path(self.db_path)
        current = getattr(self._store, "_db_path", None)
        if current != expected:
            self._bind_store_and_workers(expected)

    @property
    def _swarm_manager(self) -> object | None:
        if hasattr(self, "_dispatcher_impl"):
            return getattr(self._dispatcher_impl, "_swarm_manager", None)
        return self.__dict__.get("_legacy_swarm_manager")

    @_swarm_manager.setter
    def _swarm_manager(self, manager: object | None) -> None:
        if hasattr(self, "_dispatcher_impl"):
            self._dispatcher_impl._swarm_manager = manager
        else:
            self.__dict__["_legacy_swarm_manager"] = manager

    # ─── Delegation: VisionExecutor ──────────────────────────────────────
    def receive_vision(self, content: str, metadata: dict[str, object] | None = None) -> str:
        return self._vision_executor.receive(content, metadata=metadata)

    def checkpoint_vision(self, vision_id: str, phase: str, context: dict[str, Any]) -> None:
        self._vision_executor.checkpoint(vision_id, phase, context)

    async def perform_rollback(self, vision_id: str, to_phase: str = "Anchoring") -> object:
        return await self._vision_executor.rollback(vision_id, to_phase)

    def get_status(self) -> dict[str, Any]:
        return self._vision_executor.get_status()

    def validate_internal_state(self) -> bool:
        return self._vision_executor.validate_state()

    # ─── Delegation: TaskDecomposer ──────────────────────────────────────
    def decompose_vision(self, vision_id: str) -> None:
        self._decomposer.decompose_vision(vision_id)

    async def _inject_harvest_knowledge(
        self, vision_id: str, content: str, context: dict[str, Any]
    ) -> dict[str, Any]:
        decomposer = getattr(self, "_decomposer", None)
        if decomposer is not None and hasattr(decomposer, "inject_harvest_knowledge"):
            return await decomposer.inject_harvest_knowledge(vision_id, content, context)

        try:
            mod = importlib.import_module("organs.D_KnowledgeIntegration.services.context_injector")
            injector = mod.get_context_injector()
        except (ImportError, ModuleNotFoundError, AttributeError) as exc:
            _log.debug("[Orchestrator] Knowledge injector unavailable: %s", exc)
            return context

        try:
            enriched_prompt = await injector.inject_harvest_context(
                persona="symphony_orchestrator",
                task_msg={"role": "user", "content": content},
                workspace_path=str(getattr(self, "db_path", "")),
                knowledge_query=content[:200],
            )
            if enriched_prompt:
                context["knowledge_context"] = enriched_prompt
                _log.info(
                    "[Orchestrator] Knowledge injection OK (%d chars) for %s",
                    len(enriched_prompt),
                    vision_id,
                )
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
            _log.debug("[Orchestrator] Knowledge injection skipped: %s", exc)
        return context

    # ─── Delegation: WorkerManager ───────────────────────────────────────
    def _recruit_symphony_master(self, vision_id: str) -> str | None:
        return self._worker_manager.recruit_master(vision_id)

    def _resolve_target(self, task_id: str, capability: str) -> str | None:
        if self._registry is None:
            return None
        return self._worker_manager.resolve_target(task_id, capability)

    async def _send_single_task(self, tid: str, summary: str, cap: str) -> bool:
        return await self._worker_manager.send_task(tid, summary, cap)

    async def dispatch_tasks(self, vision_id: str) -> None:
        await self._worker_manager.dispatch_tasks(vision_id)

    def dispatch_to_swarm(
        self,
        task_prompt: str,
        capability: str = "*",
        eu_budget: float = 1.0,
        soul_context: dict[str, Any] | None = None,
    ) -> object:
        return self._worker_manager.dispatch_to_swarm(
            task_prompt,
            capability,
            eu_budget,
            soul_context=soul_context,
        )

    def get_swarm_results(self, worker_id: str) -> object | None:
        if hasattr(self, "_worker_manager"):
            return self._worker_manager.get_results(worker_id)

        swarm_manager = getattr(self, "_swarm_manager", None)
        if swarm_manager is None:
            return None
        try:
            from nucleus.Z_Spore.interfaces.swarm import WorkerBundle, WorkerState

            handle = swarm_manager.get_handle(worker_id)
            if handle.state in (WorkerState.REAPED, WorkerState.CRYSTALLIZING):
                task_results = list(getattr(handle, "_task_results", []))
                total_eu = sum(result.eu_consumed for result in task_results)
                bundle = WorkerBundle(
                    handle=handle,
                    task_results=task_results,
                    total_eu_consumed=total_eu,
                    total_tasks=len(task_results),
                    successful_tasks=sum(1 for result in task_results if result.success),
                )
                for attr in (
                    "orchestration_id",
                    "orchestration_target",
                    "orchestration_goal",
                    "control_plane",
                    "controller_session_id",
                    "controller_node_id",
                ):
                    value = getattr(handle, attr, "")
                    if value:
                        setattr(bundle, attr, value)
                return bundle
            return None
        except (ImportError, KeyError, AttributeError):
            return None

    def get_trace_id(self) -> str:
        return uuid.uuid4().hex

    def wait_for_swarm(self, worker_id: str, timeout_s: float = 30.0) -> object:
        result_bus_class: type[object] | None = None
        try:
            from organs.D_Execution.organs.engine.result_bus import ResultBus as ResultBusClass

            result_bus_class = ResultBusClass
        except ImportError:
            result_bus_class = None

        deadline = time.monotonic() + timeout_s
        accumulated_extra: list[TaskResult] = []
        while time.monotonic() < deadline:
            if result_bus_class is not None:
                try:
                    accumulated_extra.extend(result_bus_class.get_instance().drain_results(worker_id))
                except (sqlite3.Error, OSError, ValueError) as exc:
                    _log.warning("cleanup failed: %s", exc)
            bundle = self.get_swarm_results(worker_id)
            if bundle is not None:
                if accumulated_extra:
                    existing_ids = {r.task_id for r in bundle.task_results}
                    for result in accumulated_extra:
                        if result.task_id not in existing_ids:
                            bundle.task_results.append(result)
                            bundle.total_tasks += 1
                            bundle.total_eu_consumed += result.eu_consumed
                            if result.success:
                                bundle.successful_tasks += 1
                logger.info(
                    "[Orchestrator] Worker '%s' completed: tasks=%d eu=%.2f",
                    worker_id,
                    bundle.total_tasks,
                    bundle.total_eu_consumed,
                )
                return bundle
            time.sleep(0.5)

        if _STRUCTURED_ERRORS_AVAILABLE and _ErrorCatalog is not None:
            raise _ErrorCatalog.task_timeout(worker_id, timeout_s=timeout_s)
        raise TimeoutError(
            f"[Orchestrator] Swarm worker '{worker_id}' did not complete within {timeout_s:.1f}s."
        )

    def aggregate_results(self, worker_ids: list[str], task_id: str = "") -> object:
        return self._worker_manager.aggregate_results(worker_ids, task_id)

    # ─── Event handlers ──────────────────────────────────────────────────
    async def _handle_spawn(self, params: dict[str, Any]) -> dict[str, Any]:
        result: dict[str, Any] = await self._vision_executor.handle_spawn(params)
        if result.get("status") == "success":
            task = asyncio.create_task(self.execute_symphony(result["vision_id"]))
            self._pending_tasks.add(task)
            task.add_done_callback(self._pending_tasks.discard)
        return result

    async def _handle_rollback(self, params: dict[str, Any]) -> dict[str, Any]:
        result: dict[str, Any] = await self._vision_executor.rollback(params.get("vision_id", ""))
        if result.get("status") == "success":
            task = asyncio.create_task(self.execute_symphony(result.get("task_id", "")))
            self._pending_tasks.add(task)
            task.add_done_callback(self._pending_tasks.discard)
        return result

    async def _handle_handover(self, params: dict[str, Any]) -> dict[str, Any]:
        # Handle handover via vision executor if supported, otherwise generic
        result: dict[str, Any] = {"status": "success", "vision_id": params.get("vision_id")}
        task = asyncio.create_task(self.execute_symphony(result["vision_id"]))
        self._pending_tasks.add(task)
        task.add_done_callback(self._pending_tasks.discard)
        return result

    async def handover_baton(self, vision_id: str, target_node_id: str | None = None) -> bool:
        from nucleus.Z_Microkernel.organs.uri_router import Router

        result = await Router.call(
            "bos://gateway/federation/transfer_control",
            {
                "vision_id": vision_id,
                "target_node_id": target_node_id or "",
            },
        )
        if isinstance(result, dict):
            return bool(result.get("status") == "success")
        return bool(result)

    # ─── Phase methods ───────────────────────────────────────────────────
    async def _phase_anchoring(self, vision_id: str) -> None:
        _log.info("⚓ [Phase 1: Anchoring] Decomposing vision %s...", vision_id)
        self.decompose_vision(vision_id)

    async def _phase_scaffolding(self, vision_id: str) -> None:
        await self._decomposer.phase_scaffolding(vision_id)

    async def _phase_implementation(self, vision_id: str) -> None:
        _log.info("⚙️ [Phase 3: Implementation] Dispatching tasks for %s...", vision_id)
        await self.dispatch_tasks(vision_id)

    async def _phase_polishing(self, vision_id: str) -> None:
        await self._decomposer.phase_polishing(vision_id)

    def _get_symphony_runner(self) -> object:
        if hasattr(self, "_symphony_runner"):
            return self._symphony_runner
        from organs.D_Execution.organs.symphony_protocol_runner import SymphonyProtocolRunner

        self._symphony_runner: object = SymphonyProtocolRunner(self)  # type: ignore[arg-type]
        return self._symphony_runner

    # ─── Master approval ─────────────────────────────────────────────────
    async def _master_approve(self, phase_name: str, vision_id: str) -> bool:
        result: bool = await self._get_symphony_runner().master_approve(phase_name, vision_id)
        return result

    # ─── Main orchestration ──────────────────────────────────────────────
    async def execute_symphony(self, vision_id: str) -> None:
        """Execute the full Symphony Protocol workflow."""
        await self._get_symphony_runner().execute(vision_id)

    async def _post_symphony(self, vision_id: str) -> None:
        await self._get_symphony_runner().post_symphony(vision_id)
        return None

    async def shutdown_async(self) -> None:
        """Cancel all pending fire-and-forget tasks on shutdown."""
        cancelled = 0
        for task in self._pending_tasks:
            if not task.done():
                task.cancel()
                cancelled += 1
        if cancelled:
            _log.info("[ArterialOrchestrator] Cancelled %d pending tasks", cancelled)
        self._pending_tasks.clear()


# Design intent: global singleton for organ-local task/orchestration coordination.
Orchestrator: ArterialOrchestrator = ArterialOrchestrator()
