# ---
# domain: Z-Microkernel
# layer: infrastructure
# status: active
# ---
from __future__ import annotations

"""JSON-RPC dispatch logic, request routing, and method resolution.

Extracted from ``api.py`` to isolate the RPC dispatch concern.  All endpoint
functions are mounted on an :class:`~fastapi.APIRouter` that the thin
``api.py`` orchestrator includes into the main FastAPI application.
"""

import importlib
import inspect
import sqlite3
from typing import Any, cast

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from . import api as _api  # noqa: E402  # module ref — must be after stdlib/third-party

router = APIRouter()

# HTTPBearer security scheme for /bos/rpc endpoint
security = HTTPBearer(auto_error=False)
_EXECUTION_FALLBACK_ALLOWLIST = frozenset(
    {
        "bos://execution/swarm/governance_action",
    }
)


def verify_api_key(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> str:
    """Verify API key from Authorization header or X-API-Key header."""
    import os

    # Get expected API key from environment
    expected_key = os.environ.get("BOS_API_KEY", "")
    if not expected_key:
        # Dev mode: allow anonymous
        return "anonymous"

    header_token = request.headers.get("X-API-Key")
    if header_token == expected_key:
        return header_token

    if credentials is not None:
        scheme, token = credentials.scheme, credentials.credentials
        if scheme.lower() == "bearer" and token == expected_key:
            return token

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Missing or invalid API key",
    )


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------


class RpcRequest(BaseModel):
    uri: str
    params: dict[str, Any] = Field(default_factory=dict)
    payload: dict[str, Any] = Field(default_factory=dict)


class SessionCreateRequest(BaseModel):
    soul_data: dict[str, Any]


# ---------------------------------------------------------------------------
# Dispatch helpers
# ---------------------------------------------------------------------------


async def _fallback_execution_dispatch(uri: str, params: dict[str, Any]) -> dict[str, Any] | None:
    """Call ExecutionCoordinator directly when execution route registration is degraded."""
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


def _is_explicit_execution_fallback_candidate(result: Any, uri: str) -> bool:
    """Return True only for explicitly allowlisted unresolved execution URIs."""
    if uri not in _EXECUTION_FALLBACK_ALLOWLIST:
        return False
    if not isinstance(result, dict) or result.get("status") != "error":
        return False
    if str(result.get("code", "")).strip() != "uri_unresolved":
        return False
    detail = result.get("detail")
    if not isinstance(detail, dict):
        return False
    if str(detail.get("reason", "")).strip() != "route_unresolved":
        return False
    unresolved_uri = str(detail.get("uri", "")).strip()
    return unresolved_uri == uri


def _annotate_execution_fallback(result: dict[str, Any]) -> dict[str, Any]:
    """Attach explicit metadata when execution coordinator fallback is used."""
    annotated = dict(result)
    existing_meta = annotated.get("meta")
    meta = dict(existing_meta) if isinstance(existing_meta, dict) else {}
    meta["dispatch_path"] = "execution_coordinator_fallback"
    annotated["meta"] = meta
    return annotated


