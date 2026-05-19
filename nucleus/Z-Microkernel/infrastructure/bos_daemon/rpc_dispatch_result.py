from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
Layer: L3
---
"""

import inspect
from collections.abc import Awaitable, Callable
from typing import Any

from .execution_contract import is_execution_fallback_candidate

type FallbackExecutionDispatch = Callable[
    [str, dict[str, Any]], Awaitable[dict[str, Any] | None]
]
type StageRouterApprovalProposal = Callable[[str, dict[str, Any], dict[str, Any]], None]
type ErrorResponseFactory = Callable[..., dict[str, Any]]
type WarningLogger = Callable[[str, str], None]


def _annotate_execution_fallback(result: dict[str, Any]) -> dict[str, Any]:
    """Attach explicit metadata when execution coordinator fallback is used."""
    annotated = dict(result)
    existing_meta = annotated.get("meta")
    meta = dict(existing_meta) if isinstance(existing_meta, dict) else {}
    meta["dispatch_path"] = "execution_coordinator_fallback"
    annotated["meta"] = meta
    return annotated


def _execution_fallback_unavailable_error(
    uri: str,
    result: dict[str, Any],
    *,
    error_response: ErrorResponseFactory,
) -> dict[str, Any]:
    """Return an explicit error when an allowlisted fallback attempt produces no result."""
    return error_response(
        "rpc_dispatch_error",
        "Execution fallback unavailable for allowlisted URI",
        component="bos_daemon.rpc",
        hint="Restore execution route registration or execution coordinator fallback wiring.",
        detail={
            "uri": uri,
            "fallback_allowed": True,
            "fallback_attempted": True,
            "dispatch_path": "execution_coordinator_fallback_unavailable",
            "raw_result": result,
        },
    )


async def finalize_dispatch_result(
    *,
    uri: str,
    params: dict[str, Any],
    dispatch_result: Any,
    fallback_execution_dispatch: FallbackExecutionDispatch,
    stage_router_approval_proposal: StageRouterApprovalProposal,
    log_warning: WarningLogger,
    error_response: ErrorResponseFactory,
) -> tuple[Any, str, str]:
    """Normalize router results while preserving fallback and approval-required behavior."""
    dispatch_path = "router"
    dispatch_outcome = "success"
    result = await dispatch_result if inspect.isawaitable(dispatch_result) else dispatch_result

    if is_execution_fallback_candidate(result, uri):
        fallback = await fallback_execution_dispatch(uri, params)
        if fallback is not None:
            log_warning(
                "Execution RPC fallback engaged for allowlisted URI %s",
                uri,
            )
            dispatch_path = "execution_coordinator_fallback"
            result = _annotate_execution_fallback(fallback)
        else:
            log_warning(
                "Execution RPC fallback unavailable for allowlisted URI %s",
                uri,
            )
            dispatch_path = "execution_coordinator_fallback_unavailable"
            dispatch_outcome = "error"
            result = _execution_fallback_unavailable_error(
                uri,
                result,
                error_response=error_response,
            )

    if isinstance(result, dict) and result.get("status") == "approval_required":
        dispatch_outcome = "approval_required"
        stage_router_approval_proposal(uri=uri, params=params, approval_result=result)
    elif isinstance(result, dict) and result.get("status") == "error":
        dispatch_outcome = "error"

    return result, dispatch_path, dispatch_outcome


__all__ = ["finalize_dispatch_result"]
