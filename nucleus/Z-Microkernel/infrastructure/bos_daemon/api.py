from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: bos_daemon/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Api ≡ API
# 内涵 ≝ {Api}
# 外延 ≝ {e | e ∈ Bos_daemon ∧ implements(e, Api)}
# 功能 ⊢ {Init_Api, Execute_Api, Validate_Api}
# =============================================================================

"""B-OS Daemon FastAPI application layer.

Exposes the RPC and session-management HTTP endpoints used by the B-OS CLI and
other internal consumers.  The canonical listening port is resolved from the
``BOS_API_PORT`` environment variable (default **7420**) so it aligns with
``bin/bos_cli/api_client.py``.

Nucleus imports (Discovery, SessionManager, Router) are loaded lazily and
guarded with ``try/except`` so the module can be imported — and its
TestClient exercised — even in environments where the full nucleus tree is
not present.
"""

import asyncio
import importlib
import inspect
import json
import logging
import os
import socket
import sqlite3
import sys
import time
import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

import psutil
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse, StreamingResponse
from pydantic import BaseModel

from nucleus.interfaces.contracts import RoleBindingStateRecord, RolePolicyRecord
from nucleus.interfaces.contracts.control_plane_work_items import (
    DecisionProposalRecord,
    DecisionRecord,
)
from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
from nucleus.Z_Microkernel.syscall import DurableMessageBridge, RolePolicyGate
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

from .metrics import get_metrics_collector

# 设置进程标题以便在ps中可见 (P-002 fix)
try:
    import setproctitle
    setproctitle.setproctitle("bos_daemon: API server")
except ImportError:
    pass  # setproctitle未安装，使用默认进程名

_REPO_ROOT = PathResolver.get_root()
_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Load Node Identity (Audit FIX-01)
# ---------------------------------------------------------------------------
_NODE_ID: str = socket.gethostname()
_OLLAMA_URL: str = "http://localhost:11434"

try:
    _id_file = PathResolver.resolve_config("core", "node_identity.json")
    if os.path.exists(_id_file):
        with open(_id_file) as f:
            _id_data = json.load(f)
            _NODE_ID = _id_data.get("node_id", _NODE_ID)
            _OLLAMA_URL = _id_data.get("ollama_url", _OLLAMA_URL)
            _log.info(f"🆔 [Daemon] Loaded identity: {_NODE_ID} (LLM: {_OLLAMA_URL})")
    else:
        _log.warning(f"⚠️ [Daemon] Identity file missing at {_id_file}. Using defaults.")
except (OSError, TypeError, ValueError, json.JSONDecodeError) as e:
    _log.error(f"❌ [Daemon] Failed to load node identity: {e}")

# Apply identity to environment so other components can pick it up
os.environ["OLLAMA_BASE_URL"] = _OLLAMA_URL
os.environ["BOS_NODE_ID"] = _NODE_ID

# ---------------------------------------------------------------------------
# Nucleus imports — guarded so the module degrades gracefully when the full
# SharedBrain nucleus tree is unavailable (e.g. lightweight test environments).
# ---------------------------------------------------------------------------
try:
    from nucleus.Z_Microkernel.mesh.discovery.distributed_discovery import Discovery as _Discovery

    _discovery_available = True
except ImportError:
    _Discovery = None  # type: ignore[assignment,misc]
    _discovery_available = False

try:
    from nucleus.Z_Microkernel.infrastructure.session.session_manager import (
        SessionManager as _SessionManager,
    )

    _session_manager_available = True
except ImportError:
    _SessionManager = None  # type: ignore[assignment,misc]
    _session_manager_available = False

try:
    from nucleus.Z_Microkernel.organs.uri_router import Router as _Router

    _router_available = True
except ImportError:
    _Router = None  # type: ignore[assignment,misc]
    _router_available = False

# ---------------------------------------------------------------------------
# Module-level singletons (initialized lazily or with fallbacks)
# ---------------------------------------------------------------------------
_session_manager: Any = None
_router_instance: Any = None
_discovery_instance: Any = None
_control_plane_bridge: DurableMessageBridge | None = None
_local_worker: Any = None


def _load_session_manager_class() -> Any:
    module = importlib.import_module("nucleus.Z_Microkernel.infrastructure.session.session_manager")
    return module.SessionManager


def _load_router_proxy() -> Any:
    module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
    return module.Router


def _load_discovery_proxy() -> Any:
    module = importlib.import_module("nucleus.Z_Microkernel.mesh.discovery.distributed_discovery")
    return module.Discovery


