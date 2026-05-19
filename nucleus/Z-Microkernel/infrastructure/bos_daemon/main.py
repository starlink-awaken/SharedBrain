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
# Main ≡ Module
# 内涵 ≝ {Main}
# 外延 ≝ {e | e ∈ Bos_daemon ∧ implements(e, Main)}
# 功能 ⊢ {Init_Main, Execute_Main, Validate_Main}
# =============================================================================

"""B-OS Daemon main entry-point.

Runs the core daemon loop and exposes lightweight HTTP health/metrics endpoints
on BOS_HEALTH_PORT (default 8080) so orchestrators (Kubernetes, Nomad, Docker
Compose health-checks) can probe liveness, readiness, and Prometheus metrics.

Architecture decision: we use Python's built-in http.server wrapped in a daemon
thread so we add zero new runtime dependencies.  FastAPI/uvicorn is already a
project dependency but would be over-kill for a three-route health server.
"""

import importlib
import json
import logging
import os
import signal
import sys
import threading
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    pass

# OTel tracing — optional; falls back to NoOp if SDK not installed (OPS-OTel-01)
try:
    from .tracing import init_tracer as _init_tracer
except ImportError:
    from nucleus.Z_Microkernel.infrastructure.bos_daemon.tracing import (  # type: ignore[no-redef]
        init_tracer as _init_tracer,
    )

# ---------------------------------------------------------------------------
# Logging — structured JSON via logging_config (OPS-03)
# ---------------------------------------------------------------------------
try:
    from nucleus.Z_Spore.interfaces.logging_config import setup_logging as _setup_logging

    _bos_log_level = os.environ.get("BOS_LOG_LEVEL", "INFO")
    _log = _setup_logging("bos_daemon", level=_bos_log_level, json_output=True)
except ImportError:
    # Fallback: structured JSON formatter (no external deps required) — OPS-03
    class _JSONFormatter(logging.Formatter):
        def format(self, record: logging.LogRecord) -> str:  # type: ignore[override]
            return json.dumps(
                {
                    "schema_version": "1.0",
                    "time": self.formatTime(record),
                    "level": record.levelname,
                    "name": record.name,
                    "message": record.getMessage(),
                }
            )

    _handler = logging.StreamHandler()
    _handler.setFormatter(_JSONFormatter())
    _fallback_level = getattr(
        logging, os.environ.get("BOS_LOG_LEVEL", "INFO").upper(), logging.INFO
    )
    logging.root.setLevel(_fallback_level)
    logging.root.addHandler(_handler)
    _log = logging.getLogger("bos_daemon")

# ---------------------------------------------------------------------------
# Version — read from version.json at repository root
# ---------------------------------------------------------------------------
_REPO_ROOT = Path(__file__).parent.parent
_VERSION = "unknown"
try:
    _version_data = json.loads((_REPO_ROOT / "version.json").read_text())
    _VERSION = _version_data.get("version", "unknown")
except (OSError, json.JSONDecodeError, ValueError):
    pass

# ---------------------------------------------------------------------------
# Startup timestamp
# ---------------------------------------------------------------------------
_startup_time: float = time.time()


def _env_flag_enabled(name: str) -> bool:
    """Return True only for explicit truthy environment flag values."""
    value = os.environ.get(name)
    if value is None:
        return False
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _load_optional_attr(module_path: str, attr_name: str) -> Any | None:
    """Resolve an optional symbol from an organ module."""
    try:
        module = importlib.import_module(module_path)
    except ImportError:
        return None
    return getattr(module, attr_name, None)


def _load_llm_provider_components() -> tuple[type[Any], type[Any], type[Any] | None] | None:
    """Resolve LLM provider types behind a single kernel-side seam."""
    llm_config_cls = _load_optional_attr("organs.D_Execution.organs.llm_provider", "LLMConfig")
    llm_provider_factory_cls = _load_optional_attr(
        "organs.D_Execution.organs.llm_provider",
        "LLMProviderFactory",
    )
    if llm_config_cls is None or llm_provider_factory_cls is None:
        return None

    mock_provider_cls = _load_optional_attr(
        "organs.D_Execution.organs.engine.mock_provider",
        "LocalMockProvider",
    )
    return llm_config_cls, llm_provider_factory_cls, mock_provider_cls


