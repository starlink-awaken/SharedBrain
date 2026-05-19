from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""

# ---
# Type: Tool
# Status: ACTIVE
# Version: 1.0.0
# Owner: "@Builder"
# Layer: L0
# Summary: bos daemon — start/stop/status/logs subcommands for the B-OS daemon process.
# Tags:
#   - cli
#   - daemon
#   - process-management
# Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
# ---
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
BOS_HEALTH_PORT = int(os.environ.get("BOS_HEALTH_PORT", "8080"))
BOS_MCP_PORT = int(os.environ.get("BOS_MCP_PORT", "7421"))
_BOS_ROOT = Path(os.environ.get("BOS_ROOT", Path(__file__).resolve().parents[2]))
_CODE_ROOT = Path(__file__).resolve().parents[2]
BOS_PID_FILE = _BOS_ROOT / ".bos_daemon.pid"
BOS_LOG_FILE = _BOS_ROOT / "logs" / "bos_daemon.log"

_log = logging.getLogger(__name__)

# PYTHONPATH must point at the actual code checkout, not the isolated BOS_ROOT runtime dir.
_INFRA_PATH = _CODE_ROOT / "nucleus" / "Z-Microkernel" / "infrastructure"
_STOP_GRACE_SECONDS = 10.0


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _format_duration(seconds: float | None) -> str:
    """[RFC-027] Convert seconds to a human-readable duration (e.g., '2h 15m 3s')."""
    if seconds is None:
        return "unknown"

    s = int(seconds)
    hours, remainder = divmod(s, 3600)
    minutes, seconds = divmod(remainder, 60)

    parts = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if seconds > 0 or not parts:
        parts.append(f"{seconds}s")

    return " ".join(parts)


def _is_port_in_use(port: int) -> bool:
    """Return True if *port* is already bound on localhost."""
    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def _read_pid() -> int | None:
    """Return the PID from BOS_PID_FILE or None if absent / stale."""
    try:
        payload = BOS_PID_FILE.read_text().strip()
        if not payload:
            return None
        if payload.startswith("{"):
            data = json.loads(payload)
            pid = int(data.get("api_pid", 0))
        else:
            pid = int(payload)
        os.kill(pid, 0)
        return pid
    except (
        FileNotFoundError,
        ValueError,
        ProcessLookupError,
        PermissionError,
        json.JSONDecodeError,
    ):
        return None


def _read_pid_bundle() -> dict[str, int] | None:
    """Return pid metadata from BOS_PID_FILE, supporting legacy single-pid files."""
    try:
        payload = BOS_PID_FILE.read_text().strip()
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
    except (
        FileNotFoundError,
        ValueError,
        ProcessLookupError,
        PermissionError,
        json.JSONDecodeError,
    ):
        return None


def _health_check(timeout_s: float = 2.0, *, port: int | None = None) -> bool:
    """Return True when the RPC API health endpoint responds."""
    target_port = BOS_API_PORT if port is None else int(port)
    url = f"http://127.0.0.1:{target_port}/health"
    try:
        with urllib.request.urlopen(url, timeout=timeout_s):
            return True
    except (OSError, ValueError):
        return False


def _health_server_check(timeout_s: float = 2.0) -> bool:
    """Return True when the standalone health server responds on BOS_HEALTH_PORT."""
    url = f"http://127.0.0.1:{BOS_HEALTH_PORT}/health"
    try:
        with urllib.request.urlopen(url, timeout=timeout_s):
            return True
    except (OSError, ValueError):
        return False


def _mcp_check(timeout_s: float = 2.0) -> bool:
    """Return True when the MCP server responds on BOS_MCP_PORT."""
    url = f"http://127.0.0.1:{BOS_MCP_PORT}/health"
    try:
        with urllib.request.urlopen(url, timeout=timeout_s):
            return True
    except (OSError, ValueError):
        return False


