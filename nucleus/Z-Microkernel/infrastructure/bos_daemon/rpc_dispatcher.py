from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Rpc Dispatcher ≡ Module
# 内涵 ≝ {Rpc, Dispatcher}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, RpcDispatcher)}
# 功能 ⊢ {Rpc_Dispatcher, Init_Rpc, Validate_Dispatcher}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: infrastructure
# status: active
# ---

"""JSON-RPC dispatch logic, request routing, and method resolution.

Extracted from ``api.py`` to isolate the RPC dispatch concern.  All endpoint
functions are mounted on an :class:`~fastapi.APIRouter` that the thin
``api.py`` orchestrator includes into the main FastAPI application.
"""

import sqlite3
import time
from typing import Any, cast

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from . import api as _api  # noqa: E402  # module ref — must be after stdlib/third-party
from .execution_fallback_facade import dispatch_execution_coordinator_fallback
from .rpc_dispatch_result import finalize_dispatch_result

router = APIRouter()

# HTTPBearer security scheme for /bos/rpc endpoint
security = HTTPBearer(auto_error=False)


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
    """Route degraded execution fallback through the local facade boundary."""
    return await dispatch_execution_coordinator_fallback(uri, params)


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
        result, dispatch_path, dispatch_outcome = await finalize_dispatch_result(
            uri=req.uri,
            params=params,
            dispatch_result=router_inst.call(req.uri, params),
            fallback_execution_dispatch=_fallback_execution_dispatch,
            stage_router_approval_proposal=stage_router_approval_proposal,
            log_warning=_api._log.warning,
            error_response=_api._error_response,
        )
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


# ---------------------------------------------------------------------------
# Phase 3: Swarm Hatch / Terminate endpoints
# ---------------------------------------------------------------------------


class SwarmHatchRequest(BaseModel):
    spore_id: str = Field(description="Spore ID from swarm_spores.yaml")
    task_prompt: str = Field(description="Task prompt to execute")
    eu_budget: float = Field(default=1000.0, description="EU budget allocation")
    soul_context: dict[str, Any] | None = Field(
        default=None, description="Optional SOUL context for the worker"
    )


class SwarmTerminateRequest(BaseModel):
    worker_id: str = Field(description="Worker ID to terminate")
    reason: str = Field(default="api_request", description="Termination reason")


SporeRegistry: dict[str, dict[str, Any]] = {}


def _rebuild_spore_registry() -> None:
    """Reload spore definitions from swarm_spores.yaml into the in-memory registry."""
    global SporeRegistry
    try:
        import yaml

        spore_path = _Path(
            _api._REPO_ROOT
            / "nucleus"
            / "Z-Spore"
            / "archetypes"
            / "workers"
            / "swarm_spores.yaml"
        )
        if not spore_path.exists():
            _api._log.warning("Spore registry file not found: %s", spore_path)
            return
        with open(spore_path) as f:
            data = yaml.safe_load(f) or {}
        raw_spores = data.get("spores", [])
        SporeRegistry = {s["id"]: s for s in raw_spores if "id" in s}
        _api._log.info(
            "Loaded %d spore templates into SporeRegistry", len(SporeRegistry)
        )
    except ImportError:
        _api._log.warning("PyYAML not available, spore registry unavailable")
    except yaml.YAMLError as exc:
        _api._log.warning("Failed to parse spore registry: %s", exc)
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as exc:
        _api._log.warning("Failed to load spore registry: %s", exc)


@router.get(
    "/bos/swarm/spores",
    summary="List available spore templates",
    description="Return all registered spore templates from swarm_spores.yaml.",
    tags=["Swarm"],
)
async def list_spores() -> dict[str, Any]:
    """Return the available spore templates."""
    if not SporeRegistry:
        _rebuild_spore_registry()
    return {
        "status": "success",
        "spores": list(SporeRegistry.values()),
        "count": len(SporeRegistry),
    }