def _create_arterial_orchestrator() -> Any | None:
    """Instantiate the optional D-Execution orchestrator lazily."""
    orchestrator_cls = _load_optional_attr(
        "organs.D_Execution.organs.agent_orchestrator",
        "ArterialOrchestrator",
    )
    if orchestrator_cls is None:
        return None
    return orchestrator_cls()

# ---------------------------------------------------------------------------
# In-process metrics registry
# ---------------------------------------------------------------------------


class _Metrics:
    """Simple thread-safe in-process metrics counter.

    Exposes a tiny Prometheus-compatible text format via /metrics.
    """

    def __init__(self) -> None:
        self._counters: Counter[str] = Counter()
        self._gauges: dict[str, float] = {}
        self._lock = threading.Lock()

    def increment(self, name: str, value: int = 1, labels: dict | None = None) -> None:
        """Increment a named counter (optionally labelled)."""
        key = name
        if labels:
            key += "_" + "_".join(f"{k}_{v}" for k, v in sorted(labels.items()))
        with self._lock:
            self._counters[key] += value

    def gauge(self, name: str, value: float) -> None:
        """Set a named gauge to *value*."""
        with self._lock:
            self._gauges[name] = value

    def snapshot(self) -> dict:
        """Return a deep copy of current counter/gauge state."""
        with self._lock:
            return {
                "counters": dict(self._counters),
                "gauges": dict(self._gauges),
            }

    def prometheus_text(self) -> str:
        """Render current metrics in Prometheus text exposition format."""
        uptime = time.time() - _startup_time
        lines: list[str] = [
            "# HELP bos_uptime_seconds Daemon uptime in seconds",
            "# TYPE bos_uptime_seconds gauge",
            f"bos_uptime_seconds {uptime:.1f}",
            "# HELP bos_info Build information",
            "# TYPE bos_info gauge",
            f'bos_info{{version="{_VERSION}"}} 1',
        ]
        with self._lock:
            if self._counters:
                lines += [
                    "",
                    "# HELP bos_counter_total Internal event counters",
                    "# TYPE bos_counter_total counter",
                ]
                for name, val in sorted(self._counters.items()):
                    lines.append(f'bos_counter_total{{name="{name}"}} {val}')
            if self._gauges:
                lines += [
                    "",
                    "# HELP bos_gauge Internal gauges",
                    "# TYPE bos_gauge gauge",
                ]
                for name, val in sorted(self._gauges.items()):
                    lines.append(f'bos_gauge{{name="{name}"}} {val}')
        return "\n".join(lines) + "\n"


# Module-level singleton — import and use anywhere:
#   from bos_daemon.main import metrics
#   metrics.increment("requests_total")
metrics = _Metrics()

# ---------------------------------------------------------------------------
# Subsystem readiness checks
# ---------------------------------------------------------------------------

# DI container support — lazy fallback to module-level singletons
try:
    from nucleus.Z_Microkernel.infrastructure.di_container import get_container

    _di_container = get_container()
    _USE_DI = True
except ImportError:
    _USE_DI = False

_health_checks: dict[str, bool] = {}


def _get_health_checks() -> dict[str, bool]:
    """获取健康检查字典 - DI容器兼容层"""
    if _USE_DI:
        try:
            return _di_container.resolve(dict)  # type: ignore
        except Exception:  # noqa: BLE001
            pass
    return _health_checks


def _check_registry_ready() -> bool:
    """Return True when the synapse registry subsystem is available."""
    checks = _get_health_checks()
    return checks.get("synapse_registry", True)


def _check_config_loaded() -> bool:
    """Return True when daemon configuration has been loaded."""
    checks = _get_health_checks()
    return checks.get("config_loaded", True)


# ---------------------------------------------------------------------------
# HTTP health server
# ---------------------------------------------------------------------------


class _HealthHandler(BaseHTTPRequestHandler):
    """Minimal HTTP handler for /health, /ready, and /metrics endpoints."""

    # Suppress default request log (we handle it ourselves)
    def log_message(self, fmt: str, *args: object) -> None:  # noqa: D401
        pass

    def _send_json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload, indent=2).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_text(self, code: int, text: str) -> None:
        body = text.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        metrics.increment("health_requests_total", labels={"path": self.path})

        if self.path == "/health":
            self._send_json(
                200,
                {
                    "status": "ok",
                    "uptime_seconds": round(time.time() - _startup_time, 1),
                    "version": _VERSION,
                },
            )

        elif self.path == "/ready":
            checks = {
                "synapse_registry": _check_registry_ready(),
                "config_loaded": _check_config_loaded(),
            }
            all_ready = all(checks.values())
            self._send_json(
                200 if all_ready else 503,
                {
                    "status": "ready" if all_ready else "not_ready",
                    "checks": checks,
                },
            )

        elif self.path == "/metrics":
            self._send_text(200, metrics.prometheus_text())

        else:
            self._send_json(404, {"error": "not found", "path": self.path})


