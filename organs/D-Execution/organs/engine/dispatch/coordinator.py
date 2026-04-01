"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
Refactored ExecutionCoordinator following SOLID/OCP principles.

- SRP: Domain handling extracted to dedicated handler classes.
- OCP: New domains/resources handled by adding Command subclasses,
  not by modifying this class.
- DIP: Coordinator depends on DomainHandler Protocol, not concrete
  implementations.

Extracted from: organs/D-Execution/organs/execution_coordinator.py
"""

from __future__ import annotations

import asyncio
import logging
import os
import threading
import time
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# Try to get BOSUri from SporeGateway for architecture compliance
try:
    from nucleus.Z_Microkernel.gateways import get_spore_gateway

    _spore = get_spore_gateway()
    # Check if component is available before trying to get it
    if "bos_uri" in _spore.list_available():
        BOSUri = _spore.get_component("bos_uri")
    else:
        # Fallback to direct import
        from nucleus.Z_Spore.interfaces.bos_uri import BOSUri
except (ImportError, AttributeError, ValueError):
    # Final fallback
    from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

from .domain_router import DomainRouter
from .handlers import (
    AgentCallHandler,
    EconomyCallHandler,
    ExecutionCallHandler,
    GenesisCallHandler,
    MemoryCallHandler,
    ToolCallHandler,
)

_log = logging.getLogger(__name__)

_IMMUNITY_SHIELD_HEADER = "X-BOS-Immunity-Shield"
_IMMUNITY_SHIELD_QUARANTINED = "QUARANTINED"


def _supports_agent_lifecycle(candidate: Any) -> bool:
    return all(
        callable(getattr(candidate, attr, None))
        for attr in ("start_agent", "stop_agent", "get_status")
    )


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
    """执行协调器 - coordinates Agent and Tool interactions (Async).

    Refactored: domain logic extracted to handler classes. This class
    handles routing, cross-cutting concerns (tracing, EU tracking), and
    maintains backward compatibility.
    """

    def __init__(self, agent_orchestrator=None, tool_dispatcher=None):
        super().__init__(metadata_path="D-Execution/organs/execution_coordinator.py")

        # Resolve agent orchestrator with fallback
        if agent_orchestrator is None:
            try:
                from organs.D_Execution.organs.agent_orchestrator import Orchestrator
                agent_orchestrator = Orchestrator
            except ImportError as exc:
                _log.warning("Agent orchestrator unavailable during coordinator init: %s", exc)
                agent_orchestrator = _FallbackAgentOrchestrator()

        # Resolve tool dispatcher with fallback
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
        self._log_lock = threading.RLock()

        # Resolve lock registry (cross-organ)
        try:
            ResourceLockRegistry = __import__(
                "organs.D_Immunity.organs.resource_lock",
                fromlist=["ResourceLockRegistry"],
            ).ResourceLockRegistry
            self.lock_registry = ResourceLockRegistry()
        except ImportError:
            self.lock_registry = None

        # Initialize domain router and register handlers
        self._router = DomainRouter()
        self._setup_handlers(agent_orchestrator)
        self._DOMAIN_HANDLERS = self._router._handlers

        _log.info("[*] ExecutionCoordinator (Async) initialized")

    def _resolve_agent_lifecycle_orchestrator(self, agent_orchestrator: Any) -> Any:
        if _supports_agent_lifecycle(agent_orchestrator):
            return agent_orchestrator
        try:
            from organs.D_Execution.organs.agent_orchestrator_impl import AgentOrchestrator
            return AgentOrchestrator()
        except (ImportError, TypeError, ValueError, AttributeError) as exc:
            _log.warning("Agent lifecycle orchestrator unavailable during init: %s", exc)
            return _FallbackAgentOrchestrator()

    def _setup_handlers(self, agent_orchestrator: Any) -> None:
        """Register all domain handlers with the DomainRouter (OCP)."""
        # Agent handler
        self._router.register(
            "agent",
            AgentCallHandler(self.agent_lifecycle_orchestrator),
        )

        # Tool handler
        self._router.register(
            "tool",
            ToolCallHandler(self.tool_dispatcher),
        )

        # Execution handler (needs reference back to coordinator for compat methods)
        self._router.register(
            "execution",
            ExecutionCallHandler(
                agent_orchestrator,
                self.tool_dispatcher,
                self,  # Pass self for compat method access
            ),
        )

        # Economy handler
        self._router.register(
            "economy",
            EconomyCallHandler(),
        )

        # Genesis handler
        self._router.register(
            "genesis",
            GenesisCallHandler(),
        )

        # Memory handler
        self._router.register(
            "memory",
            MemoryCallHandler(),
        )

    def check_threat_level(self, threat_level: int) -> dict[str, str | bool]:
        """Evaluate system threat level and apply protective response."""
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

    async def call(self, uri: str, params: dict[str, Any] | None = None) -> Any:
        """(Async) Route a BOS-URI call to the appropriate domain handler."""
        try:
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
                    _log.info("⚠️ [Coordinator] Failed to allocate workspace for {task_id}")

        # Inject holographic trace context (RFC-001)
        if params is None:
            params = {}
        if isinstance(params, dict) and "_trace_context" not in params:
            params["_trace_context"] = {
                "trace_id": parsed.trace_id,
                "span_id": parsed.span_id,
                "parent_span_id": params.get("_parent_span_id"),
                "origin_uri": uri,
            }

        # RFC-004 Depth Guard: extract and increment recursion depth
        depth = 0
        if isinstance(params, dict):
            depth_val = params.get("_depth") or parsed.query.get("depth", 0)
            try:
                depth = int(depth_val)
            except (ValueError, TypeError):
                depth = 0
        if domain == "execution" and resource == "task" and action == "spawn":
            depth += 1
            if isinstance(params, dict):
                params["_depth"] = depth

        # RFC-004 Immunity Shield: quarantine check
        try:
            TraceAnalyzer = __import__(
                "organs.D_Immunity.organs.trace_analyzer",
                fromlist=["analyzer"],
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

        log_entry: dict[str, Any] = {
            "timestamp": start_time,
            "uri": uri,
            "domain": domain,
            "resource": resource,
            "action": action,
            "params": params,
            "workspace": sandbox_dir,
        }

        # Route to domain handler via DomainRouter (replaces if-elif chain)
        try:
            result = await self._router.route(domain, resource, action, params)
            log_entry["result"] = result
            log_entry["status"] = result.get("status", "unknown")
        except (TimeoutError, asyncio.CancelledError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            result = {"status": "error", "message": str(e)}
            log_entry["result"] = result
            log_entry["status"] = "error"

        # EU consumption tracking闭环 (skip economy domain to avoid deadlock)
        if domain != "economy":
            try:
                eco_res = await self._router.route(
                    "economy", "ledger", "query_by_ref",
                    {"trace_id": parsed.trace_id},
                )
                if eco_res.get("status") == "success":
                    result["eu_consumed"] = eco_res.get("total_consumed", 0.0)
                    log_entry["result"]["eu_consumed"] = result["eu_consumed"]
            except (ImportError, TypeError, ValueError, AttributeError, KeyError):
                _log.debug(
                    "[Coordinator] Failed to fetch EU consumption for %s",
                    parsed.trace_id,
                )

        # Full链路 tracing
        try:
            from nucleus.Z_Microkernel.infrastructure.storage.trace_provider import Tracer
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

    # --- Compatibility methods (called by ExecutionCallHandler) ---

    def _compat_phase_for_status(self, status: str | None) -> str:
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

    def _compat_progress_for_status(self, status: str | None) -> int:
        status_norm = (status or "").upper()
        if status_norm in {"PENDING", "NEW"}:
            return 0
        if status_norm in {"ACTIVE", "RUNNING", "IN_PROGRESS"}:
            return 50
        if status_norm in {"DONE", "COMPLETED", "FAILED", "ERROR", "CANCELLED"}:
            return 100
        return 0

    def _compat_task_list(self) -> dict[str, Any]:
        """[RFC-026 Aligned] Return unified task list."""
        import sqlite3
        rows: list[dict[str, Any]] = []
        store = getattr(self.agent_orchestrator, "_store", None)
        if store:
            try:
                fetched = store.fetch_all(
                    "SELECT task_id, intent, state, created_at FROM task_records "
                    "ORDER BY created_at DESC LIMIT 50"
                )
                for row in fetched:
                    status = row["state"].upper()
                    rows.append({
                        "task_id": row["task_id"],
                        "status": status,
                        "phase": self._compat_phase_for_status(status),
                        "progress": self._compat_progress_for_status(status),
                        "intent": row["intent"],
                    })
            except (sqlite3.Error, KeyError, AttributeError, OSError):
                pass
        return {"status": "success", "data": rows}

    def _compat_task_status(self, params: dict[str, Any] | None) -> dict[str, Any]:
        """[RFC-026 Aligned] Return detailed status for a specific task."""
        task_id = (params or {}).get("task_id")
        if not task_id:
            return {"status": "error", "message": "task_id is required"}
        store = getattr(self.agent_orchestrator, "_store", None)
        if not store:
            return {"status": "error", "message": "Task store unavailable"}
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
        """Return task results from the results table."""
        import sqlite3
        db_path = getattr(self.agent_orchestrator, "db_path", None)
        if db_path:
            try:
                conn = sqlite3.connect(db_path)
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    "SELECT task_id, worker_id, success, output, eu_consumed, "
                    "duration_s, quality_score, error FROM task_results "
                    "ORDER BY created_at DESC, id DESC LIMIT 50"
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
        """Return all active workers from SwarmLifecycleManager and CapabilityRegistry."""
        import importlib
        data: list[dict[str, Any]] = []

        # 1. SwarmLifecycleManager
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
                    data.append({
                        "worker_id": h.worker_id,
                        "state": h.state.value,
                        "eu_budget": float(getattr(h, "eu_budget", 0.0)),
                        "eu_consumed": float(getattr(h, "eu_consumed", 0.0)),
                        "capabilities": list(getattr(h, "capabilities", [])),
                        "governance_status": str(getattr(h, "governance_status", "") or "ACTIVE"),
                        "control_plane": str(getattr(h, "control_plane", "")),
                        "controller_node_id": str(getattr(h, "controller_node_id", "")),
                        "last_governance_action": str(last_event.get("action", "")),
                        "last_governance_reason": str(last_event.get("reason", "")),
                    })
            except (ValueError, TypeError, KeyError, AttributeError):
                pass

        # 2. CapabilityRegistry fallback
        if not data:
            try:
                from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry
                registry = CapabilityRegistry()
                for agent in registry.list_agents():
                    if isinstance(agent, dict):
                        data.append({
                            "worker_id": agent.get("agent_id", "unknown"),
                            "state": "ACTIVE",
                            "eu_budget": 20.0,
                            "eu_consumed": 0.0,
                            "capabilities": agent.get("capabilities", []),
                            "governance_status": "ACTIVE",
                            "control_plane": "",
                            "controller_node_id": "",
                            "last_governance_action": "",
                            "last_governance_reason": "",
                        })
            except ImportError:
                pass

        return {"status": "success", "data": data}

    def _compat_swarm_governance_action(
        self, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        """Apply governance action to swarm workers."""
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
                # Resolve worker IDs from task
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
                    w for w in deduped_task_worker_ids if w in active_worker_ids
                ]
                skipped_workers = [
                    w for w in deduped_task_worker_ids if w not in active_worker_ids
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
                        "message": f"Failed to apply governance action to active workers for task_id '{task_id}'",
                    }
                partial_failure = bool(skipped_workers or failed_workers)
                last_success = runtime_results[-1]
                return {
                    "status": "success",
                    "data": {
                        "task_id": task_id,
                        "target_scope": "task",
                        "total_workers": len(deduped_task_worker_ids),
                        "affected_count": len(successful_workers),
                        "affected_workers": successful_workers,
                        "skipped_workers": skipped_workers,
                        "failed_workers": failed_workers,
                        "partial_failure": partial_failure,
                        "governance_status": last_success.get("governance_status", ""),
                        "runtime_effect": "partial_failure" if partial_failure else last_success.get("runtime_effect", ""),
                        "last_action": last_success.get("last_action", ""),
                        "last_reason": last_success.get("last_reason", ""),
                    },
                }

            result = swarm.apply_governance_action(
                worker_id, action=action, actor_id=actor_id, reason=reason,
            )
        except (KeyError, RuntimeError, TypeError, ValueError) as exc:
            return {"status": "error", "message": str(exc)}

        return {"status": "success", "data": result}

    # --- Agent tool call and energy recording (not moved to handlers) ---

    async def agent_call_tool(
        self, agent_id: str, tool_id: str, action: str, params: dict[str, Any] = None
    ) -> dict[str, Any]:
        """Let an agent call a tool through the coordinator."""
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

        log_entry: dict[str, Any] = {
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
        self, amount: float, source: str, trace_id: str | None = None
    ) -> dict[str, Any]:
        """Record energy consumption (fallback path, supports idempotent tracking)."""
        try:
            from organs.D_Economy.organs import get_ledger
            ledger = get_ledger()
            return ledger.record_debit_from_coordinator(
                amount=amount, source=source, trace_id=trace_id,
            )
        except (ImportError, AttributeError, OSError) as e:
            _log.warning("[Coordinator] Failed to record energy consumption: %s", e)
            return {"status": "error", "message": str(e)}

    def get_execution_log(self, limit: int = 100) -> list[dict[str, Any]]:
        return self.execution_log[-limit:]

    def clear_log(self) -> None:
        self.execution_log = []

    def health_check(self) -> dict[str, str | int | list[str]]:
        """Return coordinator health snapshot for operational monitoring."""
        tool_count = len(self.tool_dispatcher.list_tools()) if self.tool_dispatcher else 0
        return {
            "status": "healthy" if (self.agent_orchestrator and self.tool_dispatcher) else "degraded",
            "tools_registered": tool_count,
            "execution_log_size": len(self.execution_log),
            "registered_domains": self._router.list_domains(),
        }

    def validate_internal_state(self) -> bool:
        return self.agent_orchestrator is not None and self.tool_dispatcher is not None


# Global singleton
Coordinator = ExecutionCoordinator()

# Try to get CoordinatorLocator from SporeGateway for architecture compliance
try:
    from nucleus.Z_Microkernel.gateways import get_spore_gateway

    _spore_coord = get_spore_gateway()
    # Check if component is available before trying to get it
    if "coordinator_locator" in _spore_coord.list_available():
        CoordinatorLocator = _spore_coord.get_component("coordinator_locator")
    else:
        # Fallback to direct import
        from nucleus.shared.contracts.coordinator_contract import CoordinatorLocator
except (ImportError, AttributeError, ValueError):
    from nucleus.shared.contracts.coordinator_contract import CoordinatorLocator

try:
    CoordinatorLocator.register(Coordinator)
except (ImportError, AttributeError) as exc:
    _log.warning("CoordinatorLocator.register failed: %s", exc)
