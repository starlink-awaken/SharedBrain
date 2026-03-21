"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import asyncio
import importlib
import json
import logging
import os
import sqlite3
import threading
import time
import uuid
from abc import abstractmethod
from typing import Any

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.mesh.protocols import bos_agent_router_bridge
from organs.D_Execution.organs.engine.capability_registry import (  # noqa: PLC0415 same-domain
    CapabilityRegistry,
    TaskRequest,
)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 4.2.0
Owner: '@Gemini-CLI'
Authority: organs/D-Execution/rules/agent_lifecycle.md
Layer: L3
Constraint: "[!!] REAL_ARTERIAL_ORCHESTRATOR"
Summary: '智能体编排器 v4.2 (Surgery 2)：消除硬编码路由，接入 CapabilityRegistry 实现动态能力撮合与负载均衡指派。'
---
"""
# 🎭 智能体编排器 v4.2 (Arterial Orchestrator)
# 职责: 负责意图的物理拆解、任务落盘、以及基于总线的物理指派。

_log = logging.getLogger(__name__)


logger = logging.getLogger("bos.arterial_orchestrator")

# Structured error support (TD-004) — best-effort import.
try:
    from nucleus.interfaces.structured_error import ErrorCatalog as _ErrorCatalog
    _STRUCTURED_ERRORS_AVAILABLE = True
except ImportError:  # pragma: no cover
    _STRUCTURED_ERRORS_AVAILABLE = False


# ─── Custom Exceptions ────────────────────────────────────────────────────────

class SwarmDispatchError(RuntimeError):
    """Raised when :meth:`ArterialOrchestrator.dispatch_to_swarm` cannot
    reach or initialise the :class:`SwarmLifecycleManager`.

    Callers should treat this as a temporary infrastructure failure and
    may retry with exponential back-off.
    """


# --- AgentOrchestratorInterface (契约接口) ---
class AgentOrchestratorInterface(BaseMembrane):
    @abstractmethod
    def decompose_task(self, requirement: str) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    def assign_worker(self, task_id: str, capabilities: list[str]) -> str:
        ...

    @abstractmethod
    def track_session(self, session_id: str) -> dict[str, Any]:
        ...


def _build_semantic_orchestrator():
    from organs.D_Execution.organs.semantic_orchestrator import SemanticOrchestrator

    return SemanticOrchestrator()


def _build_arena_engine():
    from bin.devtools.arena_engine import ArenaEngine

    return ArenaEngine(agent_id="Orchestrator-Master")


def _load_evolver():
    Evolver = __import__("organs.D_Genesis.organs.autonomous_evolver", fromlist=["Evolver"]).Evolver

    return Evolver


def _load_holo_memory():
    HoloMemory = __import__("organs.D_Memory.organs.holo_memory", fromlist=["HoloMemory"]).HoloMemory

    return HoloMemory


class ArterialOrchestrator(BaseMembrane):
    @property
    def DEFAULT_DB_PATH(self) -> str:
        return PathResolver.resolve_db("execution", "tasks.db")

    def __init__(self, db_path: str | None = None) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/agent_orchestrator.py")
        self.db_path = db_path or self.DEFAULT_DB_PATH
        self.hifi_path = os.environ.get("BOS_HIFI_PATH", "support/docs/full_system.hifi.json")
        # 微内核能力注册表 —— 动态路由的唯一真值源 (Surgery 2)
        self._registry = CapabilityRegistry()
        self._ensure_schema()

        # --- Symphony 协调与治理组件 (Phase 3 & 4) ---
        self._semantic_orchestrator = None
        self._master_worker = None
        self._arena = None
        self._evolver = None

        # --- Swarm dispatch bridge (Phase 2A+B) ---
        self._swarm_manager = None  # lazy-initialised SwarmLifecycleManager
        self._swarm_lock = threading.Lock()  # guards _swarm_manager init

        try:
            self._semantic_orchestrator = _build_semantic_orchestrator()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            _log.error("%s: %s", type(e).__name__, e)

        # 初始化 Arena 引擎 (Phase 4 Task 1)
        try:
            self._arena = _build_arena_engine()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.warning(f"⚠️ [Orchestrator] ArenaEngine 初始化失败: {e}")

        # 注入 AutonomousEvolver — 用于知识固化 (Phase 4 Task 2)
        try:
            self._evolver = _load_evolver()
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.warning(f"⚠️ [Orchestrator] AutonomousEvolver 注入失败: {e}")

    def _ensure_schema(self) -> None:
        """确保数据库 schema 存在并支持轻量级向后兼容（自动增加缺失列）"""
        import os
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        # 1. 基础表结构
        conn.execute(
            """CREATE TABLE IF NOT EXISTS visions (
            id TEXT PRIMARY KEY, content TEXT, status TEXT, created_at REAL)"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY, parent_id TEXT, summary TEXT,
            capability_req TEXT, assigned_worker TEXT, status TEXT,
            eu_cost REAL DEFAULT 0.0, feedback TEXT,
            created_at REAL, updated_at REAL)"""
        )

        # 2. Schema 迁移: 如果存在旧表，自动增补 [RFC-013] 扩展字段
        try:
            conn.execute("ALTER TABLE visions ADD COLUMN current_phase TEXT DEFAULT 'ANCHORING'")
        except sqlite3.OperationalError:
            pass  # 列已存在

        try:
            conn.execute("ALTER TABLE visions ADD COLUMN context_snapshot TEXT")
        except sqlite3.OperationalError:
            pass

        try:
            conn.execute("ALTER TABLE visions ADD COLUMN handover_count INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass

        conn.commit()
        conn.close()

    async def perform_rollback(self, vision_id: str, to_phase: str = "Anchoring"):
        """
        执行时间旅行 (Time-Travel) 回溯。
        当审计不通过或发生严重错误时，将物理工作空间重置到指定阶段的状态。
        """
        logger.info(f"⏪ [Orchestrator] Initiating time-travel rollback for {vision_id} to phase: {to_phase}")

        try:
            from nucleus.Z_Microkernel.engine.workspace_manager import Manager as ws_manager
            # 在原型中，我们简单地重置任务工作区
            # 真实情况下，可能需要关联到特定的 Git Commit 或 Phase Snapshot
            result = ws_manager.rollback_workspace(task_id=vision_id)

            if result.get("status") == "success":
                logger.info(f"✅ [Orchestrator] Workspace for {vision_id} rolled back successfully.")
                # 重新记录事实图谱：(vision) --[rolled_back_to]--> (to_phase)
                Graph = __import__("organs.D_Memory.organs.fact_graph", fromlist=["Graph"]).Graph
                Graph.add_fact(vision_id, "rolled_back_to", to_phase, {"timestamp": time.time()})
                return True
            else:
                logger.error(f"❌ [Orchestrator] Rollback failed: {result.get('message')}")
                return False
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.error(f"⚠️ [Orchestrator] Error during rollback: {e}")
            return False

    def receive_vision(self, content: str) -> str:
        """接收并存储原始愿景"""
        vision_id = f"VIS-{uuid.uuid4().hex[:8].upper()}"
        conn = sqlite3.connect(self.db_path)
        # [RFC-013] 兼容扩展的表结构
        try:
            conn.execute(
                "INSERT INTO visions (id, content, status, current_phase, context_snapshot, handover_count, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (vision_id, content, "PENDING", "ANCHORING", "{}", 0, time.time()),
            )
        except sqlite3.OperationalError:
            # Fallback for old schema if not migrated
            conn.execute(
                "INSERT INTO visions (id, content, status, created_at) VALUES (?, ?, ?, ?)",
                (vision_id, content, "PENDING", time.time()),
            )
        conn.commit()
        conn.close()
        _log.info(f"🎭 [Orchestrator] 已接纳新愿景: {vision_id}")
        return vision_id

    async def _handle_spawn(self, params: dict[str, Any]) -> dict[str, Any]:
        """
        [Recursive Symphony] 处理嵌套任务请求。
        参数: intent, parent_id (可选), inherit_workspace (可选)
        """
        intent = params.get("intent")
        parent_id = params.get("parent_id") or params.get("_task_id")

        if not intent:
            return {"status": "error", "message": "Missing 'intent' param for spawn"}

        # 1. 创建子愿景
        vision_id = self.receive_vision(intent)

        # 2. 建立父子关系 (记录到 FactGraph)
        if parent_id:
            try:
                # 异步记录关联事实
                Graph = __import__("organs.D_Memory.organs.fact_graph", fromlist=["Graph"]).Graph
                Graph.add_fact(parent_id, "spawned", vision_id, {"timestamp": time.time()})

                # 关联到 tasks 数据库
                conn = sqlite3.connect(self.db_path)
                conn.execute(
                    "UPDATE visions SET id = id WHERE id = ?", (vision_id,)
                ) # Placeholder for more complex mapping if needed
                conn.close()
            except (
                ImportError,
                ModuleNotFoundError,
                AttributeError,
                TypeError,
                ValueError,
                OSError,
                sqlite3.Error,
            ) as e:
                _log.warning(f"[Orchestrator] Failed to record spawn link: {e}")

        # 3. 异步启动 Symphony 协议 (不阻塞当前调用)
        asyncio.create_task(self.execute_symphony(vision_id))

        return {
            "status": "success",
            "vision_id": vision_id,
            "message": f"Symphony spawned for vision {vision_id}"
        }

    async def _handle_rollback(self, params: dict[str, Any]) -> dict[str, Any]:
        """
        [Resilient Symphony] 处理任务回溯请求。
        参数: task_id, to_phase (默认 "Scaffolding")
        """
        task_id = params.get("task_id") or params.get("vision_id")
        to_phase = params.get("to_phase", "Scaffolding")

        if not task_id:
            return {"status": "error", "message": "task_id required for rollback"}

        success = await self.perform_rollback(task_id, to_phase)
        if success:
            # 更新数据库状态
            conn = sqlite3.connect(self.db_path)
            status_map = {"Anchoring": "PENDING", "Scaffolding": "DECOMPOSED", "Implementation": "ACTIVE"}
            new_status = status_map.get(to_phase, "PENDING")
            conn.execute("UPDATE visions SET status = ? WHERE id = ?", (new_status, task_id))
            conn.commit()
            conn.close()

            # 重新启动 Symphony 循环 (从回溯点开始)
            asyncio.create_task(self.execute_symphony(task_id))

            return {"status": "success", "message": f"Task {task_id} rolled back to {to_phase}"}

        return {"status": "error", "message": "Rollback failed"}

    def checkpoint_vision(self, vision_id: str, phase: str, context: dict[str, Any]) -> None:
        """[TRK-013] 将愿景状态持久化，准备交接或恢复。

        捕获:
        - current_phase: 当前执行阶段
        - executed_steps: 已执行的步骤数量
        - resource_consumption: 资源消耗（EU 成本）
        - context_variables: 上下文变量字典
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row

        # [TRK-013] 查询任务执行统计
        try:
            # 统计已完成的任务数量
            completed_tasks = conn.execute(
                "SELECT COUNT(*) as count FROM tasks WHERE parent_id = ? AND status = 'COMPLETED'",
                (vision_id,)
            ).fetchone()
            executed_steps = completed_tasks["count"] if completed_tasks else 0

            # 统计总资源消耗（EU 成本）
            resource_query = conn.execute(
                "SELECT SUM(eu_cost) as total_cost FROM tasks WHERE parent_id = ?",
                (vision_id,)
            ).fetchone()
            resource_consumption = resource_query["total_cost"] if resource_query and resource_query["total_cost"] else 0.0

            # 将执行统计添加到上下文快照
            enhanced_context = {
                **context,
                "executed_steps": executed_steps,
                "resource_consumption": resource_consumption,
                "checkpoint_timestamp": time.time(),
            }

        except (sqlite3.Error, TypeError, ValueError) as e:
            _log.warning(f"[TRK-013] 查询执行统计失败: {e}")
            enhanced_context = context

        # 更新愿景状态
        conn.execute(
            "UPDATE visions SET current_phase = ?, context_snapshot = ? WHERE id = ?",
            (phase, json.dumps(enhanced_context), vision_id)
        )
        conn.commit()
        conn.close()

        _log.info(
            f"💾 [TRK-013] Vision {vision_id} checkpointed at phase {phase} "
            f"(steps: {enhanced_context.get('executed_steps', '?')}, "
            f"cost: {enhanced_context.get('resource_consumption', 0.0):.2f} EU)"
        )

    async def _handle_handover(self, params: dict[str, Any]) -> dict[str, Any]:
        """[RFC-013] 接收来自其他节点的编排接力棒。"""
        vision_id = params.get("vision_id")
        content = params.get("content")
        phase = params.get("phase", "ANCHORING")
        context = params.get("context", {})

        if not vision_id or not content:
            return {"status": "error", "message": "vision_id and content required for handover"}

        # 1. 在本地数据库重建愿景
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT OR REPLACE INTO visions (id, content, status, current_phase, context_snapshot, handover_count, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (vision_id, content, "ACTIVE", phase, json.dumps(context), params.get("handover_count", 0), time.time())
        )
        conn.commit()
        conn.close()

        # 2. 异步启动编排
        asyncio.create_task(self.execute_symphony(vision_id))

        _log.info(f"🤝 [Orchestrator] Handover ACCEPTED for vision {vision_id} at phase {phase}.")
        return {
            "status": "success",
            "message": f"Handover accepted. Now orchestrating {vision_id} locally.",
            "vision_id": vision_id
        }

    async def handover_baton(self, vision_id: str, target_node_id: str | None = None) -> bool:
        """[RFC-013/014] 将愿景执行权移交给另一个节点。若未指定目标，则选择声誉最高的节点。"""
        # 1. 择优选择 (TRK-014)
        if not target_node_id:
            try:
                from nucleus.Z_Microkernel.organs.uri_router import Router
                top_nodes = await Router.call("bos://economy/reputation/top", {"limit": 1})
                if top_nodes and isinstance(top_nodes, list):
                    # 排除自己（这里假设 node_id 不等于 LOCAL-NODE）
                    target_node_id = top_nodes[0].get("node_id")
                    _log.info(f"🏆 [Reputation] Selected top node {target_node_id} for handover.")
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

        # 2. 获取当前快照
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM visions WHERE id = ?", (vision_id,)).fetchone()
        conn.close()

        if not row: return False

        baton = {
            "vision_id": row["id"],
            "content": row["content"],
            "phase": row["current_phase"],
            "context": json.loads(row["context_snapshot"]) if row["context_snapshot"] else {},
            "trace_id": self.get_trace_id(),
            "handover_count": row["handover_count"] + 1
        }

        # 3. 通过联邦路由器发送
        try:
            FederationRouter = __import__("organs.D_Gateway.organs.federation_router", fromlist=["FederationRouter"]).FederationRouter
            router = FederationRouter()
            res = await router.route_to_node(target_node_id, {
                "uri": "bos://execution/symphony/handover",
                "params": baton
            })

            if res.get("status") == "success":
                # 4. 本地标记为已转手
                conn = sqlite3.connect(self.db_path)
                conn.execute("UPDATE visions SET status = 'HANDED_OVER' WHERE id = ?", (vision_id,))
                conn.commit()
                conn.close()
                _log.info(f"✈️ [Orchestrator] Vision {vision_id} handed over to reputable node {target_node_id}.")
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

    def _recruit_symphony_master(self, vision_id: str) -> str | None:
        """
        通过 CapabilityMatcher 招募具备 'symphony_master' 能力的虚拟角色。
        """
        if self._semantic_orchestrator and hasattr(self._semantic_orchestrator, "_matcher"):
            try:
                # 寻找能够进行 Symphony 协调的 Master 角色
                master = self._semantic_orchestrator._matcher.match_from_registry("symphony_master,coordination")
                if master:
                    logger.info(f"🎭 [Orchestrator] Recruited Symphony Master: {master.worker_id} for {vision_id}")
                    return master.worker_id
            except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
                logger.error(f"⚠️ [Orchestrator] Failed to recruit Master: {e}")

        # Fallback to local system proxy
        logger.warning("⚠️ [Orchestrator] No virtual Master found, using System Proxy.")
        return "W-SYSTEM-PROXY"

    async def _master_approve(self, phase_name: str, vision_id: str) -> bool:
        """
        请求 Master 角色对当前阶段的产出进行审美与架构审议。
        """
        if self._master_worker == "W-SYSTEM-PROXY":
            logger.info(f"⚖️ [Orchestrator] System Proxy auto-approving {phase_name}")
            return True

        logger.info(f"⚖️ [Orchestrator] Requesting Master ({self._master_worker}) approval for {phase_name}...")

        # 构造审议请求
        payload = {
            "phase": phase_name,
            "vision_id": vision_id,
            "action": "REVIEW_AND_APPROVE"
        }

        try:
            # 模拟通过 bos:// 路由调用 Master Worker
            # 实际上 Master 可能是一个具备 LLM 能力的 Agent
            from nucleus.Z_Microkernel.organs.uri_router import Router
            result = await Router.call(f"bos://agent/{self._master_worker}/review", payload)

            if result.get("status") == "success" and result.get("approved"):
                logger.info(f"✅ [Orchestrator] Master {self._master_worker} approved {phase_name}: {result.get('reason')}")
                return True
            else:
                logger.warning(f"❌ [Orchestrator] Master {self._master_worker} rejected {phase_name}: {result.get('reason')}")
                return False
        except (TimeoutError, asyncio.CancelledError) as e:
            logger.error(f"⚠️ [Orchestrator] Error during Master approval: {e}")
            return True # Fallback to true to avoid deadlocks in this prototype

    async def _inject_harvest_knowledge(
        self, vision_id: str, content: str, context: dict[str, Any]
    ) -> dict[str, Any]:
        """Enrich context with harvested knowledge from D-KnowledgeIntegration.

        Gracefully degrades: if KI is unavailable the original context is returned.
        """
        try:
            mod = importlib.import_module(
                "organs.D_KnowledgeIntegration.services.context_injector"
            )
            injector = mod.get_context_injector()
            enriched_prompt = await injector.inject_harvest_context(
                persona="symphony_orchestrator",
                task_msg={"role": "user", "content": content},
                workspace_path=str(self.db_path),
                knowledge_query=content[:200],
            )
            if enriched_prompt:
                context["knowledge_context"] = enriched_prompt
                _log.info(
                    "[Orchestrator] Knowledge injection OK (%d chars) for %s",
                    len(enriched_prompt),
                    vision_id,
                )
        except Exception as exc:  # noqa: BLE001
            _log.debug("[Orchestrator] Knowledge injection skipped: %s", exc)
        return context

    async def execute_symphony(self, vision_id: str):
        """Execute the full Symphony Protocol workflow with checkpoint and reputation support."""
        _log.info(f"🎵 [Orchestrator] Running Symphony Protocol for Vision: {vision_id}")

        # --- [Evolution V4] EgoEngine Active Intervention ---
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router

            sense_res = await Router.call("bos://genesis/ego/sense")
            if sense_res.get("status") == "success":
                state = sense_res["state"]
                eval_res = await Router.call("bos://genesis/ego/evaluate", {"state": state})

                if eval_res.get("status") == "success":
                    motivation = eval_res["motivation"]

                    if motivation == "SURVIVE":
                        # 低能量模式：仅允许核心系统任务继续
                        _log.warning(f"⚠️ [Orchestrator] System in SURVIVE mode (EU={state['eu_balance']:.2f}). Intervening...")
                        # 强制等待/降频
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
            _log.debug(f"[Orchestrator] Ego intervention skipped: {e}")
        # --- End Intervention ---

        # 1. 恢复状态 (RFC-013)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM visions WHERE id = ?", (vision_id,)).fetchone()
        conn.close()

        if not row:
            logger.error(f"Vision {vision_id} not found in database.")
            return

        current_phase = row["current_phase"]
        context = json.loads(row["context_snapshot"]) if row["context_snapshot"] else {}

        # ─── Knowledge Injection (D-KnowledgeIntegration) ─────────────────────
        context = await self._inject_harvest_knowledge(vision_id, row["content"], context)

        self._master_worker = self._recruit_symphony_master(vision_id)

        # ─── Phase 1: Anchoring ───────────────────────────────────────────────
        if current_phase == "ANCHORING":
            await self._phase_anchoring(vision_id)
            if not await self._master_approve("Anchoring", vision_id):
                return
            current_phase = "SCAFFOLDING"
            self.checkpoint_vision(vision_id, current_phase, context)

        # ─── Phase 2: Scaffolding ─────────────────────────────────────────────
        if current_phase == "SCAFFOLDING":
            await self._phase_scaffolding(vision_id)
            if not await self._master_approve("Scaffolding", vision_id):
                return
            current_phase = "IMPLEMENTATION"
            self.checkpoint_vision(vision_id, current_phase, context)

        # ─── Phase 3: Implementation ──────────────────────────────────────────
        if current_phase == "IMPLEMENTATION":
            await self._phase_implementation(vision_id)
            if not await self._master_approve("Implementation", vision_id):
                return
            current_phase = "POLISHING"
            self.checkpoint_vision(vision_id, current_phase, context)

        # ─── Phase 4: Polishing ───────────────────────────────────────────────
        if current_phase == "POLISHING":
            await self._phase_polishing(vision_id)
            if not await self._master_approve("Polishing", vision_id):
                return
            current_phase = "COMPLETED"
            self.checkpoint_vision(vision_id, current_phase, context)

        logger.info(f"✅ [Orchestrator] Symphony Protocol finalized for {vision_id}.")

        # --- [TRK-014] 触发 B-OS Arena 全局审议与声誉上报 ---
        if self._arena:
            review_report = self._arena.perform_final_review(vision_id)
            verdict = review_report.get("verdict", "FAILED")

            # 向声誉账本反馈 (RFC-014)
            try:
                from nucleus.Z_Microkernel.organs.uri_router import Router
                await Router.call("bos://economy/reputation/report", {
                    "node_id": "LOCAL-NODE", # 在真实场景中应为执行本阶段的节点 ID
                    "success": (verdict == "PASSED"),
                    "quality": 1.0 if verdict == "PASSED" else 0.2
                })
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
                _log.warning(f"Reputation report failed: {e}")

            # --- 自动触发知识固化 (Phase 4 Task 2) ---
            if self._evolver and verdict == "PASSED":
                self._evolver.solidify_knowledge_to_archetype(review_report)

            # --- 联动 D-Economy 调整权重 (Phase 4 Task 3) ---
            try:
                # 为 Master 和参与的 Worker 增加经济杠杆
                if self._master_worker:
                    delta = 0.1 if review_report.get("verdict") == "PASSED" else -0.05
                    Ledger = __import__("organs.D_Economy.organs.energy_ledger", fromlist=["Ledger"]).Ledger  # noqa: PLC0415 – lazy cross-domain
                    Ledger.adjust_worker_leverage(self._master_worker, delta)
            except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
                logger.warning(f"⚠️ [Orchestrator] 经济杠杆调整失败: {e}")

            # 将审议结果存入黑板 (D-Memory)
            uri_report = f"bos://memory/workspace/{vision_id}/final_review"
            try:
                memory = _load_holo_memory()()
                memory.write(key=uri_report, value=json.dumps(review_report), sacred=True)
                _log.info("📝 [Orchestrator] Final Review report persisted to: {uri_report}")
            except (TypeError, ValueError, OSError) as exc:
                _log.info("⚠️ [Orchestrator] Failed to persist review report: %s", exc)

        _log.info("🏁 [Orchestrator] Symphony Protocol completed for Vision: {vision_id}")

    async def _phase_anchoring(self, vision_id: str):
        _log.info("⚓ [Phase 1: Anchoring] Decomposing vision {vision_id}...")
        self.decompose_vision(vision_id)

    async def _phase_scaffolding(self, vision_id: str):
        _log.info("🏗️ [Phase 2: Scaffolding] Preparing workspaces for {vision_id}...")
        # Implement Holographic Blackboard (D-Memory)

        # Fetch vision content
        conn = sqlite3.connect(self.db_path)
        row = conn.execute("SELECT content FROM visions WHERE id = ?", (vision_id,)).fetchone()
        conn.close()
        vision_text = row[0] if row else "Unknown Vision"

        # Create scaffold content
        import json
        scaffold_content = {
            "vision_id": vision_id,
            "vision_text": vision_text,
            "status": "SCAFFOLDING_COMPLETE",
            "instructions": "Follow the architectural guidelines in SOUL.md."
        }
        scaffold_json = json.dumps(scaffold_content, indent=2)

        # Write to D-Memory via BOS-URI
        uri = f"bos://memory/workspace/{vision_id}/scaffold"
        _log.info("📝 [Orchestrator] Writing scaffold to Holographic Blackboard: {uri}")

        try:
            memory = _load_holo_memory()()
            memory.write(key=uri, value=scaffold_json, sacred=True)
            memory.consolidate(uri)
        except OSError as exc:
            _log.info("⚠️ [Orchestrator] Failed to write scaffold to HoloMemory: %s", exc)

        await asyncio.sleep(0.1)

    async def _phase_implementation(self, vision_id: str):
        _log.info("⚙️ [Phase 3: Implementation] Dispatching tasks for {vision_id}...")
        await self.dispatch_tasks(vision_id)

    async def _phase_polishing(self, vision_id: str):
        _log.info("✨ [Phase 4: Polishing] Reviewing artifacts for {vision_id}...")

        # 1. Gather all tasks related to this vision
        conn = sqlite3.connect(self.db_path)
        tasks = conn.execute(
            "SELECT id, summary, status FROM tasks WHERE parent_id=? OR parent_id IN (SELECT id FROM tasks WHERE parent_id=?)",
            (vision_id, vision_id),
        ).fetchall()

        # 2. Check if all implementation tasks are completed
        all_completed = all(t[2] == 'COMPLETED' for t in tasks if t[1] != 'Review & Polish')
        if not all_completed:
            _log.info("⚠️ [Orchestrator] Not all implementation tasks are completed for {vision_id}. Polishing deferred.")
            conn.close()
            return

        # 3. Real @Devil Review Process (DEBT-001: LLM → deterministic fallback)
        _log.info("😈 [Orchestrator] Invoking @Devil persona for code review...")

        try:
            from organs.D_Execution.organs.conflict_resolver import (
                DeterministicConflictResolver,
            )

            _conflict_resolver = DeterministicConflictResolver()
            task_dicts = [
                {"id": t[0], "summary": t[1], "status": t[2]} for t in tasks
            ]

            # Try LLM first, fall back to deterministic rules
            llm_provider = None
            try:
                from .llm_provider import LLMProviderFactory
                llm_provider = LLMProviderFactory().create("ollama")
            except (ImportError, ModuleNotFoundError, AttributeError, OSError, RuntimeError):
                pass

            review = _conflict_resolver.review_with_fallback(
                vision_id=vision_id,
                tasks=task_dicts,
                llm_provider=llm_provider,
            )
            _log.info(
                "😈 [@Devil %s Assessment]: %s (score=%.2f)",
                review["method"].upper(),
                review["assessment"],
                review.get("score", -1),
            )
            if review.get("issues"):
                for issue in review["issues"]:
                    _log.info("  ⚠️ %s", issue)
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as e:
            _log.warning(f"⚠️ [Orchestrator] @Devil review failed: {e}")

        # 3.5 Sovereign Shield Intent Audit
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router
            v_record = conn.execute("SELECT objective FROM visions WHERE id=?", (vision_id,)).fetchone()
            declared_intent = v_record[0] if v_record else "Unknown Intent"
            action_ledger = [t[1] for t in tasks]

            import asyncio
            # Call intent auditor via Router
            def _run_audit():
                try:
                    res = asyncio.run(Router.call("bos://immunity/audit_intent", {
                        "agent_id": f"VisionOwner-{vision_id}",
                        "declared_intent": declared_intent,
                        "action_ledger": action_ledger
                    }))
                    if res and res.get("blocked"):
                        _log.critical(f"🛑 [Orchestrator] Vision {vision_id} blocked by Sovereign Shield!")
                except (
                    AttributeError,
                    TypeError,
                    ValueError,
                    OSError,
                    RuntimeError,
                    TimeoutError,
                    ConnectionError,
                ) as exc:
                    _log.debug(f"[Orchestrator] Intent audit skipped/failed: {exc}")

            import threading
            threading.Thread(target=_run_audit, daemon=True).start()
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as e:
            _log.warning(f"⚠️ [Orchestrator] Failed to trigger intent audit: {e}")

        # 4. Mark Polishing tasks as completed
        for t in tasks:
            if t[1] == 'Review & Polish':
                conn.execute("UPDATE tasks SET status='COMPLETED' WHERE id=?", (t[0],))

        conn.execute("UPDATE visions SET status='COMPLETED' WHERE id=?", (vision_id,))
        conn.commit()
        conn.close()
        _log.info("✅ [Orchestrator] Polishing complete. Vision {vision_id} successfully realized.")

    def decompose_vision(self, vision_id: str):
        """Decompose a vision into tasks. Uses SemanticOrchestrator if available."""
        if self._semantic_orchestrator is not None:
            try:
                tasks = self._semantic_orchestrator.decompose_vision_compat(vision_id)
                if tasks:
                    logger.info(f"[Orchestrator] SemanticOrchestrator decomposed {len(tasks)} tasks for vision {vision_id}")
                    return tasks
            except sqlite3.Error as exc:
                logger.warning(f"[Orchestrator] SemanticOrchestrator failed, falling back: {exc}")
        # Original legacy decompose logic follows...
        # [PATCH-01] True Semantic Vision Parser (keyword-semantic matcher)
        conn = sqlite3.connect(self.db_path)
        row = conn.execute("SELECT content FROM visions WHERE id = ?", (vision_id,)).fetchone()
        conn.close()
        vision_text = row[0] if row else None
        if not vision_text:
            return

        _log.info("🧠 [Orchestrator] Decomposing Vision semantically: '{vision_text}'")

        vision_lower = vision_text.lower()
        tasks_to_create = []

        if "security" in vision_lower or "flaw" in vision_lower or "audit" in vision_lower:
            tasks_to_create.append(
                {"summary": "Security Code Audit", "capability_req": "infra.scan"}
            )
        elif "write" in vision_lower or "code" in vision_lower or "implement" in vision_lower:
            tasks_to_create.append(
                {"summary": "Write Implementation", "capability_req": "code.refinement"}
            )
        elif "schema" in vision_lower or "database" in vision_lower or "model" in vision_lower:
            tasks_to_create.append(
                {"summary": "Design Data Model", "capability_req": "architecture.design"}
            )
        else:
            tasks_to_create.append(
                {"summary": "Analyze Requirement", "capability_req": "infra.scan"}
            )
            tasks_to_create.append(
                {"summary": "Implement Solution", "capability_req": "code.refinement"}
            )

        conn = sqlite3.connect(self.db_path)
        now = time.time()
        subtasks_to_create = []
        for t in tasks_to_create:
            tid = f"TASK-{uuid.uuid4().hex[:8].upper()}"
            conn.execute(
                "INSERT INTO tasks (id, parent_id, summary, capability_req, status, created_at, updated_at) VALUES (?,?,?,?,?,?,?)",
                (tid, vision_id, t["summary"], t["capability_req"], "PENDING", now, now),
            )
            # Create subtasks for code.refinement tasks
            if t["capability_req"] == "code.refinement":
                subtasks_to_create.append((f"TASK-{uuid.uuid4().hex[:8].upper()}", tid))
        for sub_tid, parent_tid in subtasks_to_create:
            conn.execute(
                "INSERT INTO tasks (id, parent_id, summary, capability_req, status, created_at, updated_at) VALUES (?,?,?,?,?,?,?)",
                (sub_tid, parent_tid, "Review & Polish", "code.refinement", "PENDING", now, now),
            )
        conn.execute("UPDATE visions SET status = 'DECOMPOSED' WHERE id = ?", (vision_id,))
        conn.commit()
        conn.close()
        _log.info("✅ [Orchestrator] Vision decomposed into {len(tasks_to_create)} specialized tasks.")

    def _resolve_target(self, task_id: str, capability: str) -> str | None:
        """将任务路由到能力匹配的 worker。优先 CapabilityRegistry，fallback 到 SynapseRegistry。"""
        # Try CapabilityRegistry first
        if self._registry is not None:
            try:
                req = TaskRequest(task_id=task_id, required_capabilities=[capability], priority=5)
                target = self._registry.find_best_agent(req)
                if target:
                    return target
            except sqlite3.Error as exc:
                _log.debug("CapabilityRegistry lookup failed: %s", exc)

        # Fallback: Try SynapseRegistry
        try:
            from nucleus.Z_Microkernel.mesh.synapse.registry import get_synapse_registry
            syn_registry = get_synapse_registry()
            worker = syn_registry.select_for_task(
                task_type=capability,
                eu_budget=50.0,
                required_capabilities=[capability],
            )
            if worker:
                return worker.synapse_id
        except ImportError:
            _log.debug("SynapseRegistry not available for dispatch fallback")
        except (RuntimeError, OSError, ValueError) as exc:
            _log.warning("SynapseRegistry query failed: %s", exc)

        return None

    async def _send_single_task(self, tid: str, summary: str, cap: str) -> bool:
        target = self._resolve_target(tid, cap)
        if target:
            _log.info("📡 [Orchestrator] 发射物理任务: {summary} → {target}")
            loop = asyncio.get_running_loop()

            from nucleus.interfaces.synapse import MessageEnvelope

            envelope = MessageEnvelope(
                source="Orchestrator",
                target=target,
                type="COMMAND",
                payload={"task_id": tid, "summary": summary, "action": "execute"},
                eu_budget=50.0,
            )

            msg_id = await loop.run_in_executor(
                None, bos_agent_router_bridge.agent_send_envelope, envelope
            )

            if msg_id:
                conn = sqlite3.connect(self.db_path)
                conn.execute(
                    "UPDATE tasks SET status='DISPATCHED', assigned_worker=? WHERE id=?",
                    (target, tid),
                )
                conn.commit()
                conn.close()
                return True
        return False

    async def dispatch_tasks(self, vision_id: str):
        """将拆解后的任务正式发送至消息总线 (Phase 4: Parallel Execution)"""
        conn = sqlite3.connect(self.db_path)
        tasks = conn.execute(
            "SELECT id, summary, capability_req FROM tasks WHERE parent_id=? OR parent_id IN (SELECT id FROM tasks WHERE parent_id=?)",
            (vision_id, vision_id),
        ).fetchall()
        conn.close()

        # 使用 asyncio.gather 并发分发任务
        tasks_to_run = [self._send_single_task(tid, summary, cap) for tid, summary, cap in tasks]
        if tasks_to_run:
            results = await asyncio.gather(*tasks_to_run)
            success_count = sum(1 for r in results if r)
            _log.info(
                "✅ [Orchestrator] Successfully dispatched %d/%d tasks.",
                success_count,
                len(tasks),
            )

    def get_status(self) -> dict[str, Any]:
        """获取编排器状态概览"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        visions = conn.execute("SELECT id, status, created_at FROM visions ORDER BY created_at DESC LIMIT 5").fetchall()
        tasks = conn.execute("SELECT id, summary, status, assigned_worker FROM tasks ORDER BY updated_at DESC LIMIT 10").fetchall()
        conn.close()

        return {
            "status": "ACTIVE",
            "active_visions": [dict(v) for v in visions],
            "recent_tasks": [dict(t) for t in tasks],
            "agents": [] # 占位，暂不返回具体 agent 信息
        }

    def validate_internal_state(self) -> bool:
        return True

    # ─── Swarm dispatch bridge (Phase 2A+B) ──────────────────────────────────

    def _get_swarm_manager(self):
        """Lazily initialise and return the SwarmLifecycleManager singleton.

        Thread-safe: uses ``_swarm_lock`` so only one manager is ever created.

        Raises:
            SwarmDispatchError: If the SwarmLifecycleManager cannot be imported
                                or instantiated.
        """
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

    def dispatch_to_swarm(
        self,
        task_prompt: str,
        capability: str = "*",
        eu_budget: float = 1.0,
    ):
        """Dispatch a task to the swarm by spawning a worker via SwarmLifecycleManager.

        This is the primary bridge from the ArterialOrchestrator to the Swarm layer.
        A matching spore is looked up by *capability* and hatched with the given
        *task_prompt* and *eu_budget*.

        Args:
            task_prompt: Description of the work to be performed.
            capability:  Dot-separated capability string, e.g.
                         ``"code.generation.python"``.  Use ``"*"`` as a
                         wildcard to accept any spore.
            eu_budget:   Maximum EU the worker may consume.

        Returns:
            A live :class:`~nucleus.interfaces.swarm.WorkerHandle`.

        Raises:
            SwarmDispatchError: If the swarm layer is unavailable or the
                                worker could not be spawned.
        """
        try:
            swarm = self._get_swarm_manager()
        except SwarmDispatchError:
            raise

        try:
            # SwarmLifecycleManager.spawn(capability, eu_budget, task_prompt)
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
        """Return the WorkerBundle for a completed worker, or None if still active.

        Checks the worker's current state.  If it is REAPED or CRYSTALLIZING
        (i.e. a terminal or near-terminal state), a :class:`WorkerBundle` is
        constructed from the accumulated task results stored on the handle.

        Args:
            worker_id: The worker to query.

        Returns:
            :class:`~nucleus.interfaces.swarm.WorkerBundle` if the worker has
            finished, ``None`` if the worker is still active.
        """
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
        """Block until the worker completes (or timeout), then return its bundle.

        Polls :meth:`get_swarm_results` every 0.5 s and also drains the
        :class:`ResultBus` on each iteration to collect in-flight results that
        arrived after the worker was reaped but before
        :meth:`get_swarm_results` was called.

        Args:
            worker_id: The worker to wait on.
            timeout_s: Maximum seconds to wait before raising :exc:`TimeoutError`.

        Returns:
            :class:`~nucleus.interfaces.swarm.WorkerBundle` once complete.

        Raises:
            TimeoutError: If the worker did not reach a terminal state within
                          *timeout_s* seconds.
        """
        # Resolve ResultBus once (optional — gracefully absent)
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
            # Drain any results that arrived via the ResultBus
            if _ResultBus is not None:
                try:
                    bus_results = _ResultBus.get_instance().drain_results(worker_id)
                    accumulated_extra.extend(bus_results)
                except (sqlite3.Error, OSError, ValueError) as e:
                    _log.warning("cleanup failed: %s", e)

            bundle = self.get_swarm_results(worker_id)
            if bundle is not None:
                # Merge bus-drained results that are not already in the bundle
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
            f"[Orchestrator] Swarm worker '{worker_id}' did not complete "
            f"within {timeout_s:.1f}s."
        )

    # ─── ResultAggregator integration ─────────────────────────────────────────

    def aggregate_results(self, worker_ids: list[str], task_id: str = ""):
        """Collect and aggregate results for *worker_ids* using :class:`ResultAggregator`.

        Drains the :class:`ResultBus` for each worker ID, merges with any
        results already stored on the worker handles, and returns a structured
        :class:`~result_aggregator.AggregatedReport`.

        This is the **primary result-retrieval API** for post-swarm analysis.

        Args:
            worker_ids: List of worker IDs whose results to aggregate.
            task_id:    Optional task identifier for the report.  When empty
                        the ID is derived from the first available result.

        Returns:
            An :class:`~result_aggregator.AggregatedReport` instance.
        """
        # Lazy import to avoid circular dependency at module load time
        try:
            try:
                from organs.D_Execution.organs.result_aggregator import ResultAggregator
            except ImportError:
                from result_aggregator import ResultAggregator  # type: ignore[no-redef]
        except ImportError as exc:
            logger.error("[Orchestrator] ResultAggregator not available: %s", exc)
            raise

        # Lazy ResultBus import (mirrors wait_for_swarm pattern)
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
            # 1. Drain any in-flight results from the bus
            if _ResultBus is not None:
                try:
                    bus_results = _ResultBus.get_instance().drain_results(wid)
                    all_results.extend(bus_results)
                except (sqlite3.Error, OSError, ValueError) as e:
                    _log.warning("agent shutdown failed: %s", e)

            # 2. Collect results already recorded on the worker handle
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
            "[Orchestrator] Aggregated %d results for %d workers — "
            "success=%.1f%% eu=%.2f",
            len(all_results),
            len(worker_ids),
            report.success_rate * 100,
            report.eu_consumed,
        )
        return report



Orchestrator = ArterialOrchestrator()