@router.post(
    "/bos/swarm/hatch",
    summary="Hatch a new swarm worker from a spore template",
    description=(
        "Spawn a new worker subprocess (or daemon thread) from the named spore "
        "template. Returns the WorkerHandle with worker_id, pid, and state."
    ),
    tags=["Swarm"],
)
async def hatch_worker(
    req: SwarmHatchRequest,
) -> dict[str, Any]:
    """Hatch a new worker from the spore registry."""
    hatcher = _api._get_hatcher()
    if hatcher is None:
        return _api._error_response(
            "hatcher_unavailable",
            "Hatcher not started — D-Execution unavailable",
            component="bos_daemon.swarm",
        )
    if not SporeRegistry:
        _rebuild_spore_registry()
    spore_config = SporeRegistry.get(req.spore_id)
    if spore_config is None:
        available = list(SporeRegistry.keys())
        return _api._error_response(
            "spore_not_found",
            f"No spore template found for id='{req.spore_id}'. "
            f"Available: {available}",
            component="bos_daemon.swarm",
            detail={"spore_id": req.spore_id, "available": available},
        )

    # ── Enforce max_instances ────────────────────────────────────────────────
    max_inst = spore_config.get("max_instances", 0)
    if max_inst > 0:
        _watchdog = _api._hatcher_ref.get("watchdog")
        counts = _watchdog.instance_counts() if _watchdog else {}
        current_count = counts.get(req.spore_id, 0)
        if current_count >= max_inst:
            return _api._error_response(
                "max_instances_reached",
                f"Spore '{req.spore_id}' has reached max_instances={max_inst} "
                f"(current: {current_count}). Terminate an existing worker first.",
                component="bos_daemon.swarm",
                detail={
                    "spore_id": req.spore_id,
                    "max_instances": max_inst,
                    "current": current_count,
                },
            )

    # ── Hatch ─────────────────────────────────────────────────────────────────
    try:
        handle = hatcher.hatch(
            spore_config=spore_config,
            task_prompt=req.task_prompt,
            eu_budget=req.eu_budget,
            soul_context=req.soul_context,
        )

        _api._log.info(
            "✅ [Swarm] Hatched worker: spore=%s worker_id=%s pid=%s",
            req.spore_id,
            handle.worker_id,
            handle.pid,
        )
        return {
            "status": "success",
            "worker_id": handle.worker_id,
            "spore_id": spore_config.get("id"),
            "pid": handle.pid,
            "state": handle.state.value,
            "capabilities": handle.capabilities,
            "started_at": handle.started_at,
        }
    except Exception as exc:  # noqa: BLE001
        _api._log.error("❌ [Swarm] Hatch failed: %s", exc)
        return _api._error_response(
            "hatch_failed",
            str(exc),
            component="bos_daemon.swarm",
            detail={"spore_id": req.spore_id},
        )


@router.post(
    "/bos/swarm/terminate",
    summary="Terminate a swarm worker",
    description="Gracefully stop a running swarm worker by worker_id.",
    tags=["Swarm"],
)
async def terminate_worker(req: SwarmTerminateRequest) -> dict[str, Any]:
    """Terminate a managed worker."""
    hatcher = _api._get_hatcher()
    if hatcher is None:
        return _api._error_response(
            "hatcher_unavailable",
            "Hatcher not started",
            component="bos_daemon.swarm",
        )
    try:
        hatcher.terminate(req.worker_id, reason=req.reason)

        # Clean up watchdog heartbeat tracking
        _watchdog = _api._hatcher_ref.get("watchdog")
        if _watchdog is not None:
            _watchdog.remove_heartbeat(req.worker_id)

        _api._log.info(
            "✅ [Swarm] Terminated worker: %s (reason=%s)",
            req.worker_id,
            req.reason,
        )
        return {"status": "success", "worker_id": req.worker_id}
    except KeyError:
        return _api._error_response(
            "worker_not_found",
            f"No worker with id='{req.worker_id}'",
            component="bos_daemon.swarm",
            detail={"worker_id": req.worker_id},
        )
    except Exception as exc:  # noqa: BLE001
        return _api._error_response(
            "terminate_failed",
            str(exc),
            component="bos_daemon.swarm",
            detail={"worker_id": req.worker_id},
        )


@router.get(
    "/bos/swarm/handles",
    summary="List active worker handles",
    description="Return metadata about all currently managed swarm workers.",
    tags=["Swarm"],
)
async def list_handles() -> dict[str, Any]:
    """Return all active Hatcher worker handles."""
    hatcher = _api._get_hatcher()
    if hatcher is None:
        return {"status": "success", "workers": [], "count": 0}
    handles: list[dict[str, Any]] = []
    with hatcher._lock:
        for wid, handle in hatcher._handles.items():
            handles.append(
                {
                    "worker_id": wid,
                    "spore_id": handle.spore_id,
                    "pid": handle.pid,
                    "state": handle.state.value,
                    "capabilities": handle.capabilities,
                    "started_at": handle.started_at,
                }
            )
    return {"status": "success", "workers": handles, "count": len(handles)}
