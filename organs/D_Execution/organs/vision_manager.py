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
# Vision Manager ≡ Manager
# 内涵 ≝ {Vision, Manager}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, VisionManager)}
# 功能 ⊢ {Vision_Manager, Init_Vision, Validate_Manager}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import logging
import sqlite3
import time
import uuid
from collections.abc import Callable
from typing import Any

_log = logging.getLogger(__name__)
logger = logging.getLogger("bos.arterial_orchestrator")


class VisionManager:
    """Vision lifecycle: creation, checkpointing, status, rollback, and handover."""

    def __init__(self, store: object, db_path: str) -> None:
        self._store = store
        self.db_path = db_path

    def ensure_schema(self) -> None:
        import os

        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def receive_vision(self, content: str, metadata: dict[str, Any] | None = None) -> str:
        from organs.D_Execution.organs.engine.task_store import TaskRecord, TaskState

        vision_id = f"VIS-{uuid.uuid4().hex[:8].upper()}"
        record = TaskRecord(
            task_id=vision_id,
            intent=content,
            state=TaskState.pending,
            task_type="vision",
            metadata=dict(metadata or {}),
        )
        self._store.save(record)
        _log.info(f"🎭 [Orchestrator] 已接纳新愿景: {vision_id}")
        return vision_id

    def checkpoint_vision(self, vision_id: str, phase: str, context: dict[str, Any]) -> None:
        record = self._store.get(vision_id)
        if not record:
            _log.warning(f"Vision {vision_id} not found for checkpoint.")
            return
        try:
            stats = self._store.fetch_one(
                "SELECT COUNT(*) as count, SUM(estimated_eu) as total_eu "
                "FROM task_records WHERE parent_id = ? AND state = 'completed'",
                (vision_id,),
            )
            enhanced_context = {
                **context,
                "executed_steps": stats["count"] if stats else 0,
                "resource_consumption": stats["total_eu"] if stats and stats["total_eu"] else 0.0,
                "checkpoint_timestamp": time.time(),
            }
        except (sqlite3.Error, TypeError, ValueError) as e:
            _log.warning(f"[TRK-013] 查询执行统计失败: {e}")
            enhanced_context = context
        record.updated_at = time.time()
        record.metadata["current_phase"] = phase
        record.metadata["context_snapshot"] = enhanced_context

        # [RFC-026] Transition state if phase is COMPLETED
        from organs.D_Execution.organs.engine.task_store import TaskState
        if phase.upper() == "COMPLETED":
            record.state = TaskState.completed

        self._store.save(record)
        _log.info(
            f"💾 [TRK-013] Vision {vision_id} checkpointed at phase {phase} "
            f"(steps: {enhanced_context.get('executed_steps', '?')}, "
            f"cost: {enhanced_context.get('resource_consumption', 0.0):.2f} EU)"
        )

    async def perform_rollback(self, vision_id: str, to_phase: str = "Anchoring") -> bool:
        logger.info(f"⏪ [Orchestrator] Rollback for {vision_id} to phase: {to_phase}")
        try:
            from nucleus.Z_Microkernel.engine.workspace_manager import Manager as ws_manager

            result = ws_manager.rollback_workspace(task_id=vision_id)
            if result.get("status") == "success":
                Graph = __import__("organs.D_Memory.organs.fact_graph", fromlist=["Graph"]).Graph
                Graph.add_fact(vision_id, "rolled_back_to", to_phase, {"timestamp": time.time()})
                return True
            logger.error(f"❌ [Orchestrator] Rollback failed: {result.get('message')}")
            return False
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.error(f"⚠️ [Orchestrator] Error during rollback: {e}")
            return False

    def get_status(self) -> dict[str, Any]:
        try:
            visions = self._store.fetch_all(
                "SELECT task_id, state, created_at FROM task_records "
                "WHERE task_type = 'vision' ORDER BY created_at DESC LIMIT 5"
            )
            tasks = self._store.fetch_all(
                "SELECT task_id, intent, state, worker_id FROM task_records "
                "WHERE task_type = 'task' ORDER BY updated_at DESC LIMIT 10"
            )
        except sqlite3.Error:
            visions, tasks = [], []
        return {
            "status": "ACTIVE",
            "active_visions": [dict(v) for v in visions],
            "recent_tasks": [dict(t) for t in tasks],
            "agents": [],
        }

    def validate_internal_state(self) -> bool:
        return True

    async def handle_spawn(self, params: dict[str, Any]) -> dict[str, Any]:
        intent = params.get("intent")
        parent_id = params.get("parent_id") or params.get("_task_id")
        if not intent:
            return {"status": "error", "message": "Missing 'intent' param for spawn"}
        vision_id = self.receive_vision(intent)
        if parent_id:
            try:
                Graph = __import__("organs.D_Memory.organs.fact_graph", fromlist=["Graph"]).Graph
                Graph.add_fact(parent_id, "spawned", vision_id, {"timestamp": time.time()})
            except (
                ImportError,
                ModuleNotFoundError,
                AttributeError,
                TypeError,
                ValueError,
                OSError,
            ) as e:
                _log.warning(f"[Orchestrator] Failed to record spawn link: {e}")
        return {
            "status": "success",
            "vision_id": vision_id,
            "message": f"Symphony spawned for vision {vision_id}",
        }

    async def handle_rollback(self, params: dict[str, Any]) -> dict[str, Any]:
        from organs.D_Execution.organs.engine.task_store import TaskState

        task_id = params.get("task_id") or params.get("vision_id")
        to_phase = params.get("to_phase", "Scaffolding")
        if not task_id:
            return {"status": "error", "message": "task_id required for rollback"}
        success = await self.perform_rollback(task_id, to_phase)
        if success:
            status_map = {
                "Anchoring": TaskState.pending,
                "Scaffolding": TaskState.decomposed,
                "Implementation": TaskState.running,
            }
            self._store.transition(task_id, status_map.get(to_phase, TaskState.pending))
            return {
                "status": "success",
                "message": f"Task {task_id} rolled back to {to_phase}",
                "task_id": task_id,
            }
        return {"status": "error", "message": "Rollback failed"}

    async def handle_handover(self, params: dict[str, Any]) -> dict[str, Any]:
        from organs.D_Execution.organs.engine.task_store import TaskRecord, TaskState

        vision_id, content = params.get("vision_id"), params.get("content")
        phase, context = params.get("phase", "ANCHORING"), params.get("context", {})
        if not vision_id or not content:
            return {"status": "error", "message": "vision_id and content required for handover"}
        record = TaskRecord(
            task_id=vision_id, intent=content, state=TaskState.running, task_type="vision"
        )
        record.metadata["current_phase"] = phase
        record.metadata["context_snapshot"] = context
        record.metadata["handover_count"] = params.get("handover_count", 0)
        self._store.save(record)
        _log.info(f"🤝 [Orchestrator] Handover ACCEPTED for vision {vision_id} at phase {phase}.")
        return {
            "status": "success",
            "vision_id": vision_id,
            "message": f"Handover accepted. Now orchestrating {vision_id} locally.",
        }

    async def handover_baton(
        self, vision_id: str, target_node_id: str | None, get_trace_id_fn: Callable[[], str]
    ) -> bool:
        from organs.D_Execution.organs.engine.task_store import TaskState

        if not target_node_id:
            try:
                from nucleus.Z_Microkernel.organs.uri_router import Router

                top_nodes = await Router.call("bos://economy/reputation/top", {"limit": 1})
                if top_nodes and isinstance(top_nodes, list):
                    target_node_id = top_nodes[0].get("node_id")
            except (
                ImportError,
                ModuleNotFoundError,
                AttributeError,
                TypeError,
                ValueError,
                OSError,
                TimeoutError,
                ConnectionError,
            ) as e:
                _log.warning(f"Failed to fetch top nodes for handover: {e}")
        if not target_node_id:
            _log.warning("No target node available for handover.")
            return False
        record = self._store.get(vision_id)
        if not record:
            return False
        baton = {
            "vision_id": record.task_id,
            "content": record.intent,
            "phase": record.metadata.get("current_phase", "ANCHORING"),
            "context": record.metadata.get("context_snapshot", {}),
            "trace_id": get_trace_id_fn(),
            "handover_count": record.metadata.get("handover_count", 0) + 1,
        }
        try:
            FR = __import__(
                "organs.D_Gateway.organs.federation_router", fromlist=["FederationRouter"]
            ).FederationRouter
            res = await FR().route_to_node(
                target_node_id, {"uri": "bos://execution/symphony/handover", "params": baton}
            )
            if res.get("status") == "success":
                self._store.transition(
                    vision_id, TaskState.cancelled, error="Handed over to federated node."
                )
                _log.info(
                    f"✈️ [Orchestrator] Vision {vision_id} handed over to node {target_node_id}."
                )
                return True
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            TimeoutError,
            ConnectionError,
            sqlite3.Error,
        ) as e:
            _log.error(f"❌ [Orchestrator] Handover failed: {e}")
        return False
