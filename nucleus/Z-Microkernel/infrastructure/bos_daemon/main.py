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
from typing import TYPE_CHECKING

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
    from nucleus.interfaces.logging_config import setup_logging as _setup_logging
    _log = _setup_logging("bos_daemon", level="INFO", json_output=True)
except ImportError:
    # Fallback: structured JSON formatter (no external deps required) — OPS-03
    class _JSONFormatter(logging.Formatter):
        def format(self, record: logging.LogRecord) -> str:  # type: ignore[override]
            return json.dumps({
                "schema_version": "1.0",
                "time": self.formatTime(record),
                "level": record.levelname,
                "name": record.name,
                "message": record.getMessage(),
            })

    _handler = logging.StreamHandler()
    _handler.setFormatter(_JSONFormatter())
    logging.root.setLevel(logging.INFO)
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


def _start_health_server(port: int) -> threading.Thread | None:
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
        self._health_thread: threading.Thread | None = None

    def start(self) -> None:
        """Initialise subsystems and enter the main loop."""
        _log.info("B-OS Daemon v%s starting…", _VERSION)

        # Initialise OpenTelemetry tracing (OPS-OTel-01)
        # NoOp fallback if opentelemetry-sdk is not installed
        self._tracer = _init_tracer(service_name="sharedbrain-bos")
        _log.debug("Tracer ready: %s", type(self._tracer).__name__)

        # Mark config as loaded (real implementation would load YAML/env)
        checks = _get_health_checks()
        checks["config_loaded"] = True

        # Start health server
        port = int(os.environ.get("BOS_HEALTH_PORT", "8080"))
        self._health_thread = _start_health_server(port)

        # Register signal handlers for clean shutdown
        signal.signal(signal.SIGTERM, self._handle_signal)
        signal.signal(signal.SIGINT, self._handle_signal)

        # Mark synapse registry as ready
        checks["synapse_registry"] = True

        self._running = True
        _log.info("B-OS Daemon running. Press Ctrl-C to stop.")
        metrics.increment("daemon_starts_total")

        self._loop()

    def _loop(self) -> None:
        """Main daemon event loop — heartbeat every 30 s."""
        tick = 0
        while self._running:
            time.sleep(1)
            tick += 1
            if tick % 30 == 0:
                uptime = time.time() - _startup_time
                metrics.gauge("uptime_seconds", uptime)
                _log.debug("Heartbeat — uptime %.0fs", uptime)

    def _handle_signal(self, signum: int, _frame: object) -> None:  # noqa: ARG002
        sig_name = signal.Signals(signum).name
        _log.info("Received %s — shutting down gracefully…", sig_name)
        metrics.increment("daemon_signals_total", labels={"signal": sig_name})
        self._running = False

    def stop(self) -> None:
        """Stop the daemon loop."""
        self._running = False
        _log.info("B-OS Daemon stopped.")


# ---------------------------------------------------------------------------
# Entry-point
# ---------------------------------------------------------------------------


def _graceful_shutdown(sig: int, frame: object) -> None:  # noqa: ARG001
    """Handle SIGTERM/SIGINT for graceful shutdown."""
    _log.info("Received signal %s, initiating graceful shutdown...", sig)
    # uvicorn handles the actual shutdown; this just logs it


signal.signal(signal.SIGTERM, _graceful_shutdown)
signal.signal(signal.SIGINT, _graceful_shutdown)


def main() -> None:
    """CLI entry-point: ``python -m bos_daemon.main``."""
    daemon = BosDaemon()
    try:
        daemon.start()
    except KeyboardInterrupt:
        pass
    finally:
        daemon.stop()
    sys.exit(0)


if __name__ == "__main__":
    main()
