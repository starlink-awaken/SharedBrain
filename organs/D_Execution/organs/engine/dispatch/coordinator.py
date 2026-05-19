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
# Coordinator ≡ Module
# 内涵 ≝ {Coordinator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Coordinator)}
# 功能 ⊢ {Init_Coordinator, Execute_Coordinator, Validate_Coordinator}
# =============================================================================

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


import logging
import threading
import time
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

from .compat import ExecutionCompatHelper
from .domain_router import DomainRouter
from .handlers import (
    AgentCallHandler,
    EconomyCallHandler,
    ExecutionCallHandler,
    GenesisCallHandler,
    MemoryCallHandler,
    ToolCallHandler,
)
from .routing import RoutingEngine

_log = logging.getLogger(__name__)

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
    """执行协调器 - coordinates Agent and Tool interactions (Async)."""

    def __init__(self, agent_orchestrator: object | None = None, tool_dispatcher: object | None = None) -> None:
        super().__init__(metadata_path="D-Execution/organs/execution_coordinator.py")

        # Resolve dependencies
        self.agent_orchestrator = agent_orchestrator or self._load_default_orchestrator()
        self.tool_dispatcher = tool_dispatcher or self._load_default_dispatcher()

        self.agent_lifecycle_orchestrator = self._resolve_agent_lifecycle_orchestrator(
            self.agent_orchestrator
        )

        self.execution_log: list[dict[str, Any]] = []
        self._log_lock = threading.RLock()
        self._compat_helper = ExecutionCompatHelper(
            self.agent_orchestrator,
            self.get_execution_log,
            lambda: len(self.execution_log),
        )

        # Initialize router and engine
        self._router = DomainRouter()
        self._setup_handlers(self.agent_orchestrator)
        self._engine = RoutingEngine(self._router)
        # Legacy compatibility surface expected by older tests/callers.
        self._DOMAIN_HANDLERS = tuple(self._router.list_domains())

        _log.info("[*] ExecutionCoordinator (Async) initialized")

    def _load_default_orchestrator(self) -> object:
        try:
            from organs.D_Execution.organs.agent_orchestrator import Orchestrator
            return Orchestrator
        except ImportError:
            return _FallbackAgentOrchestrator()

    def _load_default_dispatcher(self) -> object:
        try:
            from organs.D_Execution.organs.tool_dispatcher import Dispatcher
            return Dispatcher
        except ImportError:
            return _FallbackToolDispatcher()

    def _resolve_agent_lifecycle_orchestrator(self, agent_orchestrator: object) -> object:
        def _supports_agent_lifecycle(candidate: object) -> bool:
            return all(
                callable(getattr(candidate, attr, None))
                for attr in ("start_agent", "stop_agent", "get_status")
            )

        if _supports_agent_lifecycle(agent_orchestrator):
            return agent_orchestrator
        try:
            from organs.D_Execution.organs.agent_orchestrator_impl import AgentOrchestrator
            return AgentOrchestrator()
        except (ImportError, TypeError, ValueError, AttributeError) as exc:
            _log.warning("Agent lifecycle orchestrator unavailable during init: %s", exc)
            return _FallbackAgentOrchestrator()

    def _setup_handlers(self, agent_orchestrator: object) -> None:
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

        # Execution handler
        self._router.register(
            "execution",
            ExecutionCallHandler(
                agent_orchestrator,
                self.tool_dispatcher,
                self._compat_helper,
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

    async def call(self, uri: str, params: dict[str, Any] | None = None) -> object:
        """(Async) Route a BOS-URI call via RoutingEngine."""
        # Late import to avoid circular dependency
        try:
            TraceAnalyzer = __import__(
                "organs.D_Immunity.organs.trace_analyzer",
                fromlist=["analyzer"],
            ).analyzer
        except ImportError:
            TraceAnalyzer = None

        result, log_entry = await self._engine.execute_route(
            uri, params, trace_analyzer=TraceAnalyzer
        )

        if log_entry:
            with self._log_lock:
                self.execution_log.append(log_entry)
                if len(self.execution_log) > 1000:
                    self.execution_log = self.execution_log[-1000:]

        return result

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

    # --- Compatibility methods (called by ExecutionCallHandler) ---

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
