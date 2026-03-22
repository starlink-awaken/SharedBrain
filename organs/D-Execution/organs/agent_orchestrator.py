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
import json
import logging
import os
import threading
import time  # noqa: F401
import uuid  # noqa: F401
from abc import abstractmethod
from typing import Any

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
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


def _build_semantic_orchestrator():
    from organs.D_Execution.organs.semantic_orchestrator import SemanticOrchestrator

    return SemanticOrchestrator()


def _build_arena_engine():
    from bin.devtools.arena_engine import ArenaEngine

    return ArenaEngine(agent_id="Orchestrator-Master")


def _load_evolver():
    try:
        return __import__(
            "organs.D_Genesis.organs.autonomous_evolver", fromlist=["Evolver"]
        ).Evolver
    except (ImportError, AttributeError):
        return None


def _load_holo_memory():
    try:
        return __import__("organs.D_Memory.organs.holo_memory", fromlist=["HoloMemory"]).HoloMemory
    except (ImportError, AttributeError):
        return None


class ArterialOrchestrator(BaseMembrane):
    """Thin orchestrator composing VisionManager, TaskDecomposer, WorkerDispatcher."""

    @property
    def DEFAULT_DB_PATH(self) -> str:
        return PathResolver.resolve_db("execution", "tasks.db")

    def __init__(self, db_path: str | None = None) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/agent_orchestrator.py")
        self.db_path = db_path or self.DEFAULT_DB_PATH
        self.hifi_path = os.environ.get("BOS_HIFI_PATH", "support/docs/full_system.hifi.json")
        self._registry = CapabilityRegistry()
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
        try:
            self._arena = _build_arena_engine()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.warning(f"⚠️ [Orchestrator] ArenaEngine init failed: {e}")
        try:
            self._evolver = _load_evolver()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.warning(f"⚠️ [Orchestrator] AutonomousEvolver init failed: {e}")

    # ─── Fallback getters for __new__-created instances ──────────────────
    def _get_vision(self):
        if hasattr(self, "_vision"):
            return self._vision
        from organs.D_Execution.organs.vision_manager import VisionManager

        v = VisionManager.__new__(VisionManager)
        v._store, v.db_path = getattr(self, "_store", None), getattr(self, "db_path", "")
        return v

    def _get_decomposer(self):
        if hasattr(self, "_decomposer"):
            return self._decomposer
        from organs.D_Execution.organs.task_decomposer import TaskDecomposer

        d = TaskDecomposer.__new__(TaskDecomposer)
        d._store, d.db_path = getattr(self, "_store", None), getattr(self, "db_path", "")
        return d

    def _get_dispatcher(self):
        if hasattr(self, "_dispatcher"):
            return self._dispatcher
        from organs.D_Execution.organs.worker_dispatcher import WorkerDispatcher

        d = WorkerDispatcher.__new__(WorkerDispatcher)
        d._swarm_manager = getattr(self, "_swarm_manager", None)
        d._swarm_lock = getattr(self, "_swarm_lock", threading.Lock())
        d._store, d._registry = getattr(self, "_store", None), getattr(self, "_registry", None)
        d._semantic_orchestrator = None
        return d

    # ─── Delegation: VisionManager ───────────────────────────────────────
    def _ensure_schema(self) -> None:
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def receive_vision(self, content: str) -> str:
        return self._get_vision().receive_vision(content)

    def checkpoint_vision(self, vision_id: str, phase: str, context: dict[str, Any]) -> None:
        self._get_vision().checkpoint_vision(vision_id, phase, context)

    async def perform_rollback(self, vision_id: str, to_phase: str = "Anchoring"):
        return await self._get_vision().perform_rollback(vision_id, to_phase)

    def get_status(self) -> dict[str, Any]:
        return self._get_vision().get_status()

    def validate_internal_state(self) -> bool:
        return self._get_vision().validate_internal_state()

    # ─── Delegation: TaskDecomposer ──────────────────────────────────────
    def decompose_vision(self, vision_id: str):
        self._get_decomposer().decompose_vision(vision_id)

    async def _inject_harvest_knowledge(
        self, vision_id: str, content: str, context: dict[str, Any]
    ) -> dict[str, Any]:
        return await self._get_decomposer().inject_harvest_knowledge(vision_id, content, context)

    # ─── Delegation: WorkerDispatcher ────────────────────────────────────
    def _recruit_symphony_master(self, vision_id: str) -> str | None:
        return self._get_dispatcher().recruit_symphony_master(vision_id)

    def _resolve_target(self, task_id: str, capability: str) -> str | None:
        return self._get_dispatcher().resolve_target(task_id, capability)

    async def _send_single_task(self, tid: str, summary: str, cap: str) -> bool:
        return await self._get_dispatcher().send_single_task(tid, summary, cap)

    async def dispatch_tasks(self, vision_id: str):
        await self._get_dispatcher().dispatch_tasks(vision_id)

    def _get_swarm_manager(self):
        return self._get_dispatcher().get_swarm_manager()

    def dispatch_to_swarm(self, task_prompt: str, capability: str = "*", eu_budget: float = 1.0):
        return self._get_dispatcher().dispatch_to_swarm(task_prompt, capability, eu_budget)

    def get_swarm_results(self, worker_id: str):
        return self._get_dispatcher().get_swarm_results(worker_id)

    def wait_for_swarm(self, worker_id: str, timeout_s: float = 30.0):
        return self._get_dispatcher().wait_for_swarm(worker_id, timeout_s)

    def aggregate_results(self, worker_ids: list[str], task_id: str = ""):
        return self._get_dispatcher().aggregate_results(worker_ids, task_id)

    # ─── Event handlers ──────────────────────────────────────────────────
    async def _handle_spawn(self, params: dict[str, Any]) -> dict[str, Any]:
        result = await self._get_vision().handle_spawn(params)
        if result.get("status") == "success":
            asyncio.create_task(self.execute_symphony(result["vision_id"]))
        return result

    async def _handle_rollback(self, params: dict[str, Any]) -> dict[str, Any]:
        result = await self._get_vision().handle_rollback(params)
        if result.get("status") == "success":
            asyncio.create_task(self.execute_symphony(result.get("task_id", "")))
        return result

    async def _handle_handover(self, params: dict[str, Any]) -> dict[str, Any]:
        result = await self._get_vision().handle_handover(params)
        if result.get("status") == "success":
            asyncio.create_task(self.execute_symphony(result["vision_id"]))
        return result

    async def handover_baton(self, vision_id: str, target_node_id: str | None = None) -> bool:
        return await self._get_vision().handover_baton(vision_id, target_node_id, self.get_trace_id)

    # ─── Phase methods ───────────────────────────────────────────────────
    async def _phase_anchoring(self, vision_id: str):
        _log.info("⚓ [Phase 1: Anchoring] Decomposing vision %s...", vision_id)
        self.decompose_vision(vision_id)

    async def _phase_scaffolding(self, vision_id: str):
        await self._get_decomposer().phase_scaffolding(vision_id)

    async def _phase_implementation(self, vision_id: str):
        _log.info("⚙️ [Phase 3: Implementation] Dispatching tasks for %s...", vision_id)
        await self.dispatch_tasks(vision_id)

    async def _phase_polishing(self, vision_id: str):
        await self._get_decomposer().phase_polishing(vision_id)

    # ─── Master approval ─────────────────────────────────────────────────
    async def _master_approve(self, phase_name: str, vision_id: str) -> bool:
        if self._master_worker == "W-SYSTEM-PROXY":
            logger.info("⚖️ [Orchestrator] System Proxy auto-approving %s", phase_name)
            return True
        logger.info(
            "⚖️ [Orchestrator] Requesting Master (%s) approval for %s...",
            self._master_worker,
            phase_name,
        )
        payload = {"phase": phase_name, "vision_id": vision_id, "action": "REVIEW_AND_APPROVE"}
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router

            result = await Router.call(f"bos://agent/{self._master_worker}/review", payload)
            if result.get("status") == "success" and result.get("approved"):
                logger.info(
                    "✅ [Orchestrator] Master approved %s: %s", phase_name, result.get("reason")
                )
                return True
            logger.warning(
                "❌ [Orchestrator] Master rejected %s: %s", phase_name, result.get("reason")
            )
            return False
        except (TimeoutError, asyncio.CancelledError) as e:
            logger.error("⚠️ [Orchestrator] Error during Master approval: %s", e)
            return True

    # ─── Main orchestration ──────────────────────────────────────────────
    async def execute_symphony(self, vision_id: str):
        """Execute the full Symphony Protocol workflow."""
        _log.info("🎵 [Orchestrator] Running Symphony Protocol for Vision: %s", vision_id)
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router

            sense_res = await Router.call("bos://genesis/ego/sense")
            if sense_res.get("status") == "success":
                state = sense_res["state"]
                eval_res = await Router.call("bos://genesis/ego/evaluate", {"state": state})
                if eval_res.get("status") == "success" and eval_res["motivation"] == "SURVIVE":
                    _log.warning("⚠️ [Orchestrator] SURVIVE mode (EU=%.2f).", state["eu_balance"])
                    await asyncio.sleep(2.0)
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
            TimeoutError,
            ConnectionError,
        ) as e:
            _log.debug("[Orchestrator] Ego intervention skipped: %s", e)
        record = self._store.get(vision_id)
        if not record:
            logger.error("Vision %s not found in store.", vision_id)
            return
        current_phase = record.metadata.get("current_phase", "ANCHORING")
        context = record.metadata.get("context_snapshot", {})
        context = await self._inject_harvest_knowledge(vision_id, record.intent, context)
        self._master_worker = self._recruit_symphony_master(vision_id)
        for phase_key, phase_fn, phase_label, next_phase in [
            ("ANCHORING", self._phase_anchoring, "Anchoring", "SCAFFOLDING"),
            ("SCAFFOLDING", self._phase_scaffolding, "Scaffolding", "IMPLEMENTATION"),
            ("IMPLEMENTATION", self._phase_implementation, "Implementation", "POLISHING"),
            ("POLISHING", self._phase_polishing, "Polishing", "COMPLETED"),
        ]:
            if current_phase == phase_key:
                await phase_fn(vision_id)
                if not await self._master_approve(phase_label, vision_id):
                    return
                current_phase = next_phase
                self.checkpoint_vision(vision_id, current_phase, context)
        logger.info("✅ [Orchestrator] Symphony Protocol finalized for %s.", vision_id)
        await self._post_symphony(vision_id)

    async def _post_symphony(self, vision_id: str) -> None:
        if not self._arena:
            return
        review_report = self._arena.perform_final_review(vision_id)
        verdict = review_report.get("verdict", "FAILED")
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router

            await Router.call(
                "bos://economy/reputation/report",
                {
                    "node_id": "LOCAL-NODE",
                    "success": verdict == "PASSED",
                    "quality": 1.0 if verdict == "PASSED" else 0.2,
                },
            )
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
            TimeoutError,
            ConnectionError,
        ) as e:
            _log.warning("Reputation report failed: %s", e)
        if self._evolver and verdict == "PASSED":
            self._evolver.solidify_knowledge_to_archetype(review_report)
        try:
            if self._master_worker:
                delta = 0.1 if verdict == "PASSED" else -0.05
                Ledger = __import__(
                    "organs.D_Economy.organs.energy_ledger", fromlist=["Ledger"]
                ).Ledger
                Ledger.adjust_worker_leverage(self._master_worker, delta)
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.warning("⚠️ [Orchestrator] leverage adjustment failed: %s", e)
        uri_report = f"bos://memory/workspace/{vision_id}/final_review"
        try:
            memory = _load_holo_memory()()
            memory.write(key=uri_report, value=json.dumps(review_report), sacred=True)
        except (ImportError, TypeError, ValueError, OSError) as exc:
            _log.info("⚠️ [Orchestrator] Failed to persist review report: %s", exc)


Orchestrator = ArterialOrchestrator()