def _wait_for_health(
    max_wait_s: int = 15, interval_s: float = 0.5, *, api_port: int | None = None
) -> bool:
    """Poll until RPC, standalone health, and MCP endpoints all respond."""
    import itertools
    import threading

    stop_evt = threading.Event()

    def _spin() -> None:
        for ch in itertools.cycle("⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"):
            if stop_evt.is_set():
                break
            sys.stderr.write(f"\r{ch} Waiting for daemon to become healthy…")
            sys.stderr.flush()
            time.sleep(0.1)
        sys.stderr.write("\r" + " " * 50 + "\r")
        sys.stderr.flush()

    spinner = threading.Thread(target=_spin, daemon=True)
    spinner.start()
    try:
        deadline = time.monotonic() + max_wait_s
        while time.monotonic() < deadline:
            if _health_check(port=api_port) and _health_server_check() and _mcp_check():
                return True
            time.sleep(interval_s)
        return False
    finally:
        stop_evt.set()
        spinner.join(timeout=1.0)


def _build_mcp_runner() -> str:
    """Return the inline Python program used to host the MCP server process."""
    return "\n".join(
        [
            "import os",
            "import signal",
            "import sys",
            "import threading",
            f"os.environ['BOS_ROOT'] = {str(_BOS_ROOT)!r}",
            "from organs.D_Gateway.organs.mcp_server import MCPServerManager",
            "mgr = MCPServerManager()",
            f"mgr.start(port={BOS_MCP_PORT})",
            "_stop = threading.Event()",
            "def _shutdown(*_args):",
            "    mgr.stop()",
            "    _stop.set()",
            "signal.signal(signal.SIGTERM, _shutdown)",
            "signal.signal(signal.SIGINT, _shutdown)",
            "_stop.wait()",
        ]
    )


def _ensure_cli_logging() -> None:
    """Ensure daemon subcommands emit user-visible logs when run via the CLI."""
    root = logging.getLogger()
    if root.handlers:
        return
    logging.basicConfig(level=logging.INFO, format="%(message)s")


# ---------------------------------------------------------------------------
# Subcommand handlers
# ---------------------------------------------------------------------------


def daemon_start(args: argparse.Namespace) -> None:
    """Start the B-OS daemon in the background."""
    api_port = int(getattr(args, "port", 0) or BOS_API_PORT)

    # 1. Already running?
    pid = _read_pid()
    if pid is not None:
        if getattr(args, "json", False):
            print(
                json.dumps(
                    {
                        "status": "error",
                        "message": f"Daemon already running (PID {pid}) on port {api_port}",
                    }
                )
            )
            return
        _log.warning("Daemon already running (PID %d) on port %d", pid, api_port)
        return

    # 2. Port collision?
    if _is_port_in_use(api_port):
        if getattr(args, "json", False):
            print(
                json.dumps(
                    {
                        "status": "error",
                        "message": f"Port {api_port} is already in use by another process.",
                    }
                )
            )
            return
        _log.error("Port %d is already in use by another process.", api_port)
        _log.error("   Set BOS_API_PORT=<other_port> to use a different port.")
        return
    if _is_port_in_use(BOS_HEALTH_PORT):
        if getattr(args, "json", False):
            print(
                json.dumps(
                    {
                        "status": "error",
                        "message": f"Health port {BOS_HEALTH_PORT} is already in use.",
                    }
                )
            )
            return
        _log.error("Health port %d is already in use by another process.", BOS_HEALTH_PORT)
        _log.error("   Set BOS_HEALTH_PORT=<other_port> to use a different port.")
        return
    if _is_port_in_use(BOS_MCP_PORT):
        if getattr(args, "json", False):
            print(
                json.dumps(
                    {"status": "error", "message": f"MCP port {BOS_MCP_PORT} is already in use."}
                )
            )
            return
        _log.error("MCP port %d is already in use by another process.", BOS_MCP_PORT)
        _log.error("   Set BOS_MCP_PORT=<other_port> to use a different port.")
        return

    # 3. Build PYTHONPATH
    extra_paths = [str(_CODE_ROOT), str(_INFRA_PATH)]
    env = os.environ.copy()
    existing_path = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = ":".join(filter(None, extra_paths + [existing_path]))
    env["BOS_API_PORT"] = str(api_port)

    # 4. Ensure log directory exists
    BOS_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    # 5. Launch API + standalone health server + MCP server in the background
    log_fh = open(BOS_LOG_FILE, "a")
    try:
        api_proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "bos_daemon.api:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(api_port),
                "--log-level",
                getattr(args, "log_level", "info"),
            ],
            env=env,
            stdout=log_fh,
            stderr=log_fh,
            start_new_session=True,  # detach from current process group
        )
        health_proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "bos_daemon.main",
            ],
            env=env,
            stdout=log_fh,
            stderr=log_fh,
            start_new_session=True,
        )
        mcp_proc = subprocess.Popen(
            [
                sys.executable,
                "-c",
                _build_mcp_runner(),
            ],
            env=env,
            stdout=log_fh,
            stderr=log_fh,
            start_new_session=True,
        )
    except FileNotFoundError:
        log_fh.close()
        if getattr(args, "json", False):
            print(json.dumps({"status": "error", "message": "uvicorn not found."}))
            return
        _log.error("uvicorn not found. Install it: pip install uvicorn")
        return

    # 6. Save PID
    BOS_PID_FILE.write_text(
        json.dumps(
            {
                "api_pid": api_proc.pid,
                "health_pid": health_proc.pid,
                "mcp_pid": mcp_proc.pid,
            }
        )
    )
    if not getattr(args, "json", False):
        _log.info(
            "Starting B-OS daemon (API PID %d, Health PID %d, MCP PID %d) on ports %d/%d/%d",
            api_proc.pid,
            health_proc.pid,
            mcp_proc.pid,
            api_port,
            BOS_HEALTH_PORT,
            BOS_MCP_PORT,
        )

    # 7. Wait for health
    if _wait_for_health(api_port=api_port):
        log_fh.close()
        if getattr(args, "json", False):
            print(
                json.dumps(
                    {
                        "status": "success",
                        "api_pid": api_proc.pid,
                        "health_pid": health_proc.pid,
                        "mcp_pid": mcp_proc.pid,
                        "api_port": api_port,
                        "mcp_port": BOS_MCP_PORT,
                    }
                )
            )
        else:
            _log.info("Daemon started on port %d", api_port)
            _log.info("   Next: bos task submit --intent \"<goal>\"")
    else:
        # Try to read tail of log for diagnostics
        log_fh.flush()
        if getattr(args, "json", False):
            print(
                json.dumps(
                    {"status": "error", "message": "Daemon did not become healthy within 15 s."}
                )
            )
        else:
            _log.error("Daemon did not become healthy within 15 s.")
            _print_log_tail(lines=20)
            _log.error("   Check full log: %s", BOS_LOG_FILE)
            _log.error("   Next: bos daemon logs")
        log_fh.close()


