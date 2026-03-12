from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: bos daemon — start/stop/status/logs subcommands for the B-OS daemon process.
Tags:
  - cli
  - daemon
  - process-management
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Daemon_Cmd ≡ Command
# 内涵 ≝ {Daemon, Cmd}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, DaemonCmd)}
# 功能 ⊢ {Start_Daemon, Stop_Daemon, Status_Daemon, Logs_Daemon}
# =============================================================================

import json
import logging
import os
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import click

BOS_API_PORT = int(os.environ.get("BOS_API_PORT", "7420"))
_BOS_ROOT = Path(os.environ.get("BOS_ROOT", Path(__file__).resolve().parents[2]))
BOS_PID_FILE = _BOS_ROOT / ".bos_daemon.pid"
BOS_LOG_FILE = _BOS_ROOT / "logs" / "bos_daemon.log"

_log = logging.getLogger(__name__)

# PYTHONPATH includes both repo root and bos_daemon infrastructure package
_INFRA_PATH = _BOS_ROOT / "nucleus" / "Z-Microkernel" / "infrastructure"


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _is_port_in_use(port: int) -> bool:
    """Return True if *port* is already bound on localhost."""
    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def _read_pid() -> int | None:
    """Return the PID from BOS_PID_FILE or None if absent / stale."""
    try:
        pid = int(BOS_PID_FILE.read_text().strip())
        # Verify the process is still alive
        os.kill(pid, 0)
        return pid
    except (FileNotFoundError, ValueError, ProcessLookupError, PermissionError):
        return None


def _health_check(timeout_s: float = 2.0) -> bool:
    """Return True when the daemon's /health endpoint responds."""
    url = f"http://127.0.0.1:{BOS_API_PORT}/health"
    try:
        with urllib.request.urlopen(url, timeout=timeout_s):
            return True
    except Exception:  # noqa: BLE001
        return False


def _wait_for_health(max_wait_s: int = 15, interval_s: float = 0.5) -> bool:
    """Poll /health until it responds or *max_wait_s* elapses."""
    deadline = time.monotonic() + max_wait_s
    while time.monotonic() < deadline:
        if _health_check():
            return True
        time.sleep(interval_s)
    return False


# ---------------------------------------------------------------------------
# Subcommand handlers
# ---------------------------------------------------------------------------


def daemon_start() -> None:
    """Start the B-OS daemon in the background."""
    # 1. Already running?
    pid = _read_pid()
    if pid is not None:
        _log.warning("Daemon already running (PID %d) on port %d", pid, BOS_API_PORT)
        return

    # 2. Port collision?
    if _is_port_in_use(BOS_API_PORT):
        _log.error("Port %d is already in use by another process.", BOS_API_PORT)
        _log.error("   Set BOS_API_PORT=<other_port> to use a different port.")
        return

    # 3. Build PYTHONPATH
    extra_paths = [str(_BOS_ROOT), str(_INFRA_PATH)]
    env = os.environ.copy()
    existing_path = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = ":".join(filter(None, extra_paths + [existing_path]))

    # 4. Ensure log directory exists
    BOS_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    # 5. Launch uvicorn in the background
    log_fh = open(BOS_LOG_FILE, "a")  # noqa: WPS515 — intentional; closed by child
    try:
        proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "bos_daemon.api:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(BOS_API_PORT),
                "--log-level",
                "info",
            ],
            env=env,
            stdout=log_fh,
            stderr=log_fh,
            start_new_session=True,  # detach from current process group
        )
    except FileNotFoundError:
        log_fh.close()
        _log.error("uvicorn not found. Install it: pip install uvicorn")
        return

    # 6. Save PID
    BOS_PID_FILE.write_text(str(proc.pid))
    _log.info("Starting B-OS daemon (PID %d) on port %d", proc.pid, BOS_API_PORT)

    # 7. Wait for health
    if _wait_for_health():
        _log.info("Daemon started on port %d", BOS_API_PORT)
    else:
        # Try to read tail of log for diagnostics
        log_fh.flush()
        _log.error("Daemon did not become healthy within 15 s.")
        _print_log_tail(lines=20)
        _log.error("   Check full log: %s", BOS_LOG_FILE)


def daemon_stop() -> None:
    """Gracefully stop the B-OS daemon."""
    pid = _read_pid()
    if pid is None:
        _log.info("Daemon is not running (no PID file or stale PID).")
        return

    _log.info("Sending SIGTERM to PID %d", pid)
    try:
        os.kill(pid, signal.SIGTERM)
    except ProcessLookupError:
        _log.info("Process %d already gone.", pid)
        BOS_PID_FILE.unlink(missing_ok=True)
        return

    # Wait up to 5 s for graceful shutdown
    deadline = time.monotonic() + 5.0
    while time.monotonic() < deadline:
        try:
            os.kill(pid, 0)  # probe
        except ProcessLookupError:
            break
        time.sleep(0.25)
    else:
        _log.warning("Process %d did not exit in 5 s — sending SIGKILL", pid)
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

    BOS_PID_FILE.unlink(missing_ok=True)
    _log.info("Daemon stopped.")


