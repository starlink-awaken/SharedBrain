"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
ArterialOrchestrator facade — delegates to VisionManager, TaskDecomposer, WorkerDispatcher.
"""

from __future__ import annotations

import asyncio
import importlib  # noqa: F401 — tests patch this via module attribute
import logging
import os
import threading
import time  # noqa: F401
import uuid  # noqa: F401
from abc import abstractmethod
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.facades import get_path_resolver

resolver = get_path_resolver()
from organs.D_Execution.organs.engine.capability_registry import CapabilityRegistry
from organs.D_Execution.organs.engine.task_store import TaskStore

_log = logging.getLogger(__name__)
logger = logging.getLogger("bos.arterial_orchestrator")


class SwarmDispatchError(RuntimeError):
    """Raised when dispatch_to_swarm cannot reach SwarmLifecycleManager."""


class AgentOrchestratorInterface(BaseMembrane):
    @abstractmethod
    def decompose_task(self, requirement: str) -> list[dict[str, Any]]: ...
    @abstractmethod
    def assign_worker(self, task_id: str, capabilities: list[str]) -> str: ...
    @abstractmethod
    def track_session(self, session_id: str) -> dict[str, Any]: ...


def _build_semantic_orchestrator() -> Any:
    from organs.D_Execution.organs.semantic_orchestrator import SemanticOrchestrator

    return SemanticOrchestrator()


def _build_arena_engine() -> Any:
    from bin.devtools.arena_engine import ArenaEngine

    return ArenaEngine(agent_id="Orchestrator-Master")


def _load_evolver() -> type[Any] | None:
    try:
        evolver_module: Any = __import__(
            "organs.D_Genesis.organs.autonomous_evolver", fromlist=["Evolver"]
        )
        result: type[Any] | None = evolver_module.Evolver
        return result
    except (ImportError, AttributeError):
        return None


def _load_holo_memory() -> Any:
    try:
        return __import__("organs.D_Memory.organs.holo_memory", fromlist=["HoloMemory"]).HoloMemory
    except (ImportError, AttributeError):
        return None


class ArterialOrchestrator(BaseMembrane):
    """Thin orchestrator composing VisionManager, TaskDecomposer, WorkerDispatcher."""

    @property
    def DEFAULT_DB_PATH(self) -> str:
        return str(resolver.resolve_db("execution", "tasks.db"))

    def __init__(self, db_path: str | None = None) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/agent_orchestrator.py")
        self.db_path = db_path or self.DEFAULT_DB_PATH
        self.hifi_path = os.environ.get("BOS_HIFI_PATH", "support/docs/full_system.hifi.json")
        self._registry = CapabilityRegistry()
        # Track fire-and-forget tasks for cancellation on shutdown
        self._pending_tasks: set[asyncio.Task[Any]] = set()
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._store = TaskStore(self.db_path)
        self._semantic_orchestrator = self._master_worker = self._arena = self._evolver = None
        try:
            self._semantic_orchestrator = _build_semantic_orchestrator()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            _log.error("%s: %s", type(e).__name__, e)
        from organs.D_Execution.organs.task_decomposer import TaskDecomposer
        from organs.D_Execution.organs.vision_manager import VisionManager
        from organs.D_Execution.organs.worker_dispatcher import WorkerDispatcher

        self._vision = VisionManager(self._store, self.db_path)
        self._decomposer = TaskDecomposer(self._store, self.db_path)
        self._dispatcher = WorkerDispatcher(
            self._store, self._registry, self._semantic_orchestrator
        )
        self._swarm_manager = self._dispatcher._swarm_manager
        self._swarm_lock = self._dispatcher._swarm_lock
        try:
            self._arena = _build_arena_engine()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.warning(f"⚠️ [Orchestrator] ArenaEngine init failed: {e}")
        try:
            self._evolver = _load_evolver()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.warning(f"⚠️ [Orchestrator] AutonomousEvolver init failed: {e}")

    # ─── Fallback getters for __new__-created instances ──────────────────
    def _get_vision(self) -> Any:
        if hasattr(self, "_vision"):
            return self._vision
        from organs.D_Execution.organs.vision_manager import VisionManager

        v = VisionManager.__new__(VisionManager)
        v._store, v.db_path = getattr(self, "_store", None), getattr(self, "db_path", "")
        return v

    def _get_decomposer(self) -> Any:
        if hasattr(self, "_decomposer"):
            return self._decomposer
        from organs.D_Execution.organs.task_decomposer import TaskDecomposer

        d = TaskDecomposer.__new__(TaskDecomposer)
        d._store, d.db_path = getattr(self, "_store", None), getattr(self, "db_path", "")
        return d

    def _get_dispatcher(self) -> Any:
        def _sync_swarm_seams(dispatcher: WorkerDispatcher) -> WorkerDispatcher:
            legacy_swarm_manager = getattr(self, "_swarm_manager", None)
            dispatcher_swarm_manager = getattr(dispatcher, "_swarm_manager", None)
            if legacy_swarm_manager is not None:
                dispatcher._swarm_manager = legacy_swarm_manager
            elif dispatcher_swarm_manager is not None:
                self._swarm_manager = dispatcher_swarm_manager
            else:
                self._swarm_manager = None

            legacy_swarm_lock = getattr(self, "_swarm_lock", None)
            if legacy_swarm_lock is not None:
                dispatcher._swarm_lock = legacy_swarm_lock
            else:
                self._swarm_lock = dispatcher._swarm_lock

            return dispatcher

        if hasattr(self, "_dispatcher"):
            return _sync_swarm_seams(self._dispatcher)
        from organs.D_Execution.organs.worker_dispatcher import WorkerDispatcher

        d = WorkerDispatcher.__new__(WorkerDispatcher)
        d._swarm_manager = getattr(self, "_swarm_manager", None)
        d._swarm_lock = getattr(self, "_swarm_lock", threading.Lock())
        d._store, d._registry = getattr(self, "_store", None), getattr(self, "_registry", None)
        d._semantic_orchestrator = None
        return _sync_swarm_seams(d)

    def _get_symphony_runner(self) -> Any:
        if hasattr(self, "_symphony_runner"):
            return getattr(self, "_symphony_runner")
        from organs.D_Execution.organs.symphony_protocol_runner import SymphonyProtocolRunner

        self._symphony_runner: Any = SymphonyProtocolRunner(self)
        return self._symphony_runner

    def _rebind_store_dependencies(self, store: TaskStore) -> None:
        self._store = store
        if hasattr(self, "_vision"):
            self._vision._store = store
            self._vision.db_path = self.db_path
        if hasattr(self, "_decomposer"):
            self._decomposer._store = store
            self._decomposer.db_path = self.db_path
        if hasattr(self, "_dispatcher"):
            self._dispatcher._store = store
            self._dispatcher._registry = getattr(self, "_registry", None)
            self._dispatcher._semantic_orchestrator = getattr(
                self, "_semantic_orchestrator", None
            )

    # ─── Delegation: VisionManager ───────────────────────────────────────
    def _ensure_schema(self) -> None:
        """Ensure database schema exists."""
        os.makedirs(os.path.dirname(self.db_path) or ".", exist_ok=True)
        current_store = getattr(self, "_store", None)
        current_db_path = getattr(current_store, "_db_path", None)
        if current_db_path == self.db_path:
            return

        if current_store is not None:
            current_store.close()
        self._rebind_store_dependencies(TaskStore(self.db_path))

    def receive_vision(self, content: str) -> str:
        result: str = self._get_vision().receive_vision(content)
        return result

    def checkpoint_vision(self, vision_id: str, phase: str, context: dict[str, Any]) -> None:
        self._get_vision().checkpoint_vision(vision_id, phase, context)
        return None

    async def perform_rollback(self, vision_id: str, to_phase: str = "Anchoring") -> Any:
        return await self._get_vision().perform_rollback(vision_id, to_phase)

    def get_status(self) -> dict[str, Any]:
        result: dict[str, Any] = self._get_vision().get_status()
        return result

    def validate_internal_state(self) -> bool:
        result: bool = self._get_vision().validate_internal_state()
        return result

    # ─── Delegation: TaskDecomposer ──────────────────────────────────────
    def decompose_vision(self, vision_id: str) -> None:
        self._get_decomposer().decompose_vision(vision_id)
        return None

    async def _inject_harvest_knowledge(
        self, vision_id: str, content: str, context: dict[str, Any]
    ) -> dict[str, Any]:
        result: dict[str, Any] = await self._get_decomposer().inject_harvest_knowledge(vision_id, content, context)
        return result

    # ─── Delegation: WorkerDispatcher ────────────────────────────────────
    def _recruit_symphony_master(self, vision_id: str) -> str | None:
        result: str | None = self._get_dispatcher().recruit_symphony_master(vision_id)
        return result

    def _resolve_target(self, task_id: str, capability: str) -> str | None:
        result: str | None = self._get_dispatcher().resolve_target(task_id, capability)
        return result

    async def _send_single_task(self, tid: str, summary: str, cap: str) -> bool:
        result: bool = await self._get_dispatcher().send_single_task(tid, summary, cap)
        return result

    async def dispatch_tasks(self, vision_id: str) -> None:
        dispatcher = self._get_dispatcher()
        resolve_target_override = self.__dict__.get("_resolve_target")
        if resolve_target_override is None:
            await dispatcher.dispatch_tasks(vision_id)
            return

        original_resolve_target = dispatcher.resolve_target
        dispatcher.resolve_target = resolve_target_override
        try:
            await dispatcher.dispatch_tasks(vision_id)
        finally:
            dispatcher.resolve_target = original_resolve_target

    def _get_swarm_manager(self) -> Any:
        return self._get_dispatcher().get_swarm_manager()

    def dispatch_to_swarm(
        self,
        task_prompt: str,
        capability: str = "*",
        eu_budget: float = 1.0,
        soul_context: dict[str, Any] | None = None,
    ) -> Any:
        return self._get_dispatcher().dispatch_to_swarm(
            task_prompt,
            capability,
            eu_budget,
            soul_context=soul_context,
        )

    def get_swarm_results(self, worker_id: str) -> Any:
        return self._get_dispatcher().get_swarm_results(worker_id)

    def get_trace_id(self) -> str:
        return uuid.uuid4().hex

    def wait_for_swarm(self, worker_id: str, timeout_s: float = 30.0) -> Any:
        dispatcher = self._get_dispatcher()
        result_getter_override = self.__dict__.get("get_swarm_results")
        if result_getter_override is None:
            return dispatcher.wait_for_swarm(worker_id, timeout_s)

        original_get_swarm_results = dispatcher.get_swarm_results
        dispatcher.get_swarm_results = result_getter_override
        try:
            return dispatcher.wait_for_swarm(worker_id, timeout_s)
        finally:
            dispatcher.get_swarm_results = original_get_swarm_results

    def aggregate_results(self, worker_ids: list[str], task_id: str = "") -> Any:
        return self._get_dispatcher().aggregate_results(worker_ids, task_id)

    # ─── Event handlers ──────────────────────────────────────────────────
    async def _handle_spawn(self, params: dict[str, Any]) -> dict[str, Any]:
        result: dict[str, Any] = await self._get_vision().handle_spawn(params)
        if result.get("status") == "success":
            task = asyncio.create_task(self.execute_symphony(result["vision_id"]))
            self._pending_tasks.add(task)
            task.add_done_callback(self._pending_tasks.discard)
        return result

    async def _handle_rollback(self, params: dict[str, Any]) -> dict[str, Any]:
        result: dict[str, Any] = await self._get_vision().handle_rollback(params)
        if result.get("status") == "success":
            task = asyncio.create_task(self.execute_symphony(result.get("task_id", "")))
            self._pending_tasks.add(task)
            task.add_done_callback(self._pending_tasks.discard)
        return result

    async def _handle_handover(self, params: dict[str, Any]) -> dict[str, Any]:
        result: dict[str, Any] = await self._get_vision().handle_handover(params)
        if result.get("status") == "success":
            task = asyncio.create_task(self.execute_symphony(result["vision_id"]))
            self._pending_tasks.add(task)
            task.add_done_callback(self._pending_tasks.discard)
        return result

    async def handover_baton(self, vision_id: str, target_node_id: str | None = None) -> bool:
        result: bool = await self._get_vision().handover_baton(vision_id, target_node_id, self.get_trace_id)
        return result

    # ─── Phase methods ───────────────────────────────────────────────────
    async def _phase_anchoring(self, vision_id: str) -> None:
        _log.info("⚓ [Phase 1: Anchoring] Decomposing vision %s...", vision_id)
        self.decompose_vision(vision_id)

    async def _phase_scaffolding(self, vision_id: str) -> None:
        await self._get_decomposer().phase_scaffolding(vision_id)

    async def _phase_implementation(self, vision_id: str) -> None:
        _log.info("⚙️ [Phase 3: Implementation] Dispatching tasks for %s...", vision_id)
        await self.dispatch_tasks(vision_id)

    async def _phase_polishing(self, vision_id: str) -> None:
        await self._get_decomposer().phase_polishing(vision_id)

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
# Not a true system-wide singleton — callers who need independent state should
# instantiate ArterialOrchestrator directly rather than importing this module-level
# instance.
Orchestrator: ArterialOrchestrator = ArterialOrchestrator()