def _start_health_server(port: int) -> tuple[HTTPServer, threading.Thread] | None:
    """Start the HTTP health server in a background daemon thread.

    Returns the Thread on success, or None if the port is already in use
    (e.g. another daemon instance is running — we log a warning and continue).
    """
    try:
        server = HTTPServer(("0.0.0.0", port), _HealthHandler)
    except OSError as exc:
        _log.warning(
            "Health server could not bind to port %d (%s) — skipping health endpoints",
            port,
            exc,
        )
        return None

    def _serve() -> None:
        server.serve_forever()

    thread = threading.Thread(target=_serve, name="bos-health-server", daemon=True)
    thread.start()
    _log.info("Health endpoints available at http://0.0.0.0:%d/health", port)
    _log.info("Readiness probe  available at http://0.0.0.0:%d/ready", port)
    _log.info("Prometheus metrics available at http://0.0.0.0:%d/metrics", port)
    return server, thread


def _start_api_server() -> threading.Thread | None:
    """Start the FastAPI RPC server in a background daemon thread.

    Returns the Thread on success, or None if uvicorn is not available.
    """
    try:
        import uvicorn
    except ImportError:
        _log.warning("uvicorn not available — API server disabled")
        return None

    api_port = int(os.environ.get("BOS_API_PORT", "7420"))

    def _serve() -> None:
        # Uvicorn runs in its own process group for clean shutdown
        config = uvicorn.Config(
            "nucleus.Z_Microkernel.infrastructure.bos_daemon.api:app",
            host="0.0.0.0",
            port=api_port,
            log_level="warning",
            access_log=False,
        )
        server = uvicorn.Server(config)
        server.run()

    thread = threading.Thread(target=_serve, name="bos-api-server", daemon=True)
    thread.start()
    _log.info("RPC API available at http://0.0.0.0:%d", api_port)
    return thread


# ---------------------------------------------------------------------------
# Core daemon loop
# ---------------------------------------------------------------------------


