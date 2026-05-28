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

"""B-OS Daemon FastAPI application layer — **thin orchestrator**.

Owns shared state (singletons, getters, error helpers, port config) and the
FastAPI ``app`` instance.  Endpoint handlers live in sub-modules:

* ``rpc_dispatcher``   — RPC dispatch + session endpoints
* ``control_plane``    — governance / approval gate
* ``health_controller`` — health checks, heartbeat, metrics, SSE

Nucleus imports (Discovery, SessionManager, Router) are loaded lazily and
guarded with ``try/except`` so the module can be imported — and its
TestClient exercised — even in environments where the full nucleus tree is
not present.
"""

import asyncio
import importlib
import json
import logging
import os
import socket
import threading
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
from nucleus.Z_Microkernel.interfaces.domain_registry import DomainRegistry
from nucleus.Z_Microkernel.syscall import DurableMessageBridge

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
_LIFESPAN_SHUTDOWN_TIMEOUT_SECONDS: float = float(
    os.environ.get("BOS_DAEMON_SHUTDOWN_TIMEOUT_SECONDS", "5.0")
)


def _load_version() -> str:
    """Read version string from version.json at repo root."""
    try:
        version_file = _REPO_ROOT / "version.json"
        data = json.loads(version_file.read_text())
        return data.get("version", "unknown")
    except (
        OSError,
        KeyError,
        ValueError,
        json.JSONDecodeError,
    ):  # version.json absent or malformed
        return "unknown"


_VERSION: str = _load_version()

# Primary Discovery DB used by the daemon heartbeat
_DISCOVERY_DB: Path = Path(PathResolver.resolve_core_db("discovery.db"))


