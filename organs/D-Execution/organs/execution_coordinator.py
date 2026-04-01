"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
Execution Coordinator - backward-compatible re-export.

This module is a shim. All execution logic has been refactored into:
    organs.D_Execution.organs.engine.dispatch.coordinator.ExecutionCoordinator

This shim re-exports the same public API (ExecutionCoordinator, Coordinator,
CoordinatorLocator) so that existing import paths continue to work.
"""

from __future__ import annotations

import logging
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# Re-export the refactored class and singleton
from organs.D_Execution.organs.engine.dispatch.coordinator import (
    Coordinator as Coordinator,
    ExecutionCoordinator as ExecutionCoordinator,
)

_log = logging.getLogger(__name__)

# Re-export fallback classes for any code that imports them directly
from organs.D_Execution.organs.engine.dispatch.coordinator import (
    _FallbackAgentOrchestrator as _FallbackAgentOrchestrator,
    _FallbackToolDispatcher as _FallbackToolDispatcher,
)


def _supports_agent_lifecycle(candidate: Any) -> bool:
    """Return True when *candidate* exposes the lifecycle API used by bos://agent/*."""
    return all(
        callable(getattr(candidate, attr, None))
        for attr in ("start_agent", "stop_agent", "get_status")
    )


# Register the global singleton with the CoordinatorLocator.
# This must happen at module import time to maintain the original contract.
try:
    from nucleus.shared.contracts.coordinator_contract import CoordinatorLocator
    CoordinatorLocator.register(Coordinator)
except (ImportError, AttributeError) as exc:
    _log.warning("CoordinatorLocator unavailable during module init: %s", exc)