class BosDaemon:
    """Main B-OS daemon.

    Responsibilities:
    - Start HTTP health/metrics server
    - Run core event loop
    - Handle graceful shutdown on SIGTERM / SIGINT
    """

    def __init__(self) -> None:
        self._running = False
        self._health_server: HTTPServer | None = None
        self._health_thread: threading.Thread | None = None
        self._swarm_started = False
        self._shutdown_requested = False

    def start(self) -> None:
        """Initialise subsystems and enter the main loop."""
        _log.info("B-OS Daemon v%s starting…", _VERSION)

        # --- [RFC-034] 启动 Prometheus 监控暴露层 ---
        exporter_cls = _load_optional_attr(
            "organs.D_Monitoring.organs.grafana_exporter",
            "GrafanaExporter",
        )
        if exporter_cls is not None:
            exporter = exporter_cls.get_instance(
                port=int(os.environ.get("BOS_PROMETHEUS_PORT", "9090"))
            )
            exporter.start()
        else:
            _log.warning("⚠️ [Daemon] GrafanaExporter unavailable (monitoring skipped)")

        # Initialise OpenTelemetry tracing (OPS-OTel-01)
        # NoOp fallback if opentelemetry-sdk is not installed
        self._tracer = _init_tracer(service_name="sharedbrain-bos")
        _log.debug("Tracer ready: %s", type(self._tracer).__name__)

        # Mark config as loaded (real implementation would load YAML/env)
        checks = _get_health_checks()
        checks["config_loaded"] = True

        # Start health server
        port = int(os.environ.get("BOS_HEALTH_PORT", "8080"))
        health_server = _start_health_server(port)
        if health_server is not None:
            self._health_server, self._health_thread = health_server

        # Start FastAPI RPC server in background thread
        self._api_thread = _start_api_server()

        # Initialize swarm workers (hybrid mode: API-driven + CLI-avatar)
        try:
            from .swarm import start_swarm_standby_workers

            start_swarm_standby_workers()
            self._swarm_started = True
            _log.info("✅ Swarm standby workers initialized")
        except (RuntimeError, OSError) as exc:
            _log.warning("⚠️ Failed to initialize swarm workers: %s", exc)

        # Initialize InferenceOracle with LLM providers
        self._init_inference_oracle()

        # Mark synapse registry as ready
        checks["synapse_registry"] = True

        self._running = True
        _log.info("B-OS Daemon running. Press Ctrl-C to stop.")
        metrics.increment("daemon_starts_total")

        self._loop()

    def _init_inference_oracle(self) -> None:
        """Initialize InferenceOracle with LLM providers from environment."""
        try:
            from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle

            components = _load_llm_provider_components()
            if components is None:
                _log.warning("⚠️ InferenceOracle initialization skipped: LLM provider types unavailable")
                return
            LLMConfig, LLMProviderFactory, LocalMockProvider = components

            oracle = InferenceOracle.get_instance()
            factory = LLMProviderFactory()

            # Get config from environment
            api_key = os.environ.get("BOS_LLM_KEY") or os.environ.get("OPENAI_API_KEY", "")
            base_url = os.environ.get("BOS_LLM_BASE_URL", "https://longcat.chat")
            model = os.environ.get("BOS_LLM_MODEL", "gpt-4o")
            provider_name = os.environ.get("LLM_PROVIDER", "longcat")

            # Register primary provider (longcat/openai)
            if api_key:
                config = LLMConfig(
                    provider=provider_name,
                    model=model,
                    api_key=api_key,
                    base_url=base_url,
                    timeout=60,
                )
                provider = factory.create(provider_name, config)
                oracle.register_provider("primary", provider, priority=10)
                _log.info(
                    f"🔮 InferenceOracle: Registered primary provider '{provider_name}' with model '{model}'"
                )

            # Register fallback provider (ollama)
            ollama_url = os.environ.get("BOS_OLLAMA_URL", "http://localhost:11434")
            ollama_model = os.environ.get("BOS_OLLAMA_MODEL", "qwen3.5:4b")
            ollama_config = LLMConfig(
                provider="ollama",
                model=ollama_model,
                base_url=ollama_url,
                timeout=120,
            )
            ollama_provider = factory.create("ollama", ollama_config)
            if ollama_provider.health_check():
                oracle.register_provider("ollama", ollama_provider, priority=50)
                _log.info(
                    f"🔮 InferenceOracle: Registered fallback provider 'ollama' with model '{ollama_model}'"
                )
            else:
                _log.warning(
                    "🔮 InferenceOracle: Ollama not available, skipping fallback registration"
                )

            # [RFC-028] Register Local Mock Provider only via explicit opt-in
            if LocalMockProvider is None:
                _log.debug("LocalMockProvider not found, skipping.")
            elif _env_flag_enabled("BOS_ENABLE_LOCAL_MOCK_PROVIDER"):
                mock_provider = LocalMockProvider()
                oracle.register_provider("mock", mock_provider, priority=200)
                _log.info(
                    "🔮 InferenceOracle: Registered 'mock' provider (Priority 200) via explicit opt-in"
                )
            else:
                _log.info(
                    "🔮 InferenceOracle: Local mock provider disabled by default; "
                    "set BOS_ENABLE_LOCAL_MOCK_PROVIDER=1 to opt in"
                )

        except ImportError as e:
            _log.warning(f"⚠️ InferenceOracle initialization skipped: {e}")
        except (RuntimeError, ValueError, OSError) as exc:
            _log.warning(f"⚠️ Failed to initialize InferenceOracle: {exc}")

    def _loop(self) -> None:
        """Main daemon event loop — heartbeat every 30 s + vision processing."""
        tick = 0
        while self._running:
            time.sleep(1)
            tick += 1

            # Process pending visions every 5 seconds
            if tick % 5 == 0:
                self._process_pending_visions()
                self._process_worker_scaling()

            if tick % 30 == 0:
                uptime = time.time() - _startup_time
                metrics.gauge("uptime_seconds", uptime)
                _log.debug("Heartbeat — uptime %.0fs", uptime)

    def _process_pending_visions(self) -> None:
        """Process pending visions that haven't been decomposed yet."""
        _log.debug("💓 [Daemon] Heartbeat check for pending visions...")
        try:
            orchestrator = _create_arterial_orchestrator()
            if orchestrator is None:
                return

            # Get pending visions
            import sqlite3

            from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

            db_path = PathResolver.resolve_db("execution", "tasks.db")
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            pending = cursor.execute(
                "SELECT task_id, intent FROM task_records WHERE task_type = 'vision' AND state IN ('pending', 'decomposed') LIMIT 5"
            ).fetchall()

            for vision_id, _content in pending:
                try:
                    _log.info(f"🎯 Processing pending vision: {vision_id}")

                    # Decompose vision into tasks
                    orchestrator.decompose_vision(vision_id)

                    # Dispatch tasks to swarm
                    import asyncio

                    try:
                        asyncio.run(orchestrator.dispatch_tasks(vision_id))
                        _log.info(f"✅ Dispatched tasks for vision: {vision_id}")
                    except (RuntimeError, OSError) as dispatch_exc:
                        _log.warning(f"⚠️ Failed to dispatch tasks: {dispatch_exc}")

                except (RuntimeError, ValueError, OSError) as exc:
                    _log.error(f"❌ Error processing vision {vision_id}: {exc}")

            conn.close()

        except ImportError:
            # Orchestrator not available - skip vision processing
            pass
        except (RuntimeError, OSError) as exc:
            _log.warning(f"⚠️ Vision processing error: {exc}")

    def _process_worker_scaling(self) -> None:
        """[RFC-042] Dynamically adjust worker pool size based on task backlog."""
        try:
            import sqlite3

            from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

            from .swarm import resize_worker_pool

            db_path = PathResolver.resolve_db("execution", "tasks.db")
            with sqlite3.connect(db_path) as conn:
                row = conn.execute(
                    "SELECT COUNT(*) FROM task_records WHERE state = 'pending'"
                ).fetchone()
                pending_count = row[0] if row else 0

            # Scaling policy:
            # - If > 5 pending tasks: set size to 8
            # - If 0 pending tasks: set size to 4 (default)
            # - Else: keep current size
            if pending_count > 5:
                resize_worker_pool(8)
            elif pending_count == 0:
                resize_worker_pool(4)

        except Exception as e:  # noqa: BLE001
            _log.debug("Worker scaling error: %s", e)

    def _handle_signal(self, signum: int, _frame: object) -> None:  # noqa: ARG002
        if self._shutdown_requested:
            return
        self._shutdown_requested = True
        sig_name = signal.Signals(signum).name
        _log.info("Received %s — shutting down gracefully…", sig_name)
        metrics.increment("daemon_signals_total", labels={"signal": sig_name})
        self._running = False
        self._stop_swarm_workers()
        raise SystemExit(0)

    def _stop_swarm_workers(self) -> None:
        if not self._swarm_started:
            return
        try:
            from .swarm import stop_swarm_standby_workers

            stop_swarm_standby_workers()
            self._swarm_started = False
        except (ImportError, RuntimeError, OSError, ValueError) as exc:
            _log.warning("⚠️ Failed to stop swarm workers cleanly: %s", exc)

    def _stop_health_server(self) -> None:
        if self._health_server is None:
            return
        try:
            self._health_server.shutdown()
            self._health_server.server_close()
        except (OSError, RuntimeError, ValueError) as exc:
            _log.warning("⚠️ Failed to stop health server cleanly: %s", exc)
        finally:
            self._health_server = None
        if self._health_thread is not None:
            self._health_thread.join(timeout=1.0)
            self._health_thread = None

    def stop(self) -> None:
        """Stop the daemon loop."""
        self._running = False
        self._stop_swarm_workers()
        self._stop_health_server()
        _log.info("B-OS Daemon stopped.")


def main() -> None:
    """CLI entry-point: ``python -m bos_daemon.main``."""
    # 设置进程标题以便在ps中可见 (P-002 fix)
    try:
        import setproctitle

        setproctitle.setproctitle("bos_daemon: health server")
    except ImportError:
        pass  # setproctitle未安装，使用默认进程名

    daemon = BosDaemon()
    signal.signal(signal.SIGTERM, daemon._handle_signal)
    signal.signal(signal.SIGINT, daemon._handle_signal)
    try:
        daemon.start()
    except KeyboardInterrupt:
        pass
    finally:
        daemon.stop()
    sys.exit(0)


if __name__ == "__main__":
    main()