def _error_response(
    code: str,
    message: str,
    *,
    component: str,
    hint: str = "",
    retryable: bool = False,
    detail: dict[str, Any] | None = None,
) -> dict[str, Any]:
    detail_payload = detail or {}
    return {
        "status": "error",
        "code": code,
        "message": message,
        "component": component,
        "detail": detail_payload,
        "hint": hint,
        "retryable": retryable,
        "severity": "error",
        "error": {
            "code": code,
            "component": component,
            "message": message,
            "hint": hint,
            "retryable": retryable,
            "detail": detail_payload,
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


# ---------------------------------------------------------------------------
# SSE constants — defined here so tests can patch via api._SSE_HEARTBEAT_INTERVAL.
# The health_controller reads them via ``_api._SSE_HEARTBEAT_INTERVAL``.
# ---------------------------------------------------------------------------
_SSE_HEARTBEAT_INTERVAL: float = 15.0  # seconds between heartbeat comments
_SSE_POLL_INTERVAL: float = 0.1  # non-blocking poll interval

# ---------------------------------------------------------------------------
# Lifespan helpers
# ---------------------------------------------------------------------------


def _register_rate_limiter() -> None:
    """Wire the D-Immunity PersistentRateLimiter via DomainRegistry (TD-023).

    If the organ has not registered the rate limiter the daemon continues
    without rate limiting.
    """
    try:
        limiter = DomainRegistry.get_symbol("PersistentRateLimiter")
        if limiter is None:
            _log.warning("⚠️ [Daemon] Rate limiter not registered in DomainRegistry.")
            return
        from nucleus.Z_Spore.interfaces.rate_limiter import register_rate_limiter  # noqa: PLC0415

        register_rate_limiter(limiter())
        _log.info("✅ [Daemon] Rate limiter registered (PersistentRateLimiter).")
    except Exception:  # noqa: BLE001
        _log.warning("⚠️ [Daemon] Rate limiter unavailable, running without rate limiting.")


def _start_local_worker() -> Any:
    """Start the local task worker if D-Execution is available.

    Resolves via DomainRegistry. If the organ has not registered
    the worker the daemon continues without it.
    """
    global _local_worker  # noqa: PLW0603
    try:
        LocalWorker = DomainRegistry.get_symbol("LocalWorker")  # noqa: N806
        LocalWorkerConfig = DomainRegistry.get_symbol("LocalWorkerConfig")  # noqa: N806
        if LocalWorker is None or LocalWorkerConfig is None:
            _log.warning("⚠️ [Daemon] LocalWorker not registered in DomainRegistry.")
            return None

        # Resolve the canonical execution DB path via PathResolver,
        # falling back to os.environ / default for edge cases.
        try:
            from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

            db_path = PathResolver.resolve_db("execution", "tasks.db")
            db_dir = os.path.dirname(db_path)
        except ImportError:
            db_dir = os.path.join(os.environ.get("BOS_ROOT", "."), "data", "db", "execution")
            db_path = os.path.join(db_dir, "tasks.db")
        os.makedirs(db_dir, exist_ok=True)
        config = LocalWorkerConfig(
            poll_interval=2.0,
            max_concurrent=4,
            task_timeout=120.0,
            db_path=db_path,
        )
        worker = LocalWorker(config)
        asyncio.create_task(worker.start())
        _local_worker = worker
        _log.info("LocalWorker started (db=%s)", config.db_path)
        return worker
    except (ImportError, OSError) as exc:
        _log.debug("LocalWorker not available: %s", exc)
        return None


# ---------------------------------------------------------------------------
# Phase 2: InternalLlmWorker (background thread)
# ---------------------------------------------------------------------------

_llm_worker_ref: dict[str, Any] = {}

# ---------------------------------------------------------------------------
# Phase 3: Hatcher (swarm worker spawning singleton)
# ---------------------------------------------------------------------------

_hatcher_ref: dict[str, Any] = {}


def _start_hatcher() -> None:
    """Start the Hatcher singleton for on-demand swarm worker hatching.

    Loaded lazily so the daemon degrades gracefully when D-Execution is
    unavailable (e.g. partial installations or lightweight test environments).
    Also starts the SwarmWatchdog background thread for auto-heal.
    """
    try:
        Hatcher = DomainRegistry.get_symbol("Hatcher")

        if Hatcher is None:
            _log.warning("⚠️ [Daemon] Hatcher not registered in DomainRegistry.")
            return
        try:
            hatcher = Hatcher()
        except Exception:  # noqa: BLE001 — Hatcher constructor may fail for env reasons
            _log.warning("⚠️ [Daemon] Hatcher failed to instantiate.")
            return
        _hatcher_ref["instance"] = hatcher
        _log.info(
            "🧬 [Phase 3] Hatcher initialised — ready for on-demand swarm hatching."
        )

        # Start the lifecycle watchdog
        try:
            from .swarm_lifecycle import SwarmWatchdog

            watchdog = SwarmWatchdog(hatcher)
            watchdog.start()
            _hatcher_ref["watchdog"] = watchdog
            _log.info("🛡️ [Phase 3] SwarmWatchdog started.")
        except ImportError as exc:
            _log.warning("SwarmWatchdog unavailable: %s", exc)
    except ImportError as exc:
        _log.warning("Hatcher unavailable: %s", exc)
    except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
        _log.error("Failed to initialise Hatcher: %s", exc)


def _get_hatcher() -> Any:
    """Return the Hatcher singleton, or None if not started."""
    return _hatcher_ref.get("instance")


def _start_llm_worker() -> None:
    """Start the InternalLlmWorker in a background daemon thread.

    Registers with SynapseRegistry for discoverability and polls the
    MCP bridge for tasks. Uses InferenceOracle for LLM inference with
    multi-provider fallback (Anthropic → OpenAI → Gemini → Mock).
    """
    try:
        InternalLlmWorker = DomainRegistry.get_symbol("InternalLlmWorker")
        if InternalLlmWorker is None:
            _log.warning("⚠️ [Daemon] InternalLlmWorker not registered in DomainRegistry.")
            return

        worker = InternalLlmWorker(
            agent_id="internal_llm_01",
            persona="BOS internal LLM assistant with multi-provider fallback.",
            capabilities=["llm.*", "text.process", "code.review", "analysis.*"],
        )
        worker.current_eu = 5000.0

        def _run_llm_loop() -> None:
            _log.info("🧠 [Phase 2] InternalLlmWorker thread starting...")
            try:
                worker.run()
            except (KeyboardInterrupt, SystemExit):
                pass
            except Exception:  # noqa: BLE001
                _log.exception("InternalLlmWorker thread exited")

        t = threading.Thread(target=_run_llm_loop, name="bos-llm-worker", daemon=True)
        t.start()
        _llm_worker_ref["thread"] = t
        _llm_worker_ref["worker"] = worker
        _log.info(
            "🧠 [Phase 2] InternalLlmWorker started (agent=%s, capabilities=%s)",
            worker.agent_id, worker.capabilities,
        )
    except ImportError as exc:
        _log.warning("InternalLlmWorker unavailable: %s", exc)
    except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
        _log.error("Failed to start InternalLlmWorker: %s", exc)


def _stop_llm_worker() -> None:
    """Stop the internal LLM worker thread and clear its singleton refs."""
    worker = _llm_worker_ref.get("worker")
    thread = _llm_worker_ref.get("thread")

    stop_event = getattr(worker, "_stop_event", None)
    if stop_event is not None and hasattr(stop_event, "set"):
        stop_event.set()

    if thread is not None and hasattr(thread, "join"):
        thread.join(timeout=_LIFESPAN_SHUTDOWN_TIMEOUT_SECONDS)
        if hasattr(thread, "is_alive") and thread.is_alive():
            _log.warning(
                "⚠️ [Daemon] internal llm worker shutdown timed out after %.2fs",
                _LIFESPAN_SHUTDOWN_TIMEOUT_SECONDS,
            )

    shutdown = getattr(worker, "shutdown", None)
    if callable(shutdown):
        try:
            shutdown()
        except Exception as exc:  # noqa: BLE001
            _log.warning("⚠️ [Daemon] internal llm worker shutdown failed: %s", exc)

    _llm_worker_ref.clear()


def _stop_hatcher_stack() -> None:
    """Stop watchdog, standby workers, and hatcher in a bounded, ordered way."""
    watchdog = _hatcher_ref.get("watchdog")
    if watchdog is not None:
        try:
            watchdog.stop()
        except Exception as exc:  # noqa: BLE001
            _log.warning("⚠️ [Daemon] swarm watchdog shutdown failed: %s", exc)

    try:
        from .swarm import stop_swarm_standby_workers

        stop_swarm_standby_workers()
    except ImportError as exc:
        _log.debug("Swarm standby workers unavailable during shutdown: %s", exc)
    except Exception as exc:  # noqa: BLE001
        _log.warning("⚠️ [Daemon] swarm standby shutdown failed: %s", exc)

    hatcher = _hatcher_ref.get("instance")
    if hatcher is not None:
        shutdown = getattr(hatcher, "shutdown", None)
        if callable(shutdown):
            try:
                shutdown()
            except Exception as exc:  # noqa: BLE001
                _log.warning("⚠️ [Daemon] hatcher shutdown failed: %s", exc)

    _hatcher_ref.clear()


async def _cancel_task_with_timeout(task: asyncio.Task[Any] | None, *, name: str) -> None:
    """Cancel a background task without letting shutdown hang forever."""
    if task is None or task.done():
        return

    task.cancel()
    try:
        # Shield the awaited handle so timeout remains bounded even when the
        # task suppresses cancellation and keeps running.
        await asyncio.wait_for(
            asyncio.shield(task),
            timeout=_LIFESPAN_SHUTDOWN_TIMEOUT_SECONDS,
        )
    except TimeoutError:
        _log.warning(
            "⚠️ [Daemon] %s shutdown timed out after %.2fs",
            name,
            _LIFESPAN_SHUTDOWN_TIMEOUT_SECONDS,
        )
    except asyncio.CancelledError:
        pass


async def _stop_worker_with_timeout(worker: Any) -> None:
    """Stop the local worker with a bounded shutdown deadline."""
    stop_task = asyncio.create_task(worker.stop(), name="bos-daemon-local-worker-stop")
    try:
        await asyncio.wait_for(
            asyncio.shield(stop_task),
            timeout=_LIFESPAN_SHUTDOWN_TIMEOUT_SECONDS,
        )
    except (TimeoutError, asyncio.CancelledError):
        _log.warning(
            "⚠️ [Daemon] local worker shutdown timed out after %.2fs",
            _LIFESPAN_SHUTDOWN_TIMEOUT_SECONDS,
        )


def _start_heartbeat_task() -> asyncio.Task[Any]:
    """Create the daemon heartbeat task via a narrow indirection for testing."""
    return asyncio.create_task(heartbeat_loop(), name="bos-daemon-heartbeat")


def _resolve_metrics_db_path() -> str:
    """Return the stable counter snapshot path for daemon metrics persistence."""
    root = Path(os.environ["BOS_ROOT"]).absolute() if os.environ.get("BOS_ROOT") else PathResolver.get_root()
    return str(root / "data" / "metrics" / "counters.db")


@asynccontextmanager
async def _lifespan(application: FastAPI):  # noqa: ARG001
    """FastAPI lifespan context — starts the heartbeat task on startup."""
    global _local_worker  # noqa: PLW0603
    _register_rate_limiter()
    # Restore persisted counters from disk
    try:
        metrics_db = _resolve_metrics_db_path()
        _log.info("📊 [Metrics] restoring from %s", metrics_db)
        restored = get_metrics_collector().restore(metrics_db)
        _log.info("📊 [Metrics] restored %d counter rows", restored)
    except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as exc:
        _log.debug("Metrics restore skipped: %s", exc)

    task = _start_heartbeat_task()
    worker = _start_local_worker()
    _start_llm_worker()
    _start_hatcher()
    # Start swarm standby workers (process pool + CLI avatars)
    try:
        from .swarm import start_swarm_standby_workers

        start_swarm_standby_workers()
    except ImportError as exc:
        _log.debug("Swarm standby workers unavailable: %s", exc)
    _log.info("🚀 [Daemon] B-OS Heartbeat activated.")
    try:
        yield
    finally:
        await _cancel_task_with_timeout(task, name="heartbeat")
        # Persist counters before shutdown
        try:
            metrics_db = _resolve_metrics_db_path()
            get_metrics_collector().persist(metrics_db)
            _log.info("📊 [Metrics] persisted to %s", metrics_db)
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as exc:
            _log.debug("Metrics persist skipped: %s", exc)
        _stop_hatcher_stack()
        _stop_llm_worker()
        if worker:
            await _stop_worker_with_timeout(worker)
            _local_worker = None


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
    title="SharedBrain B-OS API v1",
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
# Sub-module routers (extracted concerns)
# ---------------------------------------------------------------------------
from .control_plane import router as _control_plane_router  # noqa: E402
from .health_controller import router as _health_router  # noqa: E402
from .rpc_dispatcher import router as _rpc_router  # noqa: E402

app.include_router(_rpc_router)
app.include_router(_control_plane_router)
app.include_router(_health_router)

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
# Backward-compatibility re-exports
# ---------------------------------------------------------------------------
from .control_plane import ApprovalSubmitRequest  # noqa: E402, F401
from .health_controller import (  # noqa: E402, F401
    _check_daemon_runtime,
    _check_database,
    _check_mcp_server,
    _check_workers,
    _overall_status,
    heartbeat_loop,
    sse_events_stream_endpoint,
)
from .rpc_dispatcher import RpcRequest, SessionCreateRequest  # noqa: E402, F401

# ---------------------------------------------------------------------------
# Entry-point (development only — use uvicorn in production)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=BOS_API_PORT)
