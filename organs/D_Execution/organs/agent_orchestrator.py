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

from nucleus.Z_Microkernel.facades import get_path_resolver
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

resolver = get_path_resolver()
from organs.D_Execution.organs.engine.orchestration.vision_executor import VisionExecutor
from organs.D_Execution.organs.engine.orchestration.worker_manager import WorkerManager
from organs.D_Execution.organs.engine.capability_registry import CapabilityRegistry
from organs.D_Execution.organs.engine.task_store import TaskStore

_log = logging.getLogger(__name__)
logger = logging.getLogger("bos.arterial_orchestrator")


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
        
        # Components
        self._vision_executor = VisionExecutor(self._store, self.db_path)
        
        from organs.D_Execution.organs.task_decomposer import TaskDecomposer
        from organs.D_Execution.organs.worker_dispatcher import WorkerDispatcher

        self._decomposer = TaskDecomposer(self._store, self.db_path)
        
        # Initialize semantic orchestrator for dispatcher
        try:
            self._semantic_orchestrator = _build_semantic_orchestrator()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            _log.error("Semantic orchestrator init failed: %s", e)
            self._semantic_orchestrator = None

        self._dispatcher_impl = WorkerDispatcher(
            self._store, self._registry, self._semantic_orchestrator
        )
        self._worker_manager = WorkerManager(self._dispatcher_impl)
        
        try:
            self._arena = _build_arena_engine()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.warning(f"⚠️ [Orchestrator] ArenaEngine init failed: {e}")
        try:
            self._evolver = _load_evolver()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.warning(f"⚠️ [Orchestrator] AutonomousEvolver init failed: {e}")

    # ─── Delegation: VisionExecutor ──────────────────────────────────────
    def receive_vision(self, content: str) -> str:
        return self._vision_executor.receive(content)

    def checkpoint_vision(self, vision_id: str, phase: str, context: dict[str, Any]) -> None:
        self._vision_executor.checkpoint(vision_id, phase, context)

    async def perform_rollback(self, vision_id: str, to_phase: str = "Anchoring") -> Any:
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
        return await self._decomposer.inject_harvest_knowledge(vision_id, content, context)

    # ─── Delegation: WorkerManager ───────────────────────────────────────
    def _recruit_symphony_master(self, vision_id: str) -> str | None:
        return self._worker_manager.recruit_master(vision_id)

    def _resolve_target(self, task_id: str, capability: str) -> str | None:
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
    ) -> Any:
        return self._worker_manager.dispatch_to_swarm(
            task_prompt,
            capability,
            eu_budget,
            soul_context=soul_context,
        )

    def get_swarm_results(self, worker_id: str) -> Any:
        return self._worker_manager.get_results(worker_id)

    def get_trace_id(self) -> str:
        return uuid.uuid4().hex

    def wait_for_swarm(self, worker_id: str, timeout_s: float = 30.0) -> Any:
        return self._worker_manager.wait_for_swarm(worker_id, timeout_s)

    def aggregate_results(self, worker_ids: list[str], task_id: str = "") -> Any:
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
        # Generic handover baton logic
        return True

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

    def _get_symphony_runner(self) -> Any:
        if hasattr(self, "_symphony_runner"):
            return self._symphony_runner
        from organs.D_Execution.organs.symphony_protocol_runner import SymphonyProtocolRunner

        self._symphony_runner: Any = SymphonyProtocolRunner(self)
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
