#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: One-click B-OS daemon start script with port checking and graceful shutdown.
Tags:
  - daemon
  - process-management
  - cli
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. Formal Summary
# =============================================================================
# Bos_Daemon ≡ Script
# Intension: {Bos, Daemon}
# Extension: {e | e ∈ Bin ∧ implements(e, BosDaemon)}
# Functions: {Start_Daemon, Stop_Daemon, Check_Port, Handle_Signal}
# =============================================================================

from __future__ import annotations

import argparse
import json
import logging
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

# =============================================================================
# Configuration constants
# =============================================================================

DEFAULT_HOST = "127.0.0.1"
DEFAULT_API_PORT = 7420
DEFAULT_HEALTH_PORT = 8080
DEFAULT_MCP_PORT = 7421

# Get repository root directory
SCRIPT_DIR = Path(__file__).parent.resolve()
REPO_ROOT = SCRIPT_DIR.parent
INFRA_PATH = REPO_ROOT / "nucleus" / "Z-Microkernel" / "infrastructure"
__path__ = [str(SCRIPT_DIR / "bos_daemon")]

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

# PID and log file paths
PID_FILE = PathResolver.get_runtime_dir() / "bos_daemon.pid"
LOG_DIR = PathResolver.get_log_dir()
LOG_FILE = LOG_DIR / "bos_daemon.log"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
_log = logging.getLogger(__name__)


# =============================================================================
# Helper functions
# =============================================================================


def get_repo_root() -> Path:
    """Return the absolute path to the repository root."""
    return REPO_ROOT


