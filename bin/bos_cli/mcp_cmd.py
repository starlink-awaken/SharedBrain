from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.1.0
Owner: "@Builder"
Layer: L0
Summary: bos mcp — Manage the cross-process MCP server (start/stop/status).
Tags:
  - cli
  - mcp
  - server
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Mcp Cmd ≡ Module
# 内涵 ≝ {Mcp, Cmd}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, McpCmd)}
# 功能 ⊢ {Mcp_Cmd, Init_Mcp, Validate_Cmd}
# =============================================================================



import argparse
import json
import logging
import os
import signal
import subprocess
import sys
import time
import urllib.request

from .ui import print_error_payload, print_success, print_warning

_log = logging.getLogger(__name__)

EXIT_OK = 0
EXIT_ERROR = 1


def handle_mcp(args: argparse.Namespace) -> None:
    """Handle 'bos mcp start|stop|status' subcommands."""
    bos_root = os.environ.get("BOS_ROOT", os.getcwd())
    pid_file = os.path.join(bos_root, ".bos_mcp.pid")
    port = int(os.environ.get("BOS_MCP_PORT", "7421"))
    is_json = getattr(args, "json", False)

    if args.mcp_cmd == "start":
        # Check if already running
        if os.path.exists(pid_file):
            try:
                with open(pid_file) as f:
                    existing_pid = int(f.read().strip())
                os.kill(existing_pid, 0)  # Raises if not alive
                if is_json:
                    print(
                        json.dumps(
                            {
                                "status": "error",
                                "message": f"MCP server already running (PID {existing_pid})",
                            }
                        )
                    )
                else:
                    print_warning(f"MCP server already running (PID {existing_pid}) on port {port}")
                return
            except (ProcessLookupError, ValueError):
                os.remove(pid_file)  # Stale PID file

        cmd = [
            sys.executable,
            "-m",
            "organs.D_Gateway.organs.mcp_server",
            str(port),
        ]

        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
            env={**os.environ, "BOS_ROOT": bos_root},
        )
        time.sleep(0.8)
        with open(pid_file, "w") as f:
            f.write(str(proc.pid))

        if is_json:
            print(json.dumps({"status": "success", "pid": proc.pid, "port": port}))
        else:
            print_success(f"MCP server started on http://localhost:{port}/mcp (PID {proc.pid})")

    elif args.mcp_cmd == "stop":
        if not os.path.exists(pid_file):
            if is_json:
                print(
                    json.dumps(
                        {
                            "status": "success",
                            "message": "MCP server is not running (no PID file found)",
                        }
                    )
                )
            else:
                print_warning("MCP server is not running (no PID file found)")
            return
        try:
            with open(pid_file) as f:
                pid = int(f.read().strip())
            os.kill(pid, signal.SIGTERM)
            os.remove(pid_file)
            if is_json:
                print(
                    json.dumps({"status": "success", "message": f"MCP server (PID {pid}) stopped"})
                )
            else:
                print_success(f"MCP server (PID {pid}) stopped")
        except ProcessLookupError:
            os.remove(pid_file)
            if is_json:
                print(json.dumps({"status": "success", "message": "Stale PID file cleaned up"}))
            else:
                print_warning("MCP server process not found — cleaned up stale PID file")
        except (OSError, ValueError, TypeError) as e:
            if is_json:
                print(json.dumps({"status": "error", "message": str(e)}))
            else:
                print_error_payload(
                    {
                        "error": {
                            "code": "mcp_stop_failed",
                            "message": str(e),
                            "hint": "check file permissions or kill manually",
                        }
                    },
                    "Stop Error",
                )

    elif args.mcp_cmd == "status":
        running = False
        pid = None
        uptime = None

        if os.path.exists(pid_file):
            try:
                with open(pid_file) as f:
                    pid = int(f.read().strip())
                os.kill(pid, 0)
                running = True
            except (ProcessLookupError, ValueError):
                pass

        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2.0) as resp:
                data = json.loads(resp.read())
                uptime = data.get("uptime")
                running = True
        except (OSError, TimeoutError, ValueError, json.JSONDecodeError):  # daemon not responding
            pass

        if is_json:
            print(json.dumps({"online": running, "pid": pid, "port": port, "uptime": uptime}))
            return

        if running:
            pid_str = f" (PID {pid})" if pid else ""
            uptime_str = f", uptime {uptime:.1f}s" if uptime is not None else ""
            print_success(
                f"MCP server is RUNNING on http://localhost:{port}/mcp{pid_str}{uptime_str}"
            )
        else:
            print_warning(f"MCP server is NOT running on port {port}")
    else:
        if is_json:
            print(
                json.dumps(
                    {"status": "error", "message": f"Unknown mcp subcommand: {args.mcp_cmd}"}
                )
            )
        else:
            print_error_payload(
                {
                    "error": {
                        "code": "unknown_command",
                        "message": f"Unknown mcp subcommand: {args.mcp_cmd}",
                    }
                },
                "Usage Error",
            )


def register_mcp_parser(subparsers: argparse._SubParsersAction) -> None:
    """Register bos mcp subcommand group."""
    mcp_parser = subparsers.add_parser(
        "mcp",
        help="Manage the cross-process MCP server",
        description=(
            "Manage the B-OS Model Context Protocol (MCP) server.\n\n"
            "The MCP server enables cross-process context sharing between agents\n"
            "and external tools via a long-running background process.\n\n"
            "MCP is an ecosystem growth surface, not the runtime core default path.\n"
            "Discover capability first, then use `bos mcp status` to confirm bridge readiness.\n\n"
            "  start   — launch MCP server in the background\n"
            "  stop    — stop the running MCP server\n"
            "  status  — show current port and uptime\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bos mcp start               # launch MCP server\n"
            "  bos mcp status              # check port and uptime\n"
            "  bos mcp stop                # graceful shutdown\n"
        ),
    )
    mcp_parser.add_argument("--json", action="store_true", help="Output as JSON")
    mcp_subparsers = mcp_parser.add_subparsers(dest="mcp_cmd", required=True)
    mcp_subparsers.add_parser("start", help="Start MCP server in the background")
    mcp_subparsers.add_parser("stop", help="Stop the running MCP server")
    mcp_subparsers.add_parser("status", help="Show MCP server status (port / uptime)")

    mcp_parser.set_defaults(func=handle_mcp)