def _get_session_manager() -> Any:
    global _session_manager
    if _session_manager is not None:
        return _session_manager
    try:
        _session_manager = _load_session_manager_class()()
        return _session_manager
    except (ImportError, AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
        _log.warning(f"⚠️ [Daemon] SessionManager unavailable: {e}")
        return None


def _get_router() -> Any:
    global _router_instance
    if _router_instance is not None:
        return _router_instance
    try:
        _router_instance = _load_router_proxy()
        return _router_instance
    except (ImportError, AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
        _log.warning(f"⚠️ [Daemon] Router unavailable: {e}")
        return None


def _get_discovery() -> Any:
    global _discovery_instance
    if _discovery_instance is not None:
        return _discovery_instance
    try:
        _discovery_instance = _load_discovery_proxy()
        return _discovery_instance
    except (ImportError, AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
        _log.warning(f"⚠️ [Daemon] Discovery subsystem unavailable: {e}")
        return None


def _get_control_plane_bridge() -> DurableMessageBridge:
    global _control_plane_bridge
    if _control_plane_bridge is not None:
        return _control_plane_bridge
    _control_plane_bridge = DurableMessageBridge()
    return _control_plane_bridge

# ---------------------------------------------------------------------------
# Port configuration
# ---------------------------------------------------------------------------
BOS_API_PORT: int = int(os.environ.get("BOS_API_PORT", "7420"))
BOS_MCP_PORT: int = int(os.environ.get("BOS_MCP_PORT", "7421"))

# ---------------------------------------------------------------------------
# Version & startup tracking
# ---------------------------------------------------------------------------
_STARTUP_TIME: float = time.monotonic()


def _load_version() -> str:
    """Read version string from version.json at repo root."""
    try:
        version_file = _REPO_ROOT / "version.json"
        data = json.loads(version_file.read_text())
        return data.get("version", "unknown")
    except (OSError, KeyError, ValueError, json.JSONDecodeError):  # version.json absent or malformed
        return "unknown"


_VERSION: str = _load_version()

# Primary Discovery DB used by the daemon heartbeat
_DISCOVERY_DB: Path = Path(PathResolver.resolve_db("core", "discovery.db"))


def _error_response(
    code: str,
    message: str,
    *,
    component: str,
    hint: str = "",
    retryable: bool = False,
    detail: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "status": "error",
        "message": message,
        "error": {
            "code": code,
            "component": component,
            "message": message,
            "hint": hint,
            "retryable": retryable,
            "detail": detail or {},
        },
    }


def _normalize_error_result(result: dict[str, Any], *, component: str) -> dict[str, Any]:
    if result.get("status") != "error" or "error" in result:
        return result
    message = str(result.get("message", "Unknown error"))
    return _error_response(
        "rpc_dispatch_error",
        message,
        component=component,
        detail={"raw_result": result},
    )


async def _fallback_execution_dispatch(uri: str, params: dict[str, Any]) -> dict[str, Any] | None:
    """Call ExecutionCoordinator directly when execution route registration is degraded."""
    try:
        coordinator = importlib.import_module(
            "organs.D_Execution.organs.execution_coordinator"
        ).Coordinator
        result = coordinator.call(uri, params)
        if inspect.isawaitable(result):
            return await result
        return result
    except (ImportError, AttributeError, TypeError, ValueError, RuntimeError):
        return None


def _record_control_plane_gate_decision(
    *,
    uri: str,
    action: str,
    role_state: RoleBindingStateRecord,
    decision_effect: str,
    decision_reason: str,
    requires_approval: bool,
    approval_type: str,
) -> None:
    target_id = (
        "governance:approval-router"
        if requires_approval
        else f"role:{role_state.get('role_id', 'unknown')}"
    )
    topic = (
        "control_plane.gate.approval_required"
        if requires_approval
        else "control_plane.gate.denied"
    )
    payload = {
        "uri": uri,
        "action": action,
        "role_state": dict(role_state),
        "decision": {
            "effect": decision_effect,
            "reason": decision_reason,
            "requires_approval": requires_approval,
            "approval_type": approval_type,
        },
    }
    _get_control_plane_bridge().stage_delivery(
        source_id="control-plane:daemon-gate",
        target_id=target_id,
        topic=topic,
        payload=payload,
        correlation_id=role_state.get("session_id") or "",
    )


def _maybe_gate_control_plane_execution(
    uri: str,
    params: dict[str, Any],
) -> JSONResponse | dict[str, Any] | None:
    """Apply an optional control-plane role gate for execution URIs.

    The gate is deliberately opt-in: only requests targeting ``bos://execution/*``
    that carry a ``_control_plane`` envelope are evaluated. This preserves
    backwards compatibility for all existing RPC callers.
    """

    if not uri.startswith("bos://execution/"):
        return None

    control_plane = params.pop("_control_plane", None)
    if control_plane is None:
        return None
    if not isinstance(control_plane, dict):
        return _error_response(
            "control_plane_invalid",
            "_control_plane must be an object",
            component="bos_daemon.rpc",
            detail={"uri": uri},
        )

    role_state = control_plane.get("role_state")
    policies = control_plane.get("policies", [])
    action = control_plane.get("action", "call")

    if not isinstance(role_state, dict):
        return _error_response(
            "control_plane_invalid",
            "_control_plane.role_state must be an object",
            component="bos_daemon.rpc",
            detail={"uri": uri},
        )
    if not isinstance(policies, list) or any(not isinstance(policy, dict) for policy in policies):
        return _error_response(
            "control_plane_invalid",
            "_control_plane.policies must be a list of policy objects",
            component="bos_daemon.rpc",
            detail={"uri": uri},
        )
    if not isinstance(action, str) or not action:
        return _error_response(
            "control_plane_invalid",
            "_control_plane.action must be a non-empty string",
            component="bos_daemon.rpc",
            detail={"uri": uri},
        )

    typed_role_state: RoleBindingStateRecord = role_state
    typed_policies: list[RolePolicyRecord] = policies

    gate = RolePolicyGate()
    decision = gate.evaluate(
        typed_role_state,
        typed_policies,
        resource=uri,
        action=action,
    )
    if decision.allowed:
        return None

    try:
        _record_control_plane_gate_decision(
            uri=uri,
            action=action,
            role_state=typed_role_state,
            decision_effect=decision.effect,
            decision_reason=decision.reason,
            requires_approval=decision.requires_approval,
            approval_type=decision.approval_type,
        )
    except (OSError, RuntimeError, TypeError, ValueError, sqlite3.Error) as exc:
        _log.warning("Failed to record control-plane gate decision for %s: %s", uri, exc)

    if decision.requires_approval:
        proposal_id = str(uuid.uuid4())
        now = datetime.now(UTC).isoformat()
        proposal: DecisionProposalRecord = {
            "proposal_id": proposal_id,
            "work_id": f"gate:{uri}",
            "requested_by": role_state.get("current_worker", "unknown"),
            "summary": f"Approval required for {action} on {uri}",
            "created_at": now,
            "payload": {
                "uri": uri,
                "params": dict(params),
                "action": action,
                "role_state": dict(role_state),
            },
            "approval_required": True,
        }
        try:
            _get_control_plane_bridge().stage_delivery(
                source_id="control-plane:daemon-gate",
                target_id="governance:approval-router",
                topic="control_plane.proposals",
                payload=dict(proposal),
                correlation_id=role_state.get("session_id") or "",
            )
        except (OSError, RuntimeError, TypeError, ValueError, sqlite3.Error) as exc:
            _log.warning("Failed to stage approval proposal for %s: %s", uri, exc)

        return JSONResponse(
            status_code=202,
            content={
                "status": "approval_required",
                "proposal_id": proposal_id,
                "approval_type": decision.approval_type,
            },
        )

    return JSONResponse(
        status_code=403,
        content=_error_response(
            "role_policy_denied",
            decision.reason,
            component="bos_daemon.rpc",
            detail={
                "uri": uri,
                "action": action,
                "effect": decision.effect,
                "role_id": role_state.get("role_id"),
            },
        ),
    )

# ---------------------------------------------------------------------------
# Lifespan
# ---------------------------------------------------------------------------


async def heartbeat_loop() -> None:
    """Periodically register this node with the local Discovery DB and trigger system pulses."""
    ego_pulse_counter = 0
    memory_sync_counter = 0
    spore_distill_counter = 0
    is_standalone = False
    while True:
        try:
            cpu = psutil.cpu_percent()
            mem = psutil.virtual_memory().percent
            load = (cpu + mem) / 200.0  # normalise to 0.0–1.0

            caps: dict[str, Any] = {"arch": "mac", "llm_capable": True, "standalone": is_standalone}

            discovery = _get_discovery()
            if discovery is not None:
                try:
                    discovery.register(
                        "bos://test/remote",
                        f"http://localhost:{BOS_API_PORT}",
                        caps,
                        load,
                    )
                except Exception as exc:  # noqa: BLE001
                    _log.debug("Local discovery registration failed: %s", exc)

            router = _get_router()
            if router is not None:
                # [Evolution V4] 检测联邦连通性
                try:
                    p2p_status = await router.call("bos://gateway/p2p/status")
                    is_standalone = p2p_status.get("node_count", 0) == 0
                except Exception:  # noqa: BLE001
                    is_standalone = True

                if is_standalone:
                    _log.debug("📡 [Heartbeat] Running in STANDALONE mode (No peers detected)")
                # [RFC-017] EgoEngine Neural Pulse (每 20 次心跳，即 300 秒触发一次)
                ego_pulse_counter += 1
                if ego_pulse_counter >= 20:
                    ego_pulse_counter = 0
                    try:
                        # 静默触发 EgoEngine，不需要强制，让它自己判断冷却和状态
                        asyncio.create_task(router.call("bos://genesis/ego/spark", {"force": False}))
                    except TimeoutError:
                        _log.warning("⏱️ EgoEngine pulse timed out")
                    except Exception as exc:  # noqa: BLE001
                        _log.warning("⚠️ EgoEngine pulse failed (%s): %s", type(exc).__name__, exc)

                # [RFC-015] Federated Memory Sync (每 40 次心跳，即 600 秒触发一次)
                memory_sync_counter += 1
                if memory_sync_counter >= 40:
                    memory_sync_counter = 0
                    try:
                        _log.info("📡 [Heartbeat] Triggering background Federated Memory Sync...")
                        asyncio.create_task(router.call("bos://memory/fact/sync_trigger"))
                    except TimeoutError:
                        _log.warning("⏱️ Memory Sync pulse timed out")
                    except Exception as exc:  # noqa: BLE001
                        _log.warning("⚠️ Memory Sync pulse failed (%s): %s", type(exc).__name__, exc)

                # [RFC-025] Spore Distillation / Reverse Transcription (每 60 次心跳，即 900 秒触发一次)
                spore_distill_counter += 1
                if spore_distill_counter >= 60:
                    spore_distill_counter = 0
                    try:
                        _log.info("🧬 [Heartbeat] Triggering Autonomous Spore Distillation...")
                        # 默认 EU 阈值为 1000.0，确保只有在“富营养”状态下才进化
                        asyncio.create_task(router.call("bos://genesis/spore/distill", {"eu_threshold": 1000.0}))
                    except TimeoutError:
                        _log.warning("⏱️ Spore Distillation pulse timed out")
                    except Exception as exc:  # noqa: BLE001
                        _log.warning("⚠️ Spore Distillation failed (%s): %s", type(exc).__name__, exc)

        except (OSError, ValueError) as exc:
            _log.warning("⚠️ [Daemon Heartbeat] %s", exc)
        await asyncio.sleep(15)


def _register_rate_limiter() -> None:
    """Wire the D-Immunity PersistentRateLimiter into the nucleus registry (TD-023).

    Uses dynamic import to avoid a nucleus → organs layer violation.
    If the organ is unavailable the daemon continues without rate limiting.
    """
    try:
        mod = importlib.import_module("organs.D_Immunity.organs.persistent_rate_limiter")
        from nucleus.interfaces.rate_limiter import register_rate_limiter  # noqa: PLC0415

        register_rate_limiter(mod.PersistentRateLimiter())
        _log.info("✅ [Daemon] Rate limiter registered (PersistentRateLimiter).")
    except Exception:  # noqa: BLE001
        _log.warning("⚠️ [Daemon] Rate limiter unavailable, running without rate limiting.")


def _start_local_worker() -> Any:
    """Start the local task worker if D-Execution is available.

    Uses dynamic import to avoid a nucleus → organs layer violation.
    If the organ is unavailable the daemon continues without the worker.
    """
    global _local_worker  # noqa: PLW0603
    try:
        mod = importlib.import_module("organs.D_Execution.organs.engine.local_worker")
        LocalWorker = mod.LocalWorker  # noqa: N806
        LocalWorkerConfig = mod.LocalWorkerConfig  # noqa: N806
        db_dir = os.path.join(os.environ.get("BOS_ROOT", "."), "data", "db", "execution")
        os.makedirs(db_dir, exist_ok=True)
        config = LocalWorkerConfig(
            poll_interval=2.0,
            max_concurrent=4,
            task_timeout=120.0,
            db_path=os.path.join(db_dir, "tasks.db"),
        )
        worker = LocalWorker(config)
        asyncio.create_task(worker.start())
        _local_worker = worker
        _log.info("LocalWorker started (db=%s)", config.db_path)
        return worker
    except (ImportError, OSError) as exc:
        _log.debug("LocalWorker not available: %s", exc)
        return None


@asynccontextmanager
async def _lifespan(application: FastAPI):  # noqa: ARG001
    """FastAPI lifespan context — starts the heartbeat task on startup."""
    _register_rate_limiter()
    task = asyncio.create_task(heartbeat_loop())
    worker = _start_local_worker()
    _log.info("🚀 [Daemon] B-OS Heartbeat activated.")
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        if worker:
            await worker.stop()


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------

_OPENAPI_TAGS = [
    {
        "name": "RPC",
        "description": "BOS-URI RPC dispatch endpoints for cross-domain organ calls.",
    },
    {
        "name": "Sessions",
        "description": "Agent session lifecycle: create, retrieve, and manage SOUL-bound sessions.",
    },
    {
        "name": "Health",
        "description": "Liveness, readiness, and status probes for daemon and Kubernetes integrations.",
    },
    {
        "name": "Observability",
        "description": "Prometheus metrics scrape endpoint and real-time SSE event stream.",
    },
    {
        "name": "Governance",
        "description": "Control-plane approval and governance decision endpoints.",
    },
]

app = FastAPI(
    title="SharedBrain B-OS Daemon API",
    description=(
        "Internal RPC gateway for the B-OS multi-agent operating system. "
        "Exposes BOS-URI routing, session management, health checks, "
        "real-time SSE observability, and Prometheus metrics."
    ),
    version=_VERSION,
    openapi_tags=_OPENAPI_TAGS,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=_lifespan,
)

# ---------------------------------------------------------------------------
# OpenTelemetry FastAPI auto-instrumentation (OPS-02)
# ---------------------------------------------------------------------------
try:
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
    FastAPIInstrumentor.instrument_app(app)
    _log.info("OpenTelemetry FastAPI instrumentation enabled")
except ImportError:
    _log.debug("OpenTelemetry FastAPI instrumentation not available")

# ---------------------------------------------------------------------------
# OTel tracer for manual span enrichment
# ---------------------------------------------------------------------------
try:
    from nucleus.Z_Microkernel.infrastructure.bos_daemon.tracing import get_tracer as _get_tracer
    _tracer = _get_tracer()
except (ImportError, AttributeError):  # optional OTel tracing, fall back to no-op
    from nucleus.Z_Microkernel.infrastructure.bos_daemon.tracing import _NoOpTracer
    _tracer = _NoOpTracer()

# ---------------------------------------------------------------------------
# Dashboard router (zero-dependency monitoring UI)
# ---------------------------------------------------------------------------
from nucleus.Z_Microkernel.infrastructure.bos_daemon.dashboard import router as _dashboard_router

app.include_router(_dashboard_router)
_log.info("Dashboard router mounted at /dashboard")

# ---------------------------------------------------------------------------
# Prometheus metrics middleware
# ---------------------------------------------------------------------------


@app.middleware("http")
async def _metrics_middleware(request: Request, call_next):  # type: ignore[no-untyped-def]
    """Track per-route request counts and latency in the MetricsCollector."""
    collector = get_metrics_collector()
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start

    method = request.method
    path = request.url.path
    status_code = str(response.status_code)

    collector.inc(
        "bos_http_requests_total",
        labels={"method": method, "path": path, "status_code": status_code},
    )
    collector.observe(
        "bos_http_request_duration_seconds",
        duration,
        labels={"method": method, "path": path},
    )
    return response


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------


class RpcRequest(BaseModel):
    uri: str
    params: dict[str, Any] = {}
    payload: dict[str, Any] = {}


class SessionCreateRequest(BaseModel):
    soul_data: dict[str, Any]


class ApprovalSubmitRequest(BaseModel):
    proposal_id: str
    decision: Literal["approve", "deny"]
    approver: str
    reason: str


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


async def _dispatch_rpc(req: RpcRequest) -> dict[str, Any]:
    """Forward a ``bos://`` URI call through the organ router."""
    _log.debug("📥 [Daemon] Received RPC: %s", req.uri)
    try:
        router = _get_router()
        if router is None:
            return _error_response(
                "router_unavailable",
                "Router subsystem unavailable",
                component="bos_daemon.rpc",
                hint="Verify ProjectPaths and core nucleus availability.",
            )
        params = dict(req.params or req.payload or {})
        gate_error = _maybe_gate_control_plane_execution(req.uri, params)
        if gate_error is not None:
            return gate_error
        dispatch_result = router.call(req.uri, params)
        result: Any
        if inspect.isawaitable(dispatch_result):
            result = await dispatch_result
        else:
            result = dispatch_result
        if (
            isinstance(result, dict)
            and result.get("status") == "error"
            and req.uri.startswith("bos://execution/")
        ):
            message = str(result.get("message", ""))
            if "Resource '" in message or message.startswith("Failed to resolve URI:"):
                fallback = await _fallback_execution_dispatch(req.uri, params)
                if fallback is not None:
                    result = fallback
        if isinstance(result, dict):
            return _normalize_error_result(result, component="bos_daemon.rpc")
        return result  # type: ignore[return-value]
    except Exception as exc:  # noqa: BLE001
        return _error_response(
            "rpc_dispatch_error",
            str(exc),
            component="bos_daemon.rpc",
            detail={"uri": req.uri},
        )


@app.post(
    "/bos/rpc",
    summary="Execute a BOS-URI RPC call",
    description=(
        "Dispatch a bos:// URI command to the registered organ handler via the URI router. "
        "Returns the handler result as a JSON payload or a structured error frame if the "
        "URI is unregistered, the router is unavailable, or the handler raises."
    ),
    tags=["RPC"],
)
async def rpc_endpoint(req: RpcRequest) -> dict[str, Any]:
    with _tracer.start_as_current_span("bos.rpc_dispatch") as span:
        span.set_attribute("rpc.uri", req.uri)
        return await _dispatch_rpc(req)


@app.post(
    "/call",
    summary="Execute a BOS-URI RPC call (legacy alias)",
    description=(
        "Legacy alias for ``POST /bos/rpc`` retained for backwards compatibility with "
        "older CLI clients and scripts. Accepts the same ``RpcRequest`` body and returns "
        "identical responses. New consumers should use ``/bos/rpc`` instead."
    ),
    tags=["RPC"],
)
async def rpc_endpoint_legacy(req: RpcRequest) -> dict[str, Any]:
    """Legacy RPC alias kept for CLI compatibility."""
    with _tracer.start_as_current_span("bos.rpc_dispatch") as span:
        span.set_attribute("rpc.uri", req.uri)
        span.set_attribute("rpc.legacy_alias", True)
        return await _dispatch_rpc(req)


@app.post(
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
    _log.info("🎭 [Daemon] Creating session for role: %s", role_id)
    with _tracer.start_as_current_span("bos.session_create") as span:
        span.set_attribute("session.role_id", str(role_id or "unknown"))
        try:
            session_manager = _get_session_manager()
            if session_manager is None:
                span.set_attribute("session.error", "session_manager_unavailable")
                return _error_response(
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
            return _error_response(
                "session_create_error",
                str(exc),
                component="bos_daemon.session",
            )


@app.get(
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
    session_manager = _get_session_manager()
    if session_manager is None:
        return _error_response(
            "session_manager_unavailable",
            "SessionManager unavailable",
            component="bos_daemon.session",
        )
    role = session_manager.get_current_role(session_id)
    if role:
        return {"status": "success", "soul": role.soul.__dict__}
    return _error_response(
        "session_not_found",
        "Session not found",
        component="bos_daemon.session",
        detail={"session_id": session_id},
    )


# ---------------------------------------------------------------------------
# Approval submission
# ---------------------------------------------------------------------------


def _retrieve_proposal(proposal_id: str) -> dict[str, Any] | None:
    """Look up a pending approval proposal by ID from the durable message bridge."""
    bridge = _get_control_plane_bridge()
    for record in bridge.list_outbox(source_id="control-plane:daemon-gate"):
        if (
            record.get("topic") == "control_plane.proposals"
            and record.get("payload", {}).get("proposal_id") == proposal_id
        ):
            return record["payload"]
    return None


@app.post(
    "/approval/submit",
    summary="Submit an approval or denial for a pending proposal",
    description=(
        "Resolve a pending control-plane proposal created when an RPC request "
        "triggered a ``require_approval`` gate decision (HTTP 202). "
        "On approval the original request is executed and its result returned. "
        "On denial a rejection record is persisted and the caller receives a "
        "denial acknowledgement."
    ),
    tags=["Governance"],
)
async def approval_submit(req: ApprovalSubmitRequest) -> JSONResponse:
    """Accept or reject a pending approval proposal."""
    proposal_data = _retrieve_proposal(req.proposal_id)
    if proposal_data is None:
        return JSONResponse(
            status_code=404,
            content=_error_response(
                "proposal_not_found",
                f"No pending proposal with id '{req.proposal_id}'",
                component="bos_daemon.approval",
            ),
        )

    bridge = _get_control_plane_bridge()
    now = datetime.now(UTC).isoformat()
    decision_id = str(uuid.uuid4())

    decision_record: DecisionRecord = {
        "decision_id": decision_id,
        "proposal_id": req.proposal_id,
        "work_id": proposal_data.get("work_id", ""),
        "outcome": "approved" if req.decision == "approve" else "rejected",
        "approver": req.approver,
        "reason": req.reason,
        "decided_at": now,
    }

    try:
        bridge.stage_delivery(
            source_id=f"approver:{req.approver}",
            target_id="control-plane:daemon-gate",
            topic="control_plane.decisions",
            payload=dict(decision_record),
        )
    except (OSError, RuntimeError, TypeError, ValueError, sqlite3.Error) as exc:
        _log.warning("Failed to record approval decision: %s", exc)

    if req.decision == "approve":
        original = proposal_data.get("payload", {})
        uri = original.get("uri", "")
        params = original.get("params", {})

        router = _get_router()
        if router is None:
            return JSONResponse(
                status_code=503,
                content=_error_response(
                    "router_unavailable",
                    "Router subsystem unavailable",
                    component="bos_daemon.approval",
                    hint="Verify ProjectPaths and core nucleus availability.",
                ),
            )

        try:
            result = router.call(uri, params)
            if inspect.isawaitable(result):
                result = await result
        except Exception as exc:  # noqa: BLE001
            return JSONResponse(
                status_code=500,
                content=_error_response(
                    "approval_execution_error",
                    str(exc),
                    component="bos_daemon.approval",
                    detail={"uri": uri, "proposal_id": req.proposal_id},
                ),
            )

        return JSONResponse(
            status_code=200,
            content={
                "status": "approved",
                "proposal_id": req.proposal_id,
                "decision_id": decision_id,
                "result": result if isinstance(result, dict) else {"raw": str(result)},
            },
        )

    return JSONResponse(
        status_code=200,
        content={
            "status": "denied",
            "proposal_id": req.proposal_id,
            "decision_id": decision_id,
        },
    )


# ---------------------------------------------------------------------------
# Health-check helpers
# ---------------------------------------------------------------------------


def _check_mcp_server(port: int = BOS_MCP_PORT) -> dict[str, Any]:
    """TCP-probe the MCP server. Returns status healthy or unavailable."""
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1.0):
            return {"status": "healthy", "port": port}
    except (ConnectionRefusedError, OSError, TimeoutError):
        return {"status": "unavailable", "port": port}


def _check_database(db_path: Path = _DISCOVERY_DB) -> dict[str, Any]:
    """Verify SQLite DB existence and run PRAGMA integrity_check."""
    result: dict[str, Any] = {"path": str(db_path)}
    if not db_path.exists():
        result["status"] = "error"
        result["detail"] = "file not found"
        return result
    try:
        result["size_bytes"] = db_path.stat().st_size
        with managed_connection(sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=2.0)) as con:
            rows = con.execute("PRAGMA integrity_check").fetchall()
        ok = len(rows) == 1 and rows[0][0].lower() == "ok"
        result["status"] = "healthy" if ok else "error"
        if not ok:
            result["detail"] = str(rows[:3])
    except (sqlite3.Error, KeyError, AttributeError, OSError) as exc:
        result["status"] = "error"
        result["detail"] = str(exc)
    return result


def _check_workers() -> dict[str, Any]:
    """Return active worker count from the discovery DB.

    In standalone single-node deployments the discovery DB or the
    ``service_nodes`` table may legitimately not exist.  Report these
    cases as *healthy* with ``active_count: 0`` so the overall health
    endpoint does not degrade to "degraded" for normal setups.
    """
    info: dict[str, Any]
    try:
        if not _DISCOVERY_DB.exists():
            info = {
                "status": "healthy",
                "active_count": 0,
                "detail": "standalone mode — no discovery database",
            }
        else:
            with managed_connection(
                sqlite3.connect(f"file:{_DISCOVERY_DB}?mode=ro", uri=True, timeout=2.0)
            ) as con:
                try:
                    row = con.execute(
                        """
                        SELECT COUNT(*)
                        FROM service_nodes
                        WHERE status = 'ALIVE' AND last_seen > ?
                        """,
                        (time.time() - 30.0,),
                    ).fetchone()
                except sqlite3.OperationalError as exc:
                    if "no such table" in str(exc).lower():
                        info = {
                            "status": "healthy",
                            "active_count": 0,
                            "detail": "standalone mode — no worker registry",
                        }
                    else:
                        raise
                else:
                    count = int(row[0]) if row else 0
                    info = {"status": "healthy", "active_count": count}
    except (sqlite3.Error, RuntimeError, AttributeError):
        info = {"status": "healthy", "active_count": 0, "detail": "standalone mode"}

    if _local_worker is not None:
        info["local_worker"] = {
            "running": _local_worker._running,
            "active_tasks": len(_local_worker._tasks),
        }
    return info


def _check_daemon_runtime(uptime_seconds: int) -> dict[str, Any]:
    """Report daemon runtime health based on core serving dependencies."""
    router = _get_router()
    router_status = "ok" if router is not None else "unavailable"
    session_manager = _get_session_manager()
    session_status = "ok" if session_manager is not None else "unavailable"
    status = "healthy" if router is not None and session_manager is not None else "degraded"
    return {
        "status": status,
        "uptime_seconds": uptime_seconds,
        "router": router_status,
        "session_manager": session_status,
    }


def _overall_status(components: dict[str, dict[str, Any]]) -> str:
    """Derive overall health from component statuses."""
    statuses = {v.get("status") for v in components.values()}
    if "error" in statuses:
        return "unhealthy"
    if "degraded" in statuses or "unavailable" in statuses or "unknown" in statuses:
        return "degraded"
    return "healthy"


# ---------------------------------------------------------------------------
# Health endpoints
# ---------------------------------------------------------------------------


@app.get(
    "/health",
    summary="Detailed health check",
    description=(
        "Full component-level liveness probe. Checks the daemon uptime, MCP server TCP "
        "reachability, SQLite discovery-DB integrity, and active worker count. Returns "
        "``healthy``, ``degraded``, or ``unhealthy`` as the top-level status together "
        "with per-component details and system metadata."
    ),
    tags=["Health"],
)
async def health_endpoint() -> dict[str, Any]:
    """Detailed health-check endpoint (P0)."""
    import platform

    with _tracer.start_as_current_span("bos.health_check") as span:
        uptime = int(time.monotonic() - _STARTUP_TIME)
        span.set_attribute("service.name", "bos-daemon")
        span.set_attribute("bos.uptime_seconds", uptime)

        components: dict[str, Any] = {
            "daemon": _check_daemon_runtime(uptime),
            "mcp_server": _check_mcp_server(),
            "database": _check_database(),
            "workers": _check_workers(),
        }

        overall = _overall_status(components)
        span.set_attribute("bos.health_status", overall)
        return {
            "status": overall,
            "version": _VERSION,
            "timestamp": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "components": components,
            "metadata": {
                "python_version": sys.version.split()[0],
                "host": platform.node(),
            },
        }


@app.get(
    "/health/simple",
    summary="Simple liveness probe",
    description=(
        "Lightweight liveness probe designed for Docker ``HEALTHCHECK`` directives and "
        "load-balancer ping checks. Always returns ``{\"status\": \"ok\"}`` in under 50 ms "
        "as long as the process is alive — no subsystem checks are performed."
    ),
    tags=["Health"],
)
async def health_simple() -> dict[str, str]:
    """Lightweight liveness probe — suitable for Docker HEALTHCHECK (< 50 ms)."""
    return {"status": "ok"}


@app.get(
    "/ready",
    summary="Kubernetes readiness probe",
    description=(
        "Readiness probe for Kubernetes ``readinessProbe`` configuration. Returns HTTP 200 "
        "only when the daemon can actually serve traffic: SQLite storage must be accessible "
        "and the URI router must be loaded. Returns HTTP 503 with a ``checks`` breakdown "
        "during startup or when a critical dependency is unavailable."
    ),
    tags=["Health"],
)
async def readiness_endpoint():  # noqa: ANN201
    """K8s readinessProbe — verifies core dependencies are ready to serve traffic.

    Distinct from ``/health`` (liveness): this endpoint returns 503 until the
    daemon can actually accept and route requests (storage accessible, key
    modules loaded).  Kubernetes will hold traffic until this returns 200.
    """
    from fastapi.responses import JSONResponse

    checks: dict[str, str] = {}
    all_ok = True

    # Check 1: SQLite storage accessible
    try:
        with managed_connection(sqlite3.connect(str(_DISCOVERY_DB), timeout=2)) as con:
            con.execute("SELECT 1")
        checks["storage"] = "ok"
    except (sqlite3.Error, KeyError, AttributeError, OSError) as exc:
        checks["storage"] = f"error: {exc}"
        all_ok = False

    # Check 2: Router subsystem loaded
    router = _get_router()
    checks["router"] = "ok" if router is not None else "unavailable"
    if router is None:
        all_ok = False

    # Check 3: Session manager loaded
    session_manager = _get_session_manager()
    checks["session_manager"] = "ok" if session_manager is not None else "unavailable"
    # session_manager being absent is non-fatal for readiness

    if not all_ok:
        return JSONResponse(
            {"status": "not_ready", "checks": checks},
            status_code=503,
        )

    return {"status": "ready", "checks": checks}


@app.get(
    "/status",
    summary="Legacy status snapshot",
    description=(
        "Aggregated status snapshot retained for older CLI clients and dashboard consumers. "
        "Wraps ``/health`` output into a flatter structure. New integrations should prefer "
        "``/health`` for full component detail or ``/health/simple`` for a fast liveness ping."
    ),
    tags=["Health"],
)
async def status_endpoint() -> dict[str, Any]:
    """Legacy status endpoint kept for older CLI/dashboard callers."""
    health = await health_endpoint()
    return {
        "microkernel": {
            "status": health.get("status", "unknown"),
            "version": health.get("version", "unknown"),
        },
        "components": health.get("components", {}),
        "uptime_seconds": health.get("components", {})
        .get("daemon", {})
        .get("uptime_seconds", 0),
        "metadata": health.get("metadata", {}),
    }


# ---------------------------------------------------------------------------
# Metrics placeholder (M3)
# ---------------------------------------------------------------------------


@app.get(
    "/metrics",
    summary="Prometheus metrics",
    description=(
        "Exposes daemon-level Prometheus metrics in the text exposition format (version 0.0.4). "
        "Includes ``bos_http_requests_total``, ``bos_http_request_duration_seconds``, "
        "``bos_daemon_uptime_seconds``, ``bos_workers_active``, and ``bos_eu_balance``. "
        "Intended for scraping by a Prometheus instance or compatible collector."
    ),
    tags=["Observability"],
    response_class=PlainTextResponse,
)
async def metrics_endpoint() -> str:
    """Prometheus metrics endpoint (M3/WS-H — full implementation)."""
    collector = get_metrics_collector()

    # --- Update daemon-level gauges before rendering ---
    uptime = time.monotonic() - _STARTUP_TIME
    collector.set("bos_daemon_uptime_seconds", uptime)

    # Workers from Discovery
    workers_info = _check_workers()
    active = workers_info.get("active_count", 0)
    collector.set("bos_workers_active", float(active))

    # EU balance — read from environment or default sentinel
    try:
        eu_balance = float(os.environ.get("BOS_EU_BALANCE", "0"))
    except ValueError:
        eu_balance = 0.0
    collector.set("bos_eu_balance", eu_balance)

    text = collector.render_prometheus()
    return PlainTextResponse(
        text,
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )


@app.get(
    "/bos/metrics_snapshot",
    summary="Prometheus metrics as JSON (observability enhancement)",
    description="Returns all registered Prometheus metrics in JSON format for dashboards.",
    response_model=dict,
)
async def metrics_snapshot() -> dict[str, Any]:
    """Return the current metrics state as a JSON dict.

    This is an alternative to ``/metrics`` for clients that prefer JSON over
    Prometheus text format (e.g. custom dashboards, Grafana JSON data source).
    """
    collector = get_metrics_collector()

    # Update live gauges
    uptime = time.monotonic() - _STARTUP_TIME
    collector.set("bos_daemon_uptime_seconds", uptime)
    workers_info = _check_workers()
    collector.set("bos_workers_active", float(workers_info.get("active_count", 0)))
    try:
        collector.set("bos_eu_balance", float(os.environ.get("BOS_EU_BALANCE", "0")))
    except ValueError:
        pass

    # Collect all metric values
    snapshot: dict[str, Any] = {
        "uptime_seconds": uptime,
        "timestamp": time.time(),
    }

    # EU metrics
    snapshot["eu"] = {
        "balance": collector.get_value("bos_eu_balance"),
        "spent_total": collector.get_counter_sum("bos_eu_spent_total"),
        "budget_remaining": collector.get_value("bos_eu_budget_remaining"),
    }

    # HTTP metrics
    snapshot["http"] = {
        "requests_total": collector.get_counter_sum("bos_http_requests_total"),
        "p99_latency_s": collector.get_value("bos_rpc_latency_p99_seconds"),
    }

    # Worker metrics
    snapshot["workers"] = {
        "active": collector.get_value("bos_workers_active"),
        "total": collector.get_counter_sum("bos_workers_total"),
    }

    # Health
    snapshot["health"] = {
        "status": "healthy" if collector.get_value("bos_health_status") < 1 else "degraded",
    }

    # Agent task failures
    snapshot["agent_task_failures"] = collector.get_counter_sum("bos_agent_task_failure_total")

    # Alerts
    snapshot["alerts"] = {
        "active_count": collector.get_value("bos_alert_count"),
        "escalation_total": collector.get_counter_sum("bos_alert_escalation_total"),
    }

    # Memory
    snapshot["memory_rss_bytes"] = collector.get_value("process_resident_memory_bytes")

    snapshot["metrics"] = snapshot  # backward-compatible key
    return snapshot


# ---------------------------------------------------------------------------
# SSE Events endpoints (Feature 2 — real-time observability)
# ---------------------------------------------------------------------------

_SSE_HEARTBEAT_INTERVAL: float = 15.0  # seconds between heartbeat comments
_SSE_POLL_INTERVAL: float = 0.1  # non-blocking poll interval


@app.get(
    "/bos/events",
    summary="Real-time SSE event stream (legacy)",
    description=(
        "Server-Sent Events (SSE) stream for real-time agent observability. Each frame is a "
        "JSON-encoded ``BOSEvent`` object: ``{event_type, source, payload, timestamp, event_id}``. "
        "Opens with a ``connected`` handshake event carrying a ``listener_id``. Compatible with "
        "the browser ``EventSource`` API and ``curl --no-buffer``. Degrades gracefully to a "
        "single ``error`` event if the EventBus organ is unavailable. "
        "Prefer ``/events/stream`` for new integrations (adds heartbeat + filter support)."
    ),
    tags=["Observability"],
)
async def sse_events_endpoint(request: Request):
    """Server-Sent Events stream for real-time agent observability (legacy path)."""

    async def event_generator():  # noqa: ANN202
        from nucleus.Z_Microkernel.infrastructure.bos_daemon.event_interface import (
            _load_event_bus_class,
        )

        EventBus = _load_event_bus_class()
        if EventBus is None:
            yield (
                'data: {"event_type": "error", "payload": {"msg": "EventBus unavailable"}}\n\n'
            )
            return

        bus = EventBus.get_instance()
        listener_id = bus.add_listener()
        try:
            yield (
                f"data: {json.dumps({'event_type': 'connected', 'listener_id': listener_id, 'timestamp': time.time()})}\n\n"
            )

            while True:
                if await request.is_disconnected():
                    break
                events = bus.get_events(listener_id)
                for ev in events:
                    frame = {
                        "event_type": ev.event_type,
                        "source": ev.source,
                        "payload": ev.payload,
                        "timestamp": ev.timestamp,
                        "event_id": ev.event_id,
                    }
                    yield f"data: {json.dumps(frame)}\n\n"
                if not events:
                    await asyncio.sleep(_SSE_POLL_INTERVAL)
        except asyncio.CancelledError:
            pass
        finally:
            bus.remove_listener(listener_id)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.get(
    "/events/stream",
    summary="Real-time SSE event stream with heartbeat and filtering",
    description=(
        "Server-Sent Events (SSE) stream for real-time agent observability. "
        "Supports optional ``?filter=<task_id>`` to receive only events for a "
        "specific task. Sends ``:heartbeat`` comments every 15 s to keep the "
        "connection alive through proxies. Opens with a ``connected`` handshake."
    ),
    tags=["Observability"],
)
async def sse_events_stream_endpoint(
    request: Request,
    filter: str | None = None,  # noqa: A002
):
    """Enhanced SSE stream with heartbeat keep-alive and task_id filtering.

    Query params:
        filter: Optional task_id. When set, only events whose
                ``payload.task_id`` matches are forwarded to the client.
    """

    async def event_generator():  # noqa: ANN202
        from nucleus.Z_Microkernel.infrastructure.bos_daemon.event_interface import (
            _load_event_bus_class,
        )

        EventBus = _load_event_bus_class()
        if EventBus is None:
            yield 'data: {"event_type": "error", "payload": {"msg": "EventBus unavailable"}}\n\n'
            return

        bus = EventBus.get_instance()
        listener_id = bus.add_listener()
        try:
            yield (
                f"data: {json.dumps({'event_type': 'connected', 'listener_id': listener_id, 'timestamp': time.time()})}\n\n"
            )

            last_heartbeat = time.monotonic()
            while True:
                if await request.is_disconnected():
                    break

                events = bus.get_events(listener_id)
                for ev in events:
                    if filter and ev.payload.get("task_id") != filter:
                        continue
                    frame = {
                        "event_type": ev.event_type,
                        "source": ev.source,
                        "payload": ev.payload,
                        "timestamp": ev.timestamp,
                        "event_id": ev.event_id,
                    }
                    yield f"data: {json.dumps(frame)}\n\n"

                now = time.monotonic()
                if now - last_heartbeat >= _SSE_HEARTBEAT_INTERVAL:
                    yield ":heartbeat\n\n"
                    last_heartbeat = now

                if not events:
                    await asyncio.sleep(_SSE_POLL_INTERVAL)
        except asyncio.CancelledError:
            pass
        finally:
            bus.remove_listener(listener_id)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.get(
    "/bos/events/status",
    summary="EventBus health and listener count",
    description=(
        "Returns the current EventBus availability status and the number of active SSE "
        "listeners. Use this before opening an ``/bos/events`` stream to confirm the "
        "EventBus organ is loaded. Returns ``{\"listeners\": 0, \"status\": \"unavailable\"}`` "
        "if the organ failed to import."
    ),
    tags=["Observability"],
)
async def sse_status_endpoint() -> dict:
    """Return EventBus health: active listener count and availability status.

    Returns:
        JSON with ``listeners`` (int) and ``status`` ("active" | "unavailable").
    """
    from nucleus.Z_Microkernel.infrastructure.bos_daemon.event_interface import (
        _load_event_bus_class,
    )

    EventBus = _load_event_bus_class()
    if EventBus is None:
        return {"listeners": 0, "status": "unavailable"}
    bus = EventBus.get_instance()
    return {"listeners": bus.listener_count(), "status": "active"}


# ---------------------------------------------------------------------------
# Entry-point (development only — use uvicorn in production)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=BOS_API_PORT)
