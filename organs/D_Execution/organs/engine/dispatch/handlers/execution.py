"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
Execution domain handler extracted from ExecutionCoordinator.
Uses Command pattern internally to replace the if-elif chain.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from ..command import Command, get_registry

_log = logging.getLogger(__name__)

if TYPE_CHECKING:
    pass


class _IntentDigestCommand(Command):
    """Handles bos://execution/intent/digest."""

    def __init__(self, agent_orchestrator: Any) -> None:
        self._orchestrator = agent_orchestrator

    async def execute(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        payload = params or {}
        goal = str(payload.get("goal") or payload.get("intent") or "").strip()
        if not goal:
            return {"status": "error", "message": "Intent goal is required"}
        try:
            task_id = self._orchestrator.receive_vision(goal)
            execute_symphony = getattr(self._orchestrator, "execute_symphony", None)
            if callable(execute_symphony):
                # [FIX] Trigger symphony orchestration immediately (fire-and-forget task)
                import asyncio

                _log.info("🚀 [RPC] Triggering symphony for %s", task_id)
                asyncio.create_task(execute_symphony(task_id))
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


class _VisionSubmitCommand(Command):
    """Handles bos://execution/vision/submit."""

    def __init__(self, agent_orchestrator: Any) -> None:
        self._orchestrator = agent_orchestrator

    async def execute(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        goal = (params or {}).get("objective")
        if not goal:
            return {"status": "error", "message": "vision objective required"}
        task_id = self._orchestrator.receive_vision(goal)
        return {"status": "success", "task_id": task_id}


class _TaskSpawnCommand(Command):
    """Handles bos://execution/task/spawn."""

    def __init__(self, agent_orchestrator: Any) -> None:
        self._orchestrator = agent_orchestrator

    async def execute(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        return await self._orchestrator._handle_spawn(params or {})


class _TaskRollbackCommand(Command):
    """Handles bos://execution/task/rollback."""

    def __init__(self, agent_orchestrator: Any) -> None:
        self._orchestrator = agent_orchestrator

    async def execute(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        return await self._orchestrator._handle_rollback(params or {})


class _TaskListCommand(Command):
    """Handles bos://execution/task/list."""

    def __init__(self, coordinator_ref: Any) -> None:
        self._coordinator_ref = coordinator_ref

    async def execute(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        return self._coordinator_ref._compat_task_list()


class _TaskStatusCommand(Command):
    """Handles bos://execution/task/status."""

    def __init__(self, coordinator_ref: Any) -> None:
        self._coordinator_ref = coordinator_ref

    async def execute(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        return self._coordinator_ref._compat_task_status(params)


class _ResultsListCommand(Command):
    """Handles bos://execution/results/list."""

    def __init__(self, coordinator_ref: Any) -> None:
        self._coordinator_ref = coordinator_ref

    async def execute(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        return self._coordinator_ref._compat_results_list()


class _SwarmRadarCommand(Command):
    """Handles bos://execution/swarm/radar."""

    def __init__(self, coordinator_ref: Any) -> None:
        self._coordinator_ref = coordinator_ref

    async def execute(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        return self._coordinator_ref._compat_swarm_radar()


class _SwarmGovernanceCommand(Command):
    """Handles bos://execution/swarm/governance_action."""

    def __init__(self, coordinator_ref: Any) -> None:
        self._coordinator_ref = coordinator_ref

    async def execute(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        return self._coordinator_ref._compat_swarm_governance_action(params)


class _AssociationTriggerCommand(Command):
    """Handles bos://execution/association/trigger."""

    async def execute(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        from ..engine.association_engine import AssociationEngine

        if not params or "intent" not in params:
            return {"status": "error", "message": "Missing 'intent' in parameters"}
        try:
            engine = AssociationEngine.get_instance()
            complexity = params.get("complexity", 1.0)
            hints = engine.trigger_association(params["intent"], complexity=complexity)
            return {"status": "success", "hints": hints}
        except ImportError:
            return {"status": "error", "message": "AssociationEngine not available"}


class ExecutionCallHandler:
    """Handles the "execution" domain calls.

    Uses Command pattern internally: each resource/action combination is
    mapped to a Command subclass. The if-elif chain in
    ExecutionCoordinator._handle_execution_call() is replaced by a
    CommandRegistry lookup (OCP: new resources/actions require new Command
    classes, not modification of this handler).
    """

    def __init__(
        self,
        agent_orchestrator: Any,
        tool_dispatcher: Any,
        coordinator_ref: Any,
    ) -> None:
        self._agent_orchestrator = agent_orchestrator
        self._tool_dispatcher = tool_dispatcher
        self._coordinator_ref = coordinator_ref
        self._registry = get_registry()
        self._register_commands()

    def _register_commands(self) -> None:
        """Register all execution-domain commands into the registry."""
        # Intent / Vision
        self._registry.register(
            "execution", "intent", "digest",
            _IntentDigestCommand(self._agent_orchestrator),
        )
        self._registry.register(
            "execution", "vision", "submit",
            _VisionSubmitCommand(self._agent_orchestrator),
        )

        # Task lifecycle
        self._registry.register(
            "execution", "task", "spawn",
            _TaskSpawnCommand(self._agent_orchestrator),
        )
        self._registry.register(
            "execution", "task", "rollback",
            _TaskRollbackCommand(self._agent_orchestrator),
        )
        self._registry.register(
            "execution", "task", "list",
            _TaskListCommand(self._coordinator_ref),
        )
        self._registry.register(
            "execution", "task", "status",
            _TaskStatusCommand(self._coordinator_ref),
        )

        # Results
        self._registry.register(
            "execution", "results", "list",
            _ResultsListCommand(self._coordinator_ref),
        )

        # Swarm
        self._registry.register(
            "execution", "swarm", "radar",
            _SwarmRadarCommand(self._coordinator_ref),
        )
        self._registry.register(
            "execution", "swarm", "governance_action",
            _SwarmGovernanceCommand(self._coordinator_ref),
        )

        # Association
        self._registry.register(
            "execution", "association", "trigger",
            _AssociationTriggerCommand(),
        )

    async def handle(
        self, resource: str, action: str, params: dict[str, Any] | None
    ) -> dict[str, Any]:
        """Handle execution domain calls via Command registry lookup."""
        # Status and log are handled inline (no new command needed)
        if resource == "status":
            return self._handle_status()
        if resource == "log":
            limit = params.get("limit", 100) if params else 100
            return {"status": "success", "logs": self._coordinator_ref.execution_log[-limit:]}

        # All other resource/action combos go through the registry
        command = self._registry.get("execution", resource, action)
        if command is None:
            return {"status": "error", "message": f"Unknown execution resource: {resource}"}
        return await command.execute(resource, action, params)

    def _handle_status(self) -> dict[str, Any]:
        agent_status = self._agent_orchestrator.get_status()
        tool_list = self._tool_dispatcher.list_tools()
        return {
            "status": "success",
            "agents": agent_status,
            "tools": {"total": len(tool_list), "list": tool_list},
            "execution_log_size": len(self._coordinator_ref.execution_log),
        }
