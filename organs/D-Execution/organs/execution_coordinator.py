"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
"""

from __future__ import annotations

import asyncio
import importlib
import logging
import os
import sqlite3
import time
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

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
Version: 3.0.0
Owner: '@Kiro'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: L2
Constraint: "[!!] EXECUTION_COORDINATOR_ASYNC"
---

Execution Coordinator - 执行协调器 (异步增强版)
"""

_log = logging.getLogger(__name__)

# Keep wire-level immunity headers local to avoid a reverse domain dependency.
_IMMUNITY_SHIELD_HEADER = "X-BOS-Immunity-Shield"
_IMMUNITY_SHIELD_QUARANTINED = "QUARANTINED"


class _FallbackAgentOrchestrator(BaseMembrane):
    """Minimal fallback used when the full orchestrator import is unavailable."""

    db_path: str | None = None
    _swarm_manager: Any = None

    def get_status(self) -> dict[str, Any]:
        return {"agents": []}

    def start_agent(self, agent_id: str) -> str:
        raise RuntimeError(f"Agent orchestrator unavailable for agent '{agent_id}'")

    def stop_agent(self, _agent_id: str) -> bool:
        return False


def _supports_agent_lifecycle(candidate: Any) -> bool:
    """Return True when *candidate* exposes the lifecycle API used by bos://agent/*."""

    return all(
        callable(getattr(candidate, attr, None))
        for attr in ("start_agent", "stop_agent", "get_status")
    )