def _execution_fallback_unavailable_error(uri: str, result: dict[str, Any]) -> dict[str, Any]:
    """Return an explicit error when an allowlisted fallback attempt produces no result."""
    return _api._error_response(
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


async def _dispatch_rpc(req: RpcRequest) -> Any:
    """Forward a ``bos://`` URI call through the organ router."""
    from .control_plane import _maybe_gate_control_plane_execution, stage_router_approval_proposal

    _api._log.debug("📥 [Daemon] Received RPC: %s", req.uri)
    dispatch_path = "router"
    dispatch_outcome = "success"
    try:
        router_inst = _api._get_router()
        if router_inst is None:
            dispatch_outcome = "error"
            return _api._error_response(
                "router_unavailable",
                "Router subsystem unavailable",
                component="bos_daemon.rpc",
                hint="Verify ProjectPaths and core nucleus availability.",
            )
        params = dict(req.params or req.payload or {})
        gate_error = _maybe_gate_control_plane_execution(req.uri, params)
        if gate_error is not None:
            dispatch_path = "control_plane_gate"
            dispatch_outcome = "gated"
            return gate_error
        dispatch_result = router_inst.call(req.uri, params)
        result: Any
        if inspect.isawaitable(dispatch_result):
            result = await dispatch_result
        else:
            result = dispatch_result
        if _is_explicit_execution_fallback_candidate(result, req.uri):
            fallback = await _fallback_execution_dispatch(req.uri, params)
            if fallback is not None:
                _api._log.warning(
                    "Execution RPC fallback engaged for allowlisted URI %s",
                    req.uri,
                )
                dispatch_path = "execution_coordinator_fallback"
                result = _annotate_execution_fallback(fallback)
            else:
                _api._log.warning(
                    "Execution RPC fallback unavailable for allowlisted URI %s",
                    req.uri,
                )
                dispatch_path = "execution_coordinator_fallback_unavailable"
                dispatch_outcome = "error"
                result = _execution_fallback_unavailable_error(req.uri, result)
        if isinstance(result, dict) and result.get("status") == "approval_required":
            dispatch_outcome = "approval_required"
            stage_router_approval_proposal(uri=req.uri, params=params, approval_result=result)
        if isinstance(result, dict) and result.get("status") == "error":
            dispatch_outcome = "error"
        if isinstance(result, dict):
            return _api._normalize_error_result(result, component="bos_daemon.rpc")
        return result
    except Exception as exc:  # noqa: BLE001
        dispatch_path = "dispatch_exception"
        dispatch_outcome = "error"
        return _api._error_response(
            "rpc_dispatch_error",
            str(exc),
            component="bos_daemon.rpc",
            detail={"uri": req.uri},
        )
    finally:
        _api.get_metrics_collector().inc(
            "bos_control_plane_dispatch_total",
            labels={"path": dispatch_path, "outcome": dispatch_outcome},
        )


# ---------------------------------------------------------------------------
# RPC endpoints
# ---------------------------------------------------------------------------


@router.post(
    "/bos/rpc",
    summary="Execute a BOS-URI RPC call",
    description=(
        "Dispatch a bos:// URI command to the registered organ handler via the URI router. "
        "Returns the handler result as a JSON payload or a structured error frame if the "
        "URI is unregistered, the router is unavailable, or the handler raises."
    ),
    tags=["RPC"],
)
async def rpc_endpoint(req: RpcRequest, _auth: str = Depends(verify_api_key)) -> Any:
    with _api._tracer.start_as_current_span("bos.rpc_dispatch") as span:
        span.set_attribute("rpc.uri", req.uri)
        result = await _dispatch_rpc(req)
        if isinstance(result, dict) and result.get("status") == "approval_required":
            return JSONResponse(status_code=202, content=result)
        return result


@router.post(
    "/call",
    summary="Execute a BOS-URI RPC call (legacy alias)",
    description=(
        "Legacy alias for ``POST /bos/rpc`` retained for backwards compatibility with "
        "older CLI clients and scripts. Accepts the same ``RpcRequest`` body and returns "
        "identical responses. New consumers should use ``/bos/rpc`` instead."
    ),
    tags=["RPC"],
)
async def rpc_endpoint_legacy(req: RpcRequest, _auth: str = Depends(verify_api_key)) -> Any:
    """Legacy RPC alias kept for CLI compatibility."""
    with _api._tracer.start_as_current_span("bos.rpc_dispatch") as span:
        span.set_attribute("rpc.uri", req.uri)
        span.set_attribute("rpc.legacy_alias", True)
        result = await _dispatch_rpc(req)
        if isinstance(result, dict) and result.get("status") == "approval_required":
            return JSONResponse(status_code=202, content=result)
        return result


# ---------------------------------------------------------------------------
# Session endpoints
# ---------------------------------------------------------------------------


@router.post(
    "/bos/session/create",
    summary="Create a new agent session",
    description=(
        "Inject a SOUL definition and instantiate a new agent session in the SessionManager. "
        "Returns the ``session_id`` on success. The ``soul_data`` payload must include at "
        "minimum an ``identity.role_id`` field to identify the agent archetype."
    ),
    tags=["Sessions"],
)
async def create_session(req: SessionCreateRequest) -> dict[str, Any]:
    """Inject a soul and create a new agent session."""
    role_id = req.soul_data.get("identity", {}).get("role_id")
    _api._log.info("🎭 [Daemon] Creating session for role: %s", role_id)
    with _api._tracer.start_as_current_span("bos.session_create") as span:
        span.set_attribute("session.role_id", str(role_id or "unknown"))
        try:
            session_manager = _api._get_session_manager()
            if session_manager is None:
                span.set_attribute("session.error", "session_manager_unavailable")
                return _api._error_response(
                    "session_manager_unavailable",
                    "SessionManager unavailable",
                    component="bos_daemon.session",
                )
            session_id: str = session_manager.create_session(req.soul_data)
            span.set_attribute("session.id", session_id)
            return {"status": "success", "session_id": session_id}
        except (sqlite3.Error, OSError, ValueError) as exc:
            span.set_attribute("session.error", str(exc))
            span.record_exception(exc)
            return _api._error_response(
                "session_create_error",
                str(exc),
                component="bos_daemon.session",
            )


@router.get(
    "/bos/session/{session_id}",
    summary="Retrieve an agent session",
    description=(
        "Fetch the current SOUL and role information for the given ``session_id``. "
        "Returns a ``session_not_found`` error frame if no session with that ID exists, "
        "or a ``session_manager_unavailable`` error if the subsystem failed to load."
    ),
    tags=["Sessions"],
)
async def get_session(session_id: str) -> dict[str, Any]:
    """Return information about an existing agent session."""
    session_manager = _api._get_session_manager()
    if session_manager is None:
        return _api._error_response(
            "session_manager_unavailable",
            "SessionManager unavailable",
            component="bos_daemon.session",
        )
    role = session_manager.get_current_role(session_id)
    if role:
        return {"status": "success", "soul": role.soul.__dict__}
    return _api._error_response(
        "session_not_found",
        "Session not found",
        component="bos_daemon.session",
        detail={"session_id": session_id},
    )


@router.get(
    "/bos/sys/swarm-stats",
    summary="Get swarm execution and scaling statistics",
    description="Returns counts for dead-letter tasks and current worker pool size.",
    tags=["Observability"],
)
async def get_swarm_stats() -> dict[str, Any]:
    """Return real-time statistics about the swarm workers and DLQ."""
    try:
        from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

        from .swarm import _process_pool

        db_path = PathResolver.resolve_db("execution", "tasks.db")
        dlq_count = 0
        with sqlite3.connect(db_path) as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM task_records WHERE state = 'dead_letter'"
            ).fetchone()
            dlq_count = row[0] if row else 0

        pool_size = _process_pool.size if _process_pool else 0

        return {
            "status": "success",
            "dlq_count": dlq_count,
            "worker_pool_size": pool_size,
            "timestamp": time.time(),
        }
    except Exception as e:  # noqa: BLE001
        return _api._error_response(
            "stats_error",
            str(e),
            component="bos_daemon.sys",
        )


# ---------------------------------------------------------------------------
# Version endpoint
# ---------------------------------------------------------------------------

import json as _json
from pathlib import Path as _Path


@router.get(
    "/api/version",
    summary="API version information",
    description="Return the current API and platform version information.",
    tags=["Info"],
)
async def get_version() -> dict[str, Any]:
    """Return version info from version.json."""
    version_file = _Path("version.json")
    if version_file.exists():
        try:
            with open(version_file) as f:
                loaded = _json.load(f)
                if isinstance(loaded, dict):
                    return cast(dict[str, Any], loaded)
        except Exception:  # noqa: BLE001
            pass
    return {
        "version": "unknown",
        "codename": "unknown",
        "status": "unknown",
    }