def daemon_stop(args: argparse.Namespace) -> None:
    """Gracefully stop the B-OS daemon."""
    pid = _read_pid()
    if pid is None:
        if getattr(args, "json", False):
            print(json.dumps({"status": "success", "message": "Daemon is not running."}))
            return
        _log.info("Daemon is not running (no PID file or stale PID).")
        return

    pid_bundle = _read_pid_bundle() or {"api_pid": pid}

    if not getattr(args, "json", False):
        for name, target_pid in pid_bundle.items():
            _log.info("Sending SIGTERM to %s PID %d", name, target_pid)

    for _name, target_pid in pid_bundle.items():
        try:
            os.kill(target_pid, signal.SIGTERM)
        except ProcessLookupError:
            pass

    # Wait up to _STOP_GRACE_SECONDS for graceful shutdown
    deadline = time.monotonic() + _STOP_GRACE_SECONDS
    remaining = dict(pid_bundle)
    while time.monotonic() < deadline and remaining:
        for name, target_pid in list(remaining.items()):
            try:
                os.kill(target_pid, 0)  # probe
            except ProcessLookupError:
                remaining.pop(name, None)
        if remaining:
            time.sleep(0.25)

    for name, target_pid in remaining.items():
        if not getattr(args, "json", False):
            _log.warning(
                "Process %d (%s) did not exit in %.0f s — sending SIGKILL",
                target_pid,
                name,
                _STOP_GRACE_SECONDS,
            )
        try:
            os.kill(target_pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

    BOS_PID_FILE.unlink(missing_ok=True)
    if getattr(args, "json", False):
        print(json.dumps({"status": "success", "message": "Daemon stopped."}))
    else:
        _log.info("Daemon stopped.")


def daemon_status(args: argparse.Namespace) -> None:
    """Show real daemon running status (RFC-027 Aligned)."""
    import psutil

    from .main import __version__ as cli_version

    pid = _read_pid()
    online = _health_check(timeout_s=2.0)

    status_data = {"online": online, "pid": pid, "port": BOS_API_PORT, "cli_version": cli_version}

    if online:
        # Fetch health details via RPC
        try:
            url = f"http://127.0.0.1:{BOS_API_PORT}/health"
            with urllib.request.urlopen(url, timeout=2.0) as resp:
                data = json.loads(resp.read().decode())
            uptime = data.get("uptime_seconds") or data.get("uptime")
            version = data.get("version", "?")
            status_data["uptime"] = uptime
            status_data["version"] = version
        except (json.JSONDecodeError, ValueError, OSError):
            pass

    # [RFC-027] Fallback: If online but uptime missing, probe process locally
    if online and status_data.get("uptime") is None and pid:
        try:
            p = psutil.Process(pid)
            status_data["uptime"] = time.time() - p.create_time()
            status_data["uptime_source"] = "psutil_probe"
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    if getattr(args, "json", False):
        print(json.dumps(status_data, indent=2))
        return

    if online:
        pid_info = f" (PID {pid})" if pid else ""
        _log.info("Daemon is ONLINE%s — port %d", pid_info, BOS_API_PORT)

        # Display formatted uptime
        uptime_str = _format_duration(status_data.get("uptime"))
        _log.info("   Uptime:  [cyan]%s[/]", uptime_str)

        # Display version and consistency check
        srv_version = status_data.get("version", "?")
        ver_info = f"[green]{srv_version}[/]"
        if srv_version != "?" and srv_version != cli_version:
            ver_info = f"[yellow]{srv_version} (Mismatch: CLI is {cli_version})[/]"

        _log.info("   Version: %s", ver_info)
    else:
        if pid:
            _log.warning(
                "PID file exists (PID %d) but daemon is not responding on port %d",
                pid,
                BOS_API_PORT,
            )
            _log.info("   Next: bos daemon stop")
        else:
            _log.info("Daemon is OFFLINE")
            _log.info("   Next: bos doctor")
        _log.info("   Run: [white]bos daemon start[/]")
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


def daemon_logs(args: argparse.Namespace) -> None:
    """Display the last 50 lines from the daemon log."""
    if getattr(args, "json", False):
        if not BOS_LOG_FILE.exists():
            print(json.dumps({"status": "error", "message": f"Log file not found: {BOS_LOG_FILE}"}))
            return
        try:
            all_lines = BOS_LOG_FILE.read_text(errors="replace").splitlines()
            tail = all_lines[-50:] if len(all_lines) > 50 else all_lines
            print(json.dumps({"status": "success", "logs": tail}))
        except OSError as exc:
            print(json.dumps({"status": "error", "message": f"Could not read log: {exc}"}))
        return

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


def handle_daemon(args: argparse.Namespace) -> None:
    """Route `bos daemon <subcmd>` to the appropriate handler."""
    _ensure_cli_logging()
    subcmd = getattr(args, "daemon_cmd", None) or "status"
    if subcmd == "start":
        daemon_start(args)
    elif subcmd == "stop":
        daemon_stop(args)
    elif subcmd == "status":
        daemon_status(args)
    elif subcmd == "logs":
        daemon_logs(args)
    else:
        if getattr(args, "json", False):
            print(
                json.dumps({"status": "error", "message": f"Unknown daemon subcommand: {subcmd}"})
            )
        else:
            _log.error("Unknown daemon subcommand: %r", subcmd)
            _log.error("   Valid subcommands: start | stop | status | logs")


def register_daemon_parser(subparsers: argparse._SubParsersAction) -> None:
    """Register `bos daemon` subcommand with argparse."""
    import argparse

    daemon_parser = subparsers.add_parser(
        "daemon",
        help="Manage the B-OS daemon process (start/stop/status/logs)",
    )
    daemon_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as machine-readable JSON",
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
            "Logs go to       <BOS_ROOT>/analysis/logs/bos_daemon.log\n\n"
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
        help="Gracefully stop the running daemon (SIGTERM, then SIGKILL after 10 s)",
    )
    daemon_subparsers.add_parser(
        "status",
        help="Show daemon status: PID, port, uptime, and /health response",
    )
    daemon_subparsers.add_parser(
        "logs",
        help="Tail the last 50 lines from <BOS_ROOT>/analysis/logs/bos_daemon.log",
    )

    def _dispatch(args: argparse.Namespace) -> None:
        handle_daemon(args)

    daemon_parser.set_defaults(func=_dispatch)
