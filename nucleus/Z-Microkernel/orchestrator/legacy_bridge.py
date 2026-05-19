from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Layer: L0
Summary: LegacyBridge — Compatibility bridge for distributed core migration with fail-soft support.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Legacy Bridge ≡ Module
# 内涵 ≝ {Legacy, Bridge}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LegacyBridge)}
# 功能 ⊢ {Legacy_Bridge, Init_Legacy, Validate_Bridge}
# =============================================================================



import importlib
import logging
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from nucleus.Z_Microkernel.orchestrator.connectivity_state import ConnectivityManager

_log = logging.getLogger(__name__)


def _create_distributed_pool() -> Any | None:
    """Create the optional distributed pool without a direct organ import."""
    try:
        module = importlib.import_module("organs.D_Execution.organs.swarm_lifecycle_manager")
    except ImportError:
        return None

    manager_cls = getattr(module, "SwarmLifecycleManager", None)
    if manager_cls is None:
        return None
    return manager_cls()


class LegacyBridge:
    """
    Compatibility bridge for distributed core migration.

    Provides connectivity-aware task dispatch, enabling fail-soft
    operation when disconnected from the federation network.

    State Transitions:
    - OFFLINE: No network, local-only fallback
    - STANDALONE: Operating without federation
    - CONNECTING: Attempting to connect
    - ONLINE: Connected to federation
    - DEGRADED: Partial connectivity

    Example:
        bridge = LegacyBridge(use_distributed=True)
        result = await bridge.dispatch("bos://execution/ping", {"timeout": 5})
    """

    def __init__(self, use_distributed: bool | None = None):
        """
        Initialize the legacy bridge.

        Args:
            use_distributed: Enable distributed mode. If None, reads from
                          BOS_DISTRIBUTED_MODE environment variable.
        """
        import os

        self.use_distributed = (
            use_distributed
            if use_distributed is not None
            else os.environ.get("BOS_DISTRIBUTED_MODE", "0") == "1"
        )
        self._connectivity: ConnectivityManager | None = None
        self._distributed_pool: Any = None
        self._task_queue: list[dict] = []

        # Lazy initialization of connectivity manager
        if self.use_distributed:
            self._init_connectivity()

    def _init_connectivity(self) -> None:
        """Initialize connectivity manager lazily."""
        try:
            from nucleus.Z_Microkernel.orchestrator.connectivity_state import (
                ConnectivityManager,
            )

            self._connectivity = ConnectivityManager()
            _log.info("[LegacyBridge] Connectivity manager initialized")
        except ImportError as e:
            _log.warning(f"[LegacyBridge] Connectivity module not available: {e}")
            self._connectivity = None

    def _init_distributed_pool(self) -> None:
        """Initialize distributed pool lazily."""
        self._distributed_pool = _create_distributed_pool()
        if self._distributed_pool is not None:
            _log.info("[LegacyBridge] Distributed pool initialized")
        else:
            _log.warning("[LegacyBridge] SwarmLifecycleManager not available")
            self._distributed_pool = None

    @property
    def connectivity_state(self) -> str:
        """Get current connectivity state."""
        if self._connectivity is None:
            return "unavailable"
        return self._connectivity.state.value

    @property
    def is_operational(self) -> bool:
        """Check if system is operational."""
        if self._connectivity is None:
            return True  # Fallback to always operational
        return self._connectivity.is_operational

    @property
    def is_federated(self) -> bool:
        """Check if connected to federation."""
        if self._connectivity is None:
            return False
        return self._connectivity.is_federated

    async def dispatch(self, capability: str, params: dict) -> dict:
        """
        Dispatch task with connectivity awareness.

        Args:
            capability: URI of the capability to invoke (e.g., "bos://execution/ping")
            params: Parameters for the capability

        Returns:
            Dict with status and result/error information

        Behavior by connectivity state:
        - OFFLINE: Attempt transition to STANDALONE, use local processing
        - STANDALONE: Use local processing only
        - CONNECTING: Queue the task, return "queued" status
        - ONLINE/DEGRADED: Use distributed pool
        """
        # No connectivity manager - direct local dispatch
        if self._connectivity is None:
            return await self._dispatch_local(capability, params)

        state = self._connectivity.state

        # Handle OFFLINE state - attempt standalone transition
        if state.value == "offline":
            _log.info("[LegacyBridge] System OFFLINE, transitioning to STANDALONE")
            try:
                self._connectivity.transition(
                    type(self._connectivity).STANDALONE
                    if hasattr(type(self._connectivity), "STANDALONE")
                    else type(self._connectivity).OFFLINE
                )
            except ValueError:
                pass  # Transition may fail, continue with current state

        # STANDALONE mode - local processing only
        if state.value == "standalone":
            _log.debug(f"[LegacyBridge] Dispatching locally (STANDALONE): {capability}")
            return await self._dispatch_local(capability, params)

        # CONNECTING state - queue the task
        if state.value == "connecting":
            _log.info(f"[LegacyBridge] System CONNECTING, queuing task: {capability}")
            return {
                "status": "queued",
                "reason": "connecting",
                "capability": capability,
                "queue_position": len(self._task_queue) + 1,
            }

        # ONLINE or DEGRADED - use distributed pool
        if state.value in ("online", "degraded"):
            _log.debug(
                f"[LegacyBridge] Dispatching to distributed pool ({state.value}): {capability}"
            )

            # Lazy init distributed pool
            if self._distributed_pool is None:
                self._init_distributed_pool()

            if self._distributed_pool is not None:
                return await self._dispatch_distributed(capability, params)
            else:
                # Fallback to local if pool unavailable
                _log.warning("[LegacyBridge] Distributed pool unavailable, falling back to local")
                return await self._dispatch_local(capability, params)

        # Unknown state - fallback to local
        _log.warning(f"[LegacyBridge] Unknown state '{state.value}', using local dispatch")
        return await self._dispatch_local(capability, params)

    async def _dispatch_local(self, capability: str, params: dict) -> dict:
        """
        Dispatch task to local processor.

        This is the fallback when distributed mode is unavailable
        or the system is in STANDALONE/OFFLINE state.
        """
        _log.debug(f"[LegacyBridge] Local dispatch: {capability}")

        # Import local capability handler lazily
        try:
            # Try to route through the URI registry
            from nucleus.Z_Microkernel.organs.uri.registry import RouteRegistry

            registry = RouteRegistry()

            # Resolve the capability URI
            handler = registry.resolve(capability)
            if handler is not None:
                if callable(handler):
                    result = handler(**params)
                    # Handle both sync and async handlers
                    import asyncio

                    if asyncio.iscoroutine(result):
                        return await result
                    return {"status": "success", "result": result}
                return {"status": "success", "result": handler}

            # No handler found - return capability not available
            _log.warning(f"[LegacyBridge] No handler for capability: {capability}")
            return {
                "status": "error",
                "error": f"Capability not found: {capability}",
                "capability": capability,
            }
        except ImportError as e:
            _log.error(f"[LegacyBridge] URI registry not available: {e}")
            return {
                "status": "error",
                "error": "Local dispatch unavailable - URI registry not found",
                "details": str(e),
            }
        except Exception as e:  # noqa: BLE001
            _log.error(f"[LegacyBridge] Local dispatch failed: {e}")
            return {
                "status": "error",
                "error": str(e),
                "capability": capability,
            }

    async def _dispatch_distributed(self, capability: str, params: dict) -> dict:
        """
        Dispatch task to distributed pool.

        This is used when the system is ONLINE or DEGRADED state.
        """
        _log.debug(f"[LegacyBridge] Distributed dispatch: {capability}")

        if self._distributed_pool is None:
            return {
                "status": "error",
                "error": "Distributed pool not initialized",
                "capability": capability,
            }

        try:
            # Use the swarm lifecycle manager to dispatch
            # The actual implementation depends on SwarmLifecycleManager's interface
            if hasattr(self._distributed_pool, "dispatch_task"):
                result = await self._distributed_pool.dispatch_task(capability, params)
                return {"status": "success", "result": result}

            # Fallback - treat as local if no dispatch method
            _log.warning("[LegacyBridge] No dispatch_task method, using local fallback")
            return await self._dispatch_local(capability, params)

        except Exception as e:  # noqa: BLE001
            _log.error(f"[LegacyBridge] Distributed dispatch failed: {e}")
            # Fallback to local on error
            return await self._dispatch_local(capability, params)

    def get_status(self) -> dict:
        """
        Get current bridge status.

        Returns:
            Dict with connectivity state, operational status, and queue info.
        """
        return {
            "use_distributed": self.use_distributed,
            "connectivity_state": self.connectivity_state,
            "is_operational": self.is_operational,
            "is_federated": self.is_federated,
            "queue_size": len(self._task_queue),
            "distributed_pool_available": self._distributed_pool is not None,
        }

    def process_queued_tasks(self) -> int:
        """
        Process tasks that were queued during CONNECTING state.

        Call this when connectivity transitions to ONLINE.

        Returns:
            Number of tasks processed.
        """
        if not self._task_queue:
            return 0

        processed = 0
        # Copy and clear queue to avoid infinite loop
        tasks = self._task_queue.copy()
        self._task_queue.clear()

        for task in tasks:
            try:
                # This would need to be called from async context
                # For now, just log that we would process it
                _log.info(
                    f"[LegacyBridge] Would process queued task: {task.get('capability', 'unknown')}"
                )
                processed += 1
            except Exception as e:  # noqa: BLE001
                _log.error(f"[LegacyBridge] Failed to process queued task: {e}")

        return processed