def daemon_status() -> None:
    """Show real daemon running status."""
    pid = _read_pid()
    online = _health_check(timeout_s=2.0)

    if online:
        pid_info = f" (PID {pid})" if pid else ""
        _log.info("Daemon is ONLINE%s — port %d", pid_info, BOS_API_PORT)
        # Fetch health details
        try:
            url = f"http://127.0.0.1:{BOS_API_PORT}/health"
            with urllib.request.urlopen(url, timeout=2.0) as resp:
                data = json.loads(resp.read().decode())
            uptime = data.get("uptime_seconds") or data.get("uptime")
            version = data.get("version", "?")
            if uptime is not None:
                _log.info("   Uptime:  %ss", uptime)
            if version != "?":
                _log.info("   Version: %s", version)
        except Exception:  # noqa: BLE001
            pass
    else:
        if pid:
            _log.warning("PID file exists (PID %d) but daemon is not responding on port %d", pid, BOS_API_PORT)
        else:
            _log.info("Daemon is OFFLINE")
        _log.info("   Run: bos daemon start")
        _log.info("   Expected: http://127.0.0.1:%d/health", BOS_API_PORT)


def _print_log_tail(lines: int = 50) -> None:
    """Print the last *lines* lines from the daemon log."""
    if not BOS_LOG_FILE.exists():
        _log.info("Log file not found: %s", BOS_LOG_FILE)
        return
    try:
        all_lines = BOS_LOG_FILE.read_text(errors="replace").splitlines()
        tail = all_lines[-lines:] if len(all_lines) > lines else all_lines
        click.echo("\n".join(tail))
    except OSError as exc:
        _log.error("Could not read log: %s", exc)


def daemon_logs() -> None:
    """Display the last 50 lines from the daemon log."""
    if not BOS_LOG_FILE.exists():
        _log.info("No log file yet at %s", BOS_LOG_FILE)
        _log.info("   Start the daemon first: bos daemon start")
        return
    _log.info("Last 50 lines from %s:", BOS_LOG_FILE)
    click.echo("─" * 60)
    _print_log_tail(lines=50)


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------


def handle_daemon(args: list[str]) -> None:
    """Route `bos daemon <subcmd>` to the appropriate handler."""
    subcmd = args[0] if args else "status"
    if subcmd == "start":
        daemon_start()
    elif subcmd == "stop":
        daemon_stop()
    elif subcmd == "status":
        daemon_status()
    elif subcmd == "logs":
        daemon_logs()
    else:
        _log.error("Unknown daemon subcommand: %r", subcmd)
        _log.error("   Valid subcommands: start | stop | status | logs")


def register_daemon_parser(subparsers: object) -> None:  # type: ignore[type-arg]
    """Register `bos daemon` subcommand with argparse."""
    import argparse

    daemon_parser = subparsers.add_parser(
        "daemon",
        help="Manage the B-OS daemon process (start/stop/status/logs)",
    )
    daemon_subparsers = daemon_parser.add_subparsers(dest="daemon_cmd")

    start_p = daemon_subparsers.add_parser(
        "start",
        help="Start the B-OS daemon process (uvicorn, background, port 7420)",
        description=(
            "Start the B-OS daemon in the background.\n\n"
            "The daemon launches a uvicorn/FastAPI process serving the B-OS REST API\n"
            "on port 7420 (default). PYTHONPATH is automatically set to include the\n"
            "repo root and the Z-Microkernel infrastructure package.\n\n"
            "Environment overrides:\n"
            "  BOS_API_PORT   Override listen port (default: 7420)\n"
            "  BOS_ROOT       Override project root path\n\n"
            "PID is written to <BOS_ROOT>/.bos_daemon.pid\n"
            "Logs go to       <BOS_ROOT>/logs/bos_daemon.log\n\n"
            "Examples:\n"
            "  bos daemon start\n"
            "  BOS_API_PORT=8080 bos daemon start\n"
            "  bos daemon start --log-level debug\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    start_p.add_argument(
        "--port",
        type=int,
        metavar="PORT",
        default=None,
        help="Override listen port for this session (sets BOS_API_PORT, default: 7420)",
    )
    start_p.add_argument(
        "--log-level",
        metavar="LEVEL",
        default="info",
        choices=["debug", "info", "warning", "error", "critical"],
        help="Uvicorn log verbosity: debug|info|warning|error|critical (default: info)",
    )
    daemon_subparsers.add_parser(
        "stop",
        help="Gracefully stop the running daemon (SIGTERM, then SIGKILL after 5 s)",
    )
    daemon_subparsers.add_parser(
        "status",
        help="Show daemon status: PID, port, uptime, and /health response",
    )
    daemon_subparsers.add_parser(
        "logs",
        help="Tail the last 50 lines from <BOS_ROOT>/logs/bos_daemon.log",
    )

    def _dispatch(args: argparse.Namespace) -> None:
        subcmd = getattr(args, "daemon_cmd", None) or "status"
        handle_daemon([subcmd])

    daemon_parser.set_defaults(func=_dispatch)