def check_port_available(port: int, host: str = "127.0.0.1") -> bool:
    """Check whether a TCP port is available for binding.

    Args:
        port: Port number to check.
        host: Host address to probe.

    Returns:
        True if the port is free, False if already in use.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.5)
            result = sock.connect_ex((host, port))
            return result != 0  # connection failure means port is available
    except OSError:
        return True


def find_available_port(start_port: int, host: str = "127.0.0.1", max_attempts: int = 100) -> int:
    """Find a free TCP port starting at *start_port*.

    Scans upward from start_port until a free port is found.

    Args:
        start_port: First port to try.
        host: Host address to probe.
        max_attempts: Maximum number of ports to scan.

    Returns:
        The first available port number.

    Raises:
        RuntimeError: If no free port is found within *max_attempts* tries.
    """
    for port in range(start_port, start_port + max_attempts):
        if check_port_available(port, host):
            return port
    raise RuntimeError(
        f"No available port in range {start_port}-{start_port + max_attempts - 1}"
    )


def _read_pid() -> int | None:
    """Read the daemon PID from the PID file."""
    try:
        payload = PID_FILE.read_text().strip()
        if not payload:
            return None
        if payload.startswith("{"):
            data = json.loads(payload)
            pid = int(data.get("api_pid", 0))
        else:
            pid = int(payload)
        os.kill(pid, 0)  # Check if process exists
        return pid
    except (FileNotFoundError, ValueError, ProcessLookupError, PermissionError, json.JSONDecodeError):
        return None


def _read_pid_bundle() -> dict[str, int] | None:
    """Read the PID bundle (multi-process PID map) from the PID file."""
    try:
        payload = PID_FILE.read_text().strip()
        if not payload:
            return None
        if payload.startswith("{"):
            data = json.loads(payload)
            result: dict[str, int] = {}
            for key in ("api_pid", "health_pid", "mcp_pid"):
                value = data.get(key)
                if value is None:
                    continue
                pid = int(value)
                os.kill(pid, 0)
                result[key] = pid
            return result or None

        pid = int(payload)
        os.kill(pid, 0)
        return {"api_pid": pid}
    except (FileNotFoundError, ValueError, ProcessLookupError, PermissionError, json.JSONDecodeError):
        return None


def _health_check(port: int, timeout_s: float = 2.0) -> bool:
    """Return True if the API health endpoint responds on *port*."""
    url = f"http://127.0.0.1:{port}/health"
    try:
        with urllib.request.urlopen(url, timeout=timeout_s):
            return True
    except (OSError, ValueError):
        return False


def _wait_for_health(api_port: int, health_port: int, mcp_port: int, max_wait_s: int = 15, interval_s: float = 0.5) -> bool:
    """Poll all health endpoints until they respond or *max_wait_s* elapses."""
    deadline = time.monotonic() + max_wait_s
    while time.monotonic() < deadline:
        api_ok = _health_check(api_port)
        health_ok = _health_check(health_port)
        mcp_ok = _health_check(mcp_port)
        if api_ok and health_ok and mcp_ok:
            return True
        time.sleep(interval_s)
    return False


def _build_mcp_runner(mcp_port: int, bos_root: Path) -> str:
    """Build the inline Python code that runs the MCP server subprocess."""
    return "\n".join(
        [
            "import os",
            "import signal",
            "import threading",
            f"os.environ['BOS_ROOT'] = {str(bos_root)!r}",
            "from organs.D_Gateway.organs.mcp_server import MCPServerManager",
            "mgr = MCPServerManager()",
            f"mgr.start(port={mcp_port})",
            "_stop = threading.Event()",
            "def _shutdown(*_args):",
            "    mgr.stop()",
            "    _stop.set()",
            "signal.signal(signal.SIGTERM, _shutdown)",
            "signal.signal(signal.SIGINT, _shutdown)",
            "_stop.wait()",
        ]
    )


def _print_log_tail(lines: int = 20) -> None:
    """Print the last *lines* lines of the daemon log file."""
    if not LOG_FILE.exists():
        _log.info("Log file not found: %s", LOG_FILE)
        return
    try:
        all_lines = LOG_FILE.read_text(errors="replace").splitlines()
        tail = all_lines[-lines:] if len(all_lines) > lines else all_lines
        print("\n".join(tail))
    except OSError as exc:
        _log.error("Failed to read log file: %s", exc)


# =============================================================================
# Signal handlers
# =============================================================================

_shutdown_requested = False


def _signal_handler(signum: int, frame: Any) -> None:
    """Handle shutdown signal."""
    global _shutdown_requested
    if _shutdown_requested:
        return
    _shutdown_requested = True
    _log.info("Received signal %d, shutting down daemon...", signum)
    stop_daemon()
    sys.exit(0)


# =============================================================================
# Main functions
# =============================================================================


def start_daemon(
    port: int | None = None,
    host: str = DEFAULT_HOST,
    detach: bool = True,
    log_level: str = "info",
) -> bool:
    """Start the B-OS daemon.

    Args:
        port: API port number (defaults to env var or 7420).
        host: Host address to bind.
        detach: Whether to run in the background.
        log_level: Logging level.

    Returns:
        True on successful start, False otherwise.
    """
    # Determine ports
    api_port = port or int(os.environ.get("BOS_API_PORT", DEFAULT_API_PORT))
    health_port = int(os.environ.get("BOS_HEALTH_PORT", DEFAULT_HEALTH_PORT))
    mcp_port = int(os.environ.get("BOS_MCP_PORT", DEFAULT_MCP_PORT))

    # Check if already running
    existing_pid = _read_pid()
    if existing_pid is not None:
        _log.warning("Daemon already running (PID %d), port %d", existing_pid, api_port)
        return True

    # Check for port conflicts
    ports_to_check = [
        ("API", api_port),
        ("Health", health_port),
        ("MCP", mcp_port),
    ]
    for name, p in ports_to_check:
        if not check_port_available(p, host):
            _log.error("%s port %d is already in use", name, p)
            _log.error("   Set %s_PORT=<other_port> to use a different port", name.upper())
            return False

    # Build PYTHONPATH
    extra_paths = [str(REPO_ROOT), str(INFRA_PATH)]
    env = os.environ.copy()
    existing_path = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = ":".join(filter(None, extra_paths + [existing_path]))
    env["BOS_ROOT"] = str(REPO_ROOT)

    # Ensure log directory exists
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    # Start processes
    # NOTE: use `with` to guarantee the file handle is closed on any exception,
    # including PermissionError / OSError beyond FileNotFoundError.
    # Popen() duplicates the fd internally, so closing log_fh after spawn is safe.
    with open(LOG_FILE, "a") as log_fh:  # noqa: WPS515
        _spawned: list[subprocess.Popen] = []
        try:
            # API server
            _spawned.append(subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "bos_daemon.api:app",
                    "--host",
                    host,
                    "--port",
                    str(api_port),
                    "--log-level",
                    log_level,
                ],
                env=env,
                stdout=log_fh,
                stderr=log_fh,
                start_new_session=detach,
            ))

            # Health server
            _spawned.append(subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "bos_daemon.main",
                ],
                env=env,
                stdout=log_fh,
                stderr=log_fh,
                start_new_session=detach,
            ))

            # MCP server
            _spawned.append(subprocess.Popen(
                [
                    sys.executable,
                    "-c",
                    _build_mcp_runner(mcp_port, REPO_ROOT),
                ],
                env=env,
                stdout=log_fh,
                stderr=log_fh,
                start_new_session=detach,
            ))

        except OSError as exc:
            _log.error("Daemon start failed: %s — cleaning up spawned processes", exc)
            for _p in _spawned:
                try:
                    _p.terminate()
                except OSError:
                    pass
            return False

        api_proc, health_proc, mcp_proc = _spawned

        # Save PIDs
        PID_FILE.write_text(
            json.dumps(
                {
                    "api_pid": api_proc.pid,
                    "health_pid": health_proc.pid,
                    "mcp_pid": mcp_proc.pid,
                }
            )
        )

        _log.info(
            "Starting B-OS daemon (API PID %d, Health PID %d, MCP PID %d) ports %d/%d/%d",
            api_proc.pid,
            health_proc.pid,
            mcp_proc.pid,
            api_port,
            health_port,
            mcp_port,
        )

        # Wait for health checks
        if _wait_for_health(api_port, health_port, mcp_port):
            _log.info("Daemon started on port %d", api_port)
            return True
        else:
            log_fh.flush()
            _log.error("Daemon did not become healthy within 15 seconds")
            _print_log_tail(lines=20)
            _log.error("   View full log: %s", LOG_FILE)
            return False


def stop_daemon() -> bool:
    """Stop the B-OS daemon.

    Returns:
        True on success, False otherwise.
    """
    pid = _read_pid()
    if pid is None:
        _log.info("Daemon not running (no PID file or PID expired)")
        return True

    pid_bundle = _read_pid_bundle() or {"api_pid": pid}

    # Send SIGTERM
    for name, target_pid in pid_bundle.items():
        _log.info("Sending SIGTERM to %s PID %d", name, target_pid)
        try:
            os.kill(target_pid, signal.SIGTERM)
        except ProcessLookupError:
            _log.info("Process %d no longer exists", target_pid)

    # Wait for graceful shutdown
    deadline = time.monotonic() + 5.0
    remaining = dict(pid_bundle)
    while time.monotonic() < deadline and remaining:
        for name, target_pid in list(remaining.items()):
            try:
                os.kill(target_pid, 0)
            except ProcessLookupError:
                remaining.pop(name, None)
        if remaining:
            time.sleep(0.25)

    # Force-kill stragglers
    for name, target_pid in remaining.items():
        _log.warning("Process %d (%s) did not exit within 5 seconds, sending SIGKILL", target_pid, name)
        try:
            os.kill(target_pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

    PID_FILE.unlink(missing_ok=True)
    _log.info("Daemon stopped")
    return True


def status_daemon() -> dict[str, Any]:
    """Return a status snapshot of the running daemon.

    Returns:
        Dict with online, pid, api_port, and optional uptime/version.
    """
    pid = _read_pid()
    api_port = int(os.environ.get("BOS_API_PORT", DEFAULT_API_PORT))
    online = _health_check(api_port)

    result: dict[str, Any] = {
        "online": online,
        "pid": pid,
        "api_port": api_port,
    }

    if online:
        try:
            url = f"http://127.0.0.1:{api_port}/health"
            with urllib.request.urlopen(url, timeout=2.0) as resp:
                data = json.loads(resp.read().decode())
            result["uptime_seconds"] = data.get("uptime_seconds") or data.get("uptime")
            result["version"] = data.get("version", "?")
        except (json.JSONDecodeError, ValueError, OSError):
            pass

    return result


def logs_daemon(lines: int = 50) -> None:
    """Print the last *lines* lines from the daemon log."""
    if not LOG_FILE.exists():
        _log.info("Log file not found: %s", LOG_FILE)
        _log.info("   Start the daemon first: bos daemon start")
        return
    _log.info("Last %d log lines (%s):", lines, LOG_FILE)
    print("─" * 60)
    _print_log_tail(lines=lines)


# =============================================================================
# Main entry point
# =============================================================================


def main() -> int:
    """B-OS daemon entry point."""
    parser = argparse.ArgumentParser(
        description="B-OS daemon one-click start/stop script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python3 bin/bos_daemon.py start              # start the daemon\n"
            "  python3 bin/bos_daemon.py start --port 8080  # use a custom port\n"
            "  python3 bin/bos_daemon.py stop               # stop the daemon\n"
            "  python3 bin/bos_daemon.py status             # show status\n"
            "  python3 bin/bos_daemon.py logs               # view log tail\n"
        ),
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # start subcommand
    start_p = subparsers.add_parser(
        "start",
        help="Start the B-OS daemon",
        description="Launch the B-OS daemon in the background, including API, Health, and MCP servers",
    )
    start_p.add_argument(
        "--port",
        type=int,
        default=None,
        help=f"API port number (default: {DEFAULT_API_PORT})",
    )
    start_p.add_argument(
        "--host",
        default=DEFAULT_HOST,
        help=f"Host address to bind (default: {DEFAULT_HOST})",
    )
    start_p.add_argument(
        "--detach",
        action="store_true",
        default=True,
        help="Run in the background (default: True)",
    )
    start_p.add_argument(
        "--log-level",
        default="info",
        choices=["debug", "info", "warning", "error", "critical"],
        help="Logging level (default: info)",
    )

    # stop subcommand
    subparsers.add_parser(
        "stop",
        help="Stop the B-OS daemon",
        description="Gracefully stop the running B-OS daemon",
    )

    # status subcommand
    status_p = subparsers.add_parser(
        "status",
        help="Show daemon status",
        description="Display daemon running state, PID, and health information",
    )
    status_p.add_argument(
        "--json",
        action="store_true",
        help="Output in JSON format",
    )

    # logs subcommand
    logs_p = subparsers.add_parser(
        "logs",
        help="View daemon log tail",
        description="Display the last N lines of the daemon log file",
    )
    logs_p.add_argument(
        "--lines",
        type=int,
        default=50,
        help="Number of log lines to show (default: 50)",
    )

    args = parser.parse_args()

    # Register signal handlers
    signal.signal(signal.SIGTERM, _signal_handler)
    signal.signal(signal.SIGINT, _signal_handler)

    if args.command == "start":
        success = start_daemon(
            port=args.port,
            host=args.host,
            detach=args.detach,
            log_level=args.log_level,
        )
        return 0 if success else 1

    elif args.command == "stop":
        success = stop_daemon()
        return 0 if success else 1

    elif args.command == "status":
        status = status_daemon()
        if getattr(args, "json", False):
            print(json.dumps(status, indent=2))
        else:
            if status["online"]:
                pid_info = f" (PID {status['pid']})" if status.get("pid") else ""
                _log.info("Daemon online%s — port %d", pid_info, status["api_port"])
                if "uptime_seconds" in status:
                    _log.info("   Uptime: %ss", status["uptime_seconds"])
                if "version" in status:
                    _log.info("   Version: %s", status["version"])
            else:
                if status.get("pid"):
                    _log.warning(
                        "PID file exists (PID %d) but daemon not responding on port %d",
                        status["pid"],
                        status["api_port"],
                    )
                else:
                    _log.info("Daemon offline")
                _log.info("   Run: bos daemon start")
        return 0 if status["online"] else 1

    elif args.command == "logs":
        logs_daemon(lines=args.lines)
        return 0

    else:
        parser.print_help()
        return 2


if __name__ == "__main__":
    sys.exit(main())
