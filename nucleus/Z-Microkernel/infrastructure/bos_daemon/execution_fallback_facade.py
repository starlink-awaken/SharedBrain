# ---
# domain: Z-Microkernel
# layer: infrastructure
# status: active
# ---
from __future__ import annotations

"""Execution fallback facade for daemon RPC dispatch compatibility paths."""

import importlib
import inspect
from typing import Any, cast


async def dispatch_execution_coordinator_fallback(
    uri: str, params: dict[str, Any]
) -> dict[str, Any] | None:
    """Call ExecutionCoordinator through a local facade boundary."""
    try:
        coordinator = importlib.import_module(
            "organs.D_Execution.organs.execution_coordinator"
        ).Coordinator
        result = coordinator.call(uri, params)
        if inspect.isawaitable(result):
            result = await result
        if isinstance(result, dict):
            return cast(dict[str, Any], result)
        return None
    except (ImportError, AttributeError, TypeError, ValueError, RuntimeError):
        return None