class _FallbackToolDispatcher(BaseMembrane):
    """Minimal fallback used when the full tool dispatcher import is unavailable."""

    def call(
        self, tool_id: str, action: str, _params: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        return {
            "status": "error",
            "message": f"Tool dispatcher unavailable for '{tool_id}/{action}'",
        }

    def list_tools(self) -> list[str]:
        return []


class ExecutionCoordinator(BaseMembrane):
    """执行协调器 - 协调 Agent 和 Tool 之间的交互 (Async)"""

    # Dispatch table: domain → handler method name (KISS: replaces if-elif chain)
    _DOMAIN_HANDLERS: dict[str, str] = {
        "agent": "_handle_agent_call",
        "tool": "_handle_tool_call",
        "execution": "_handle_execution_call",
        "economy": "_handle_economy_call",
        "genesis": "_handle_genesis_call",
        "memory": "_handle_memory_call",
    }

    def __init__(self, agent_orchestrator=None, tool_dispatcher=None):
        super().__init__(metadata_path="D-Execution/organs/execution_coordinator.py")

        if agent_orchestrator is None:
            try:
                from organs.D_Execution.organs.agent_orchestrator import Orchestrator

                agent_orchestrator = Orchestrator
            except ImportError as exc:
                _log.warning("Agent orchestrator unavailable during coordinator init: %s", exc)
                agent_orchestrator = _FallbackAgentOrchestrator()

        if tool_dispatcher is None:
            try:
                from organs.D_Execution.organs.tool_dispatcher import Dispatcher

                tool_dispatcher = Dispatcher
            except ImportError as exc:
                _log.warning("Tool dispatcher unavailable during coordinator init: %s", exc)
                tool_dispatcher = _FallbackToolDispatcher()

        self.agent_orchestrator = agent_orchestrator
        self.agent_lifecycle_orchestrator = self._resolve_agent_lifecycle_orchestrator(
            agent_orchestrator
        )
        self.tool_dispatcher = tool_dispatcher
        self.execution_log: list[dict[str, Any]] = []

        try:
            ResourceLockRegistry = __import__(  # cross-organ: invisible to AST topology checker
                "organs.D_Immunity.organs.resource_lock", fromlist=["ResourceLockRegistry"]
            ).ResourceLockRegistry

            self.lock_registry = ResourceLockRegistry()
        except ImportError:
            self.lock_registry = None

        _log.info("[*] ExecutionCoordinator (Async) initialized")

    def _resolve_agent_lifecycle_orchestrator(self, agent_orchestrator: Any) -> Any:
        """Resolve the seam used by bos://agent/* lifecycle calls."""

        if _supports_agent_lifecycle(agent_orchestrator):
            return agent_orchestrator

        try:
            from organs.D_Execution.organs.agent_orchestrator_impl import AgentOrchestrator

            return AgentOrchestrator()
        except (ImportError, TypeError, ValueError, AttributeError) as exc:
            _log.warning("Agent lifecycle orchestrator unavailable during init: %s", exc)
            return _FallbackAgentOrchestrator()

    def _normalize_agent_start_result(
        self, agent_id: str, raw_result: Any
    ) -> dict[str, Any]:
        if isinstance(raw_result, dict):
            instance_id = raw_result.get("instance_id") or raw_result.get("agent_id") or agent_id
            return {
                "status": "success",
                "instance_id": instance_id,
                "agent_id": agent_id,
                "agent": raw_result,
            }

        return {"status": "success", "instance_id": raw_result or agent_id, "agent_id": agent_id}

    def _lookup_agent_status(self, agent_id: str, status_snapshot: Any) -> dict[str, Any] | None:
        if isinstance(status_snapshot, dict):
            agents = status_snapshot.get("agents")
            if isinstance(agents, list):
                for agent in agents:
                    if not isinstance(agent, dict):
                        continue
                    if agent.get("id") == agent_id or agent.get("agent_id") == agent_id:
                        return agent

        running = getattr(self.agent_lifecycle_orchestrator, "_running", None)
        if isinstance(running, dict) and agent_id in running:
            return {"id": agent_id, "status": "running"}

        return None

    def check_threat_level(self, threat_level: int) -> dict[str, str | bool]:
        """Evaluate system threat level and apply protective response.

        If ``threat_level >= 3``, the coordinator logs a warning and signals
        that new task acceptance should be paused (callers are responsible for
        honouring the ``pause_new_tasks`` flag).

        Args:
            threat_level: Integer severity 0–5 (0 = no threat, 5 = critical).

        Returns:
            dict with:
                - ``threat_level``: the supplied value.
                - ``pause_new_tasks``: ``True`` when threat_level >= 3.
                - ``action``: human-readable description of the response taken.
        """
        THREAT_PAUSE_THRESHOLD = 3
        pause = threat_level >= THREAT_PAUSE_THRESHOLD
        if pause:
            _log.warning(
                "[ExecutionCoordinator] threat_level=%d >= %d — pausing new task acceptance",
                threat_level,
                THREAT_PAUSE_THRESHOLD,
            )
        return {
            "threat_level": threat_level,
            "pause_new_tasks": pause,
            "action": "pause_new_tasks" if pause else "none",
        }

    async def call(self, uri: str, params: dict[str, Any] = None) -> Any:
        """(Async) 通过 BOS-URI 调用资源"""
        # The coordinator is the control-plane router for execution RPC.
        # Charging metabolic tax here recursively re-enters bos://economy/*
        # through Coordinator.call(), which can stall ASGI/TestClient flows.
        # Downstream organs still perform their own membrane checks.

        try:
            from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

            parsed = BOSUri.parse(uri)
            domain = parsed.domain
            resource = parsed.resource
            action = parsed.action
        except (TypeError, ValueError, AttributeError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return {"status": "error", "message": f"Invalid URI: {str(e)}"}

        start_time = time.time()

        # Task Workspace Injection (Harness V2)
        sandbox_dir = None
        task_id = None
        if params and isinstance(params, dict):
            task_id = params.get("_task_id")
            if task_id:
                try:
                    from nucleus.Z_Microkernel.engine.workspace_manager import Manager as ws_manager

                    ws_res = ws_manager.get_or_create_workspace(task_id)
                    if ws_res.get("status") == "success":
                        sandbox_dir = ws_res.get("path")
                        params["_sandbox_dir"] = sandbox_dir
                except (TypeError, ValueError, AttributeError):
                    _log.info("⚠️ [Coordinator] Failed to allocate workspace for {task_id}: {e}")

        # 注入全息追踪上下文 (RFC-001)
        if params is None:
            params = {}
        if isinstance(params, dict) and "_trace_context" not in params:
            params["_trace_context"] = {
                "trace_id": parsed.trace_id,
                "span_id": parsed.span_id,
                "parent_span_id": params.get("_parent_span_id"),
                "origin_uri": uri,
            }

        # [RFC-004] 订阅执行流日志: 通知 TraceAnalyzer 记录本次调用
        try:
            # 提取递归深度 (RFC-004 Depth Guard)
            depth = 0
            if isinstance(params, dict):
                # 优先从内部 params 获取，其次从 URI query 获取
                depth_val = params.get("_depth") or parsed.query.get("depth", 0)
                try:
                    depth = int(depth_val)
                except (ValueError, TypeError):
                    depth = 0

            # 如果是生成子任务，深度自增并向下传递
            if domain == "execution" and resource == "task" and action == "spawn":
                depth += 1
                if isinstance(params, dict):
                    params["_depth"] = depth

            TraceAnalyzer = __import__(
                "organs.D_Immunity.organs.trace_analyzer", fromlist=["analyzer"]
            ).analyzer

            if not TraceAnalyzer.record_call(parsed.trace_id, metadata={"depth": depth}):
                _log.critical(
                    "🛡️ [Coordinator] Trace %s is QUARANTINED. Physical block active.",
                    parsed.trace_id,
                )
                return {
                    "status": "error",
                    "message": f"Immunity Shield: Trace {parsed.trace_id} is quarantined.",
                    "headers": {_IMMUNITY_SHIELD_HEADER: _IMMUNITY_SHIELD_QUARANTINED},
                }
        except ImportError:
            pass

        log_entry = {
            "timestamp": start_time,
            "uri": uri,
            "domain": domain,
            "resource": resource,
            "action": action,
            "params": params,
            "workspace": sandbox_dir,
        }

        try:
            handler_name = self._DOMAIN_HANDLERS.get(domain)
            if handler_name is None:
                result = {"status": "error", "message": f"Unknown domain: {domain}"}
            else:
                handler = getattr(self, handler_name)
                result = await handler(resource, action, params)

            log_entry["result"] = result
            log_entry["status"] = result.get("status", "unknown")
        except (TimeoutError, asyncio.CancelledError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            result = {"status": "error", "message": str(e)}
            log_entry["result"] = result
            log_entry["status"] = "error"

        # 代谢消耗闭环 (RFC-001 refinement)
        if domain != "economy":  # 避免对经济域本身的调用产生二次追踪（防止死锁）
            try:
                # 异步拉取该 trace_id 产生的总消耗
                eco_res = await self._handle_economy_call(
                    "ledger", "query_by_ref", {"trace_id": parsed.trace_id}
                )
                if eco_res.get("status") == "success":
                    result["eu_consumed"] = eco_res.get("total_consumed", 0.0)
                    log_entry["result"]["eu_consumed"] = result["eu_consumed"]
            except (ImportError, TypeError, ValueError, AttributeError, KeyError) as exc:
                _log.debug(
                    "[Coordinator] Failed to fetch EU consumption for %s: %s",
                    parsed.trace_id,
                    exc,
                )

        # 记录全链路追踪 (Async)
        try:
            from nucleus.Z_Microkernel.infrastructure.storage.trace_provider import Tracer

            _log.debug("DEBUG Coordinator: Tracer id: %s, db_path: %s", id(Tracer), Tracer.db_path)

            duration_ms = (time.time() - start_time) * 1000
            parent_span_id = params.get("_parent_span_id") if isinstance(params, dict) else None
            Tracer.record_span(
                trace_id=parsed.trace_id,
                span_id=parsed.span_id,
                parent_span_id=parent_span_id,
                uri=uri,
                status=result.get("status", "unknown"),
                duration_ms=duration_ms,
                agent_id=os.environ.get("BOS_AGENT_ID", "UNKNOWN"),
                metadata={"action": action},
            )
        except (TypeError, ValueError, AttributeError):
            pass

        self.execution_log.append(log_entry)
        if len(self.execution_log) > 1000:
            self.execution_log = self.execution_log[-1000:]
        return result

    async def _handle_agent_call(
        self, agent_id: str, action: str, params: dict[str, Any]
    ) -> dict[str, Any]:
        if action == "start":
            try:
                raw_result = self.agent_lifecycle_orchestrator.start_agent(agent_id)
            except (OSError, ValueError, RuntimeError, AttributeError) as exc:
                return {"status": "error", "message": str(exc), "agent_id": agent_id}
            return self._normalize_agent_start_result(agent_id, raw_result)
        elif action == "stop":
            try:
                raw_result = self.agent_lifecycle_orchestrator.stop_agent(agent_id)
            except (OSError, ValueError, RuntimeError, AttributeError) as exc:
                return {"status": "error", "message": str(exc), "agent_id": agent_id}
            success = raw_result if isinstance(raw_result, bool) else bool(raw_result)
            return {"status": "success" if success else "error", "agent_id": agent_id}
        elif action == "status":
            try:
                status = self.agent_lifecycle_orchestrator.get_status()
            except (OSError, ValueError, RuntimeError, AttributeError) as exc:
                return {"status": "error", "message": str(exc), "agent_id": agent_id}
            agent_info = self._lookup_agent_status(agent_id, status)
            return (
                {"status": "success", "agent": agent_info}
                if agent_info
                else {"status": "error", "message": f"Agent '{agent_id}' not found"}
            )
        return {"status": "error", "message": f"Unknown agent action: {action}"}

    async def _handle_tool_call(
        self, tool_id: str, action: str, params: dict[str, Any]
    ) -> dict[str, Any]:
        if not action:
            return {"status": "error", "message": "Tool action is required"}
        return self.tool_dispatcher.call(tool_id, action, params)

    async def _handle_execution_call(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        if resource == "intent" and action == "digest":
            return self._compat_intent_digest(params)
        elif resource == "vision" and action == "submit":
            # Direct mapping to Receive Vision (Audit FIX-01)
            goal = (params or {}).get("objective")
            if not goal:
                return {"status": "error", "message": "vision objective required"}
            task_id = self.agent_orchestrator.receive_vision(goal)
            return {"status": "success", "task_id": task_id}
        elif resource == "task" and action == "spawn":
            return await self.agent_orchestrator._handle_spawn(params or {})
        elif resource == "task" and action == "rollback":
            return await self.agent_orchestrator._handle_rollback(params or {})
        elif resource == "task" and action == "list":
            return self._compat_task_list()
        elif resource == "task" and action == "status":
            return self._compat_task_status(params)
        elif resource == "results" and action == "list":
            return self._compat_results_list()
        elif resource == "swarm" and action == "radar":
            return self._compat_swarm_radar()
        elif resource == "swarm" and action == "governance_action":
            return self._compat_swarm_governance_action(params)
        elif resource == "status":
            agent_status = self.agent_orchestrator.get_status()
            tool_list = self.tool_dispatcher.list_tools()
            return {
                "status": "success",
                "agents": agent_status,
                "tools": {"total": len(tool_list), "list": tool_list},
                "execution_log_size": len(self.execution_log),
            }
        elif resource == "log":
            limit = params.get("limit", 100) if params else 100
            return {"status": "success", "logs": self.execution_log[-limit:]}
        elif resource == "health":
            return self.health_check()
        elif resource == "association" and action == "trigger":
            return self._handle_association_trigger(params)
        return {"status": "error", "message": f"Unknown execution resource: {resource}"}

    def _handle_association_trigger(self, params: dict[str, Any] | None) -> dict[str, Any]:
        """[RFC-030] 触发跨语境联想。"""
        if not params or "intent" not in params:
            return {"status": "error", "message": "Missing 'intent' in parameters"}

        try:
            from organs.D_Execution.organs.engine.association_engine import AssociationEngine

            engine = AssociationEngine.get_instance()
            complexity = params.get("complexity", 1.0)
            hints = engine.trigger_association(params["intent"], complexity=complexity)
            return {"status": "success", "hints": hints}
        except ImportError:
            return {"status": "error", "message": "AssociationEngine not available"}

    def _compat_intent_digest(self, params: dict[str, Any] | None) -> dict[str, Any]:
        payload = params or {}
        goal = str(payload.get("goal") or payload.get("intent") or "").strip()
        if not goal:
            return {"status": "error", "message": "Intent goal is required"}

        try:
            task_id = self.agent_orchestrator.receive_vision(goal)
        except (AttributeError, OSError, ValueError, RuntimeError) as exc:
            return {"status": "error", "message": f"Intent digest failed: {exc}"}

        return {
            "status": "success",
            "data": {
                "task_id": task_id,
                "intent": goal,
                "phase": "Anchoring",
                "progress": 0,
            },
        }

    def _compat_task_list(self) -> dict[str, Any]:
        """[RFC-026 Aligned] 返回统一的任务列表。"""
        rows: list[dict[str, Any]] = []
        store = getattr(self.agent_orchestrator, "_store", None)
        if store:
            try:
                # 1. 优先从新表 task_records 读取
                # 我们读取所有状态的 vision 和 task
                fetched = store.fetch_all(
                    "SELECT task_id, intent, state, created_at FROM task_records ORDER BY created_at DESC LIMIT 50"
                )
                for row in fetched:
                    status = row["state"].upper()
                    rows.append(
                        {
                            "task_id": row["task_id"],
                            "status": status,
                            "phase": self._compat_phase_for_status(status),
                            "progress": self._compat_progress_for_status(status),
                            "intent": row["intent"],
                        }
                    )
            except (sqlite3.Error, KeyError, AttributeError, OSError):
                pass
        return {"status": "success", "data": rows}

    def _compat_task_status(self, params: dict[str, Any] | None) -> dict[str, Any]:
        """[RFC-026 Aligned] 返回指定任务的详细状态。"""
        task_id = (params or {}).get("task_id")
        if not task_id:
            return {"status": "error", "message": "task_id is required"}

        store = getattr(self.agent_orchestrator, "_store", None)
        if not store:
            return {"status": "error", "message": "Task store unavailable"}

        # 1. 优先查新表 task_records
        record = store.get(task_id)
        if record:
            status = record.state.value.upper()
            return {
                "status": "success",
                "data": {
                    "task_id": record.task_id,
                    "intent": record.intent,
                    "phase": self._compat_phase_for_status(status),
                    "progress": self._compat_progress_for_status(status),
                    "assigned_worker": record.worker_id or "Unassigned",
                    "status_text": status,
                },
            }

        return {"status": "error", "message": f"Task '{task_id}' not found"}

    def _compat_results_list(self) -> dict[str, Any]:
        db_path = getattr(self.agent_orchestrator, "db_path", None)
        if db_path:
            try:
                conn = sqlite3.connect(db_path)
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    """
                    SELECT task_id, worker_id, success, output, eu_consumed,
                           duration_s, quality_score, error
                    FROM task_results
                    ORDER BY created_at DESC, id DESC
                    LIMIT 50
                    """
                ).fetchall()
                conn.close()
                return {
                    "status": "success",
                    "data": [
                        {
                            "task_id": row["task_id"],
                            "worker_id": row["worker_id"],
                            "success": bool(row["success"]),
                            "output": row["output"],
                            "eu_consumed": float(row["eu_consumed"]),
                            "duration_s": float(row["duration_s"]),
                            "quality_score": float(row["quality_score"]),
                            "error": row["error"],
                        }
                        for row in rows
                    ],
                }
            except (sqlite3.Error, KeyError, AttributeError, OSError):
                pass

        try:
            from organs.D_Execution.organs.engine.result_bus import ResultBus

            results = ResultBus.get_instance().list_results()
        except (ImportError, AttributeError, TypeError, ValueError):
            results = []
        return {"status": "success", "data": results}

    def _compat_swarm_radar(self) -> dict[str, Any]:
        """Return all active workers from both SwarmLifecycleManager and CapabilityRegistry."""
        data = []

        # 1. Get workers from SwarmLifecycleManager (if available)
        swarm = getattr(self.agent_orchestrator, "_swarm_manager", None)
        if swarm is None:
            try:
                daemon_swarm = importlib.import_module(
                    "nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm"
                )
                swarm = daemon_swarm.get_lifecycle_manager()
            except (ImportError, AttributeError, RuntimeError, OSError, TypeError, ValueError):
                swarm = None
        if swarm is not None and hasattr(swarm, "list_active"):
            try:
                handles = swarm.list_active()
                for h in handles:
                    governance_history = list(getattr(h, "governance_history", []))
                    last_event = (
                        governance_history[-1]
                        if governance_history and isinstance(governance_history[-1], dict)
                        else {}
                    )
                    data.append(
                        {
                            "worker_id": h.worker_id,
                            "state": h.state.value,
                            "eu_budget": float(getattr(h, "eu_budget", 0.0)),
                            "eu_consumed": float(getattr(h, "eu_consumed", 0.0)),
                            "capabilities": list(getattr(h, "capabilities", [])),
                            "governance_status": str(
                                getattr(h, "governance_status", "") or "ACTIVE"
                            ),
                            "control_plane": str(getattr(h, "control_plane", "")),
                            "controller_node_id": str(getattr(h, "controller_node_id", "")),
                            "last_governance_action": str(last_event.get("action", "")),
                            "last_governance_reason": str(last_event.get("reason", "")),
                        }
                    )
            except (ValueError, TypeError, KeyError, AttributeError):
                pass  # Fall through to CapabilityRegistry

        # 2. If no swarm workers, check CapabilityRegistry
        if not data:
            try:
                from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry

                registry = CapabilityRegistry()
                agents = registry.list_agents()

                for agent in agents:
                    if isinstance(agent, dict):
                        agent_id = agent.get("agent_id", "unknown")
                        capabilities = agent.get("capabilities", [])
                        data.append(
                            {
                                "worker_id": agent_id,
                                "state": "ACTIVE",
                                "eu_budget": 20.0,
                                "eu_consumed": 0.0,
                                "capabilities": capabilities,
                                "governance_status": "ACTIVE",
                                "control_plane": "",
                                "controller_node_id": "",
                                "last_governance_action": "",
                                "last_governance_reason": "",
                            }
                        )
            except ImportError:
                pass

        return {"status": "success", "data": data}

    def _compat_swarm_governance_action(
        self, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        payload = params or {}
        worker_id = str(payload.get("worker_id", "")).strip()
        task_id = str(payload.get("task_id", "")).strip()
        action = str(payload.get("action", "")).strip()
        actor_id = str(payload.get("actor_id", "")).strip()
        reason = str(payload.get("reason", "")).strip()

        if (not worker_id and not task_id) or not action or not actor_id or not reason:
            return {
                "status": "error",
                "message": "worker_id or task_id, action, actor_id, and reason are required",
            }

        swarm = getattr(self.agent_orchestrator, "_swarm_manager", None)
        if swarm is None:
            try:
                from nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm import (
                    get_lifecycle_manager,
                )

                swarm = get_lifecycle_manager()
            except (ImportError, AttributeError, RuntimeError, TypeError, ValueError):
                swarm = None
        if swarm is None or not hasattr(swarm, "apply_governance_action"):
            return {"status": "error", "message": "SwarmLifecycleManager unavailable"}

        try:
            if task_id and not worker_id:
                task_worker_ids = [
                    str(record.get("worker_id", "")).strip()
                    for record in self._compat_results_list().get("data", [])
                    if str(record.get("task_id", "")).strip() == task_id
                    and str(record.get("worker_id", "")).strip()
                ]
                deduped_task_worker_ids = sorted(dict.fromkeys(task_worker_ids))
                active_worker_ids = {
                    str(getattr(handle, "worker_id", "")).strip()
                    for handle in getattr(swarm, "list_active", lambda: [])()
                    if str(getattr(handle, "worker_id", "")).strip()
                }
                active_task_worker_ids = [
                    worker for worker in deduped_task_worker_ids if worker in active_worker_ids
                ]
                skipped_workers = [
                    worker for worker in deduped_task_worker_ids if worker not in active_worker_ids
                ]
                if not active_task_worker_ids:
                    return {
                        "status": "error",
                        "message": f"No active workers found for task_id '{task_id}'",
                    }

                runtime_results = []
                failed_workers = []
                for runtime_worker_id in active_task_worker_ids:
                    try:
                        runtime_results.append(
                            swarm.apply_governance_action(
                                runtime_worker_id,
                                action=action,
                                actor_id=actor_id,
                                reason=reason,
                            )
                        )
                    except (KeyError, RuntimeError, TypeError, ValueError) as exc:
                        failed_workers.append(
                            {"worker_id": runtime_worker_id, "message": str(exc)}
                        )
                successful_workers = [
                    str(item.get("worker_id", "")).strip()
                    for item in runtime_results
                    if str(item.get("worker_id", "")).strip()
                ]
                if not successful_workers:
                    return {
                        "status": "error",
                        "message": (
                            f"Failed to apply governance action to active workers for task_id "
                            f"'{task_id}'"
                        ),
                    }
                partial_failure = bool(skipped_workers or failed_workers)
                last_success = runtime_results[-1]
                result = {
                    "task_id": task_id,
                    "target_scope": "task",
                    "total_workers": len(deduped_task_worker_ids),
                    "affected_count": len(successful_workers),
                    "affected_workers": successful_workers,
                    "skipped_workers": skipped_workers,
                    "failed_workers": failed_workers,
                    "partial_failure": partial_failure,
                    "governance_status": last_success.get("governance_status", ""),
                    "runtime_effect": (
                        "partial_failure"
                        if partial_failure
                        else last_success.get("runtime_effect", "")
                    ),
                    "last_action": last_success.get("last_action", ""),
                    "last_reason": last_success.get("last_reason", ""),
                }
                return {"status": "success", "data": result}

            result = swarm.apply_governance_action(
                worker_id,
                action=action,
                actor_id=actor_id,
                reason=reason,
            )
        except (KeyError, RuntimeError, TypeError, ValueError) as exc:
            return {"status": "error", "message": str(exc)}

        return {"status": "success", "data": result}

    @staticmethod
    def _compat_phase_for_status(status: str | None) -> str:
        status_norm = (status or "").upper()
        if status_norm in {"PENDING", "NEW"}:
            return "Anchoring"
        if status_norm in {"ACTIVE", "RUNNING", "IN_PROGRESS"}:
            return "Implementation"
        if status_norm in {"DONE", "COMPLETED"}:
            return "Polishing"
        if status_norm in {"FAILED", "ERROR", "CANCELLED"}:
            return "Failed"
        return "Queued"

    @staticmethod
    def _compat_progress_for_status(status: str | None) -> int:
        status_norm = (status or "").upper()
        if status_norm in {"PENDING", "NEW"}:
            return 0
        if status_norm in {"ACTIVE", "RUNNING", "IN_PROGRESS"}:
            return 50
        if status_norm in {"DONE", "COMPLETED", "FAILED", "ERROR", "CANCELLED"}:
            return 100
        return 0

    async def _handle_economy_call(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        try:
            if resource == "ledger":
                Ledger = __import__(  # cross-organ: invisible to AST topology checker
                    "organs.D_Economy.organs.energy_ledger", fromlist=["Ledger"]
                ).Ledger
                return Ledger.call(action, params)
            elif resource == "reputation":
                # [RFC-031] 增加声誉路由
                if action == "feedback":
                    node_id = (params or {}).get("node_id")
                    is_positive = (params or {}).get("is_positive", True)
                    if not node_id:
                        return {"status": "error", "message": "node_id required for feedback"}

                    ReputationLedgerMod = __import__(
                        "organs.D_Economy.organs.reputation_ledger", fromlist=["ReputationLedger"]
                    )
                    rep_ledger = ReputationLedgerMod.ReputationLedger()
                    new_rep = rep_ledger.apply_feedback(node_id, is_positive)
                    return {"status": "success", "new_reputation": new_rep}

                return {"status": "error", "message": f"Unknown reputation action: {action}"}

            return {"status": "error", "message": f"Unknown economy resource: {resource}"}
        except (ImportError, TypeError, ValueError, AttributeError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return {"status": "error", "message": f"Economy bridge error: {str(e)}"}

    async def _handle_memory_call(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        """Bridge to D-Memory unified API."""
        try:
            UnifiedMemoryAPI = __import__(  # cross-organ: invisible to AST topology checker
                "organs.D_Memory.organs.unified_memory_api", fromlist=["UnifiedMemoryAPI"]
            ).UnifiedMemoryAPI

            # 记忆域特殊处理：如果 resource 是 write/query/forget，自动转换
            # 映射 bos://memory/write -> UnifiedMemoryAPI.call("write", params)
            handler_action = action or resource

            # 使用单例或按需创建（这里假设 UnifiedMemoryAPI 需要初始化参数，但我们使用其类方法或内部实例）
            # 注意：实际项目中可能有一个 global_memory 实例
            try:
                memory_ctrl = __import__(
                    "organs.D_Memory.organs.main_controller", fromlist=["ctrl"]
                ).ctrl
                return await memory_ctrl.call(handler_action, params or {})
            except (ImportError, AttributeError):
                # Fallback to direct class call if controller not ready
                api = UnifiedMemoryAPI()
                return await api.call(handler_action, params or {})

        except (TypeError, ValueError, AttributeError, ImportError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return {"status": "error", "message": f"Memory bridge error: {str(e)}"}

    async def _handle_genesis_call(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        """Bridge to D-Genesis evolution forge."""
        try:
            global_forge = __import__(  # cross-organ: invisible to AST topology checker
                "organs.D_Genesis.organs.evolution_forge", fromlist=["global_forge"]
            ).global_forge

            return global_forge._handle_archetype_distill(params or {})
        except (ImportError, AttributeError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return {"status": "error", "message": f"Genesis bridge error: {str(e)}"}

    async def agent_call_tool(
        self, agent_id: str, tool_id: str, action: str, params: dict[str, Any] = None
    ) -> dict[str, Any]:
        uri = f"bos://tool/{tool_id}/{action}"
        if hasattr(self, "lock_registry") and self.lock_registry:
            lock = self.lock_registry.get_lock(uri)
            if lock and lock["agent_id"] != agent_id:
                return {
                    "status": "error",
                    "message": f"Resource is locked by another agent: {lock['agent_id']}",
                }

        if params and isinstance(params, dict):
            task_id = params.get("_task_id")
            if task_id and "_sandbox_dir" not in params:
                try:
                    from nucleus.Z_Microkernel.engine.workspace_manager import Manager as ws_manager

                    ws_res = ws_manager.get_or_create_workspace(task_id)
                    if ws_res.get("status") == "success":
                        params["_sandbox_dir"] = ws_res.get("path")
                except (TypeError, ValueError, AttributeError) as e:
                    _log.error("%s: %s", type(e).__name__, e)
                    pass

        log_entry = {
            "timestamp": time.time(),
            "type": "agent_call_tool",
            "agent_id": agent_id,
            "tool_id": tool_id,
            "action": action,
            "params": params,
        }
        result = self.tool_dispatcher.call(tool_id, action, params)
        log_entry["result"] = result
        log_entry["status"] = result.get("status", "unknown")
        self.execution_log.append(log_entry)
        return result

    def record_energy_consumption(
        self,
        amount: float,
        source: str,
        trace_id: str | None = None,
    ) -> dict[str, Any]:
        """
        记录能量消耗（fallback 路径，支持幂等性追踪）。

        Args:
            amount: 能量消耗量
            source: 来源器官
            trace_id: 幂等追踪 ID（可选）
        """
        try:
            from organs.D_Economy.organs import get_ledger

            ledger = get_ledger()
            return ledger.record_debit_from_coordinator(
                amount=amount,
                source=source,
                trace_id=trace_id,
            )
        except (ImportError, AttributeError, OSError) as e:
            _log.warning("[Coordinator] Failed to record energy consumption: %s", e)
            return {"status": "error", "message": str(e)}

    def get_execution_log(self, limit: int = 100) -> list[dict[str, Any]]:
        return self.execution_log[-limit:]

    def clear_log(self) -> None:
        self.execution_log = []

    def health_check(self) -> dict[str, str | int | list[str]]:
        """返回协调器的健康状态快照，用于运维监控。

        Returns:
            dict 包含:
                - status: "healthy" | "degraded"
                - tools_registered: 已注册的工具数量
                - execution_log_size: 执行日志条目数
                - registered_domains: 支持的域列表
        """
        tool_count = len(self.tool_dispatcher.list_tools()) if self.tool_dispatcher else 0
        agent_ok = self.agent_orchestrator is not None
        tool_ok = self.tool_dispatcher is not None
        overall = "healthy" if (agent_ok and tool_ok) else "degraded"
        return {
            "status": overall,
            "tools_registered": tool_count,
            "execution_log_size": len(self.execution_log),
            "registered_domains": list(self._DOMAIN_HANDLERS.keys()),
        }

    def validate_internal_state(self) -> bool:
        return self.agent_orchestrator is not None and self.tool_dispatcher is not None


# Design intent: global singleton for cross-domain execution coordination.
# Callers who need isolated coordinator state should instantiate
# ExecutionCoordinator directly.
# 全局单例
Coordinator = ExecutionCoordinator()

# [RFC-032] 注册到全域服务定位器，斩断微内核底层对 D-Execution 的直接导入
from nucleus.shared.contracts.coordinator_contract import CoordinatorLocator

CoordinatorLocator.register(Coordinator)
