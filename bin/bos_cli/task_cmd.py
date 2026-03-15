"""
---
Type: Tool
Status: ACTIVE
Version: 1.1.0
Owner: "@Builder"
Layer: L0
Summary: bos task — Unified Swarm Task Lifecycle Management (submit, list, status, watch).
Tags:
  - cli
  - tasks
  - observability
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path
from typing import Any

from .api_client import DaemonConnectionError, bos_call
from .main import _print_error_payload
from .ui import console, create_table, print_error, print_info, print_success, print_warning

_log = logging.getLogger(__name__)

PROJECT_ROOT: Path = Path(os.environ.get("BOS_ROOT", Path(__file__).resolve().parents[2]))
TASKS_DIR: Path = PROJECT_ROOT / "data" / "tasks"

# Exit codes (POSIX convention)
EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2

# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------

def handle_task_submit(args: argparse.Namespace) -> None:
    import yaml
    from rich.live import Live
    from rich.prompt import Confirm
    from rich.spinner import Spinner

    is_json = getattr(args, "json", False)
    intent_data: dict[str, Any] = {}
    
    if args.file:
        try:
            with open(args.file) as f:
                intent_data = yaml.safe_load(f)
        except (yaml.YAMLError, ValueError, OSError) as e:
            if is_json:
                print(json.dumps({"status": "error", "message": f"Failed to read intent file: {e}"}))
            else:
                _print_error_payload({"error": {"code": "invalid_yaml", "message": str(e), "hint": "verify the file path exists and contains valid YAML"}}, "Input Error")
            return
    elif args.intent:
        intent_data = {"goal": args.intent}
    else:
        if is_json:
            print(json.dumps({"status": "error", "message": "You must provide either --file or --intent"}))
        else:
            _print_error_payload({"error": {"code": "missing_argument", "message": "You must provide either --file or --intent", "hint": "bos task submit --intent 'Do something'"}}, "Usage Error")
        return

    # ── IntentClassifier ───────────
    intent_text = intent_data.get("goal", "") or ""
    try:
        from organs.D_Execution.organs.intent_classifier import IntentClassifier

        _clf = IntentClassifier()
        _result = _clf.classify(intent_text)
        if not is_json:
            _swarm_flag = "triggering swarm mode" if _result.level.value != "SIMPLE" else "direct execution"
            console.print(
                f"🔍 [bold]Intent complexity:[/bold] {_result.level.value} "
                f"(confidence: {_result.confidence:.2f}) — "
                f"{_swarm_flag} with {_result.suggested_swarm_size} worker(s)"
            )
        intent_data["_classification"] = {
            "level": _result.level.value,
            "confidence": _result.confidence,
            "rationale": _result.rationale,
            "suggested_swarm_size": _result.suggested_swarm_size,
            "suggested_roles": _result.suggested_roles,
        }
    except (OSError, ImportError, KeyError, AttributeError) as _clf_err:
        if not is_json:
            print_warning(f"IntentClassifier unavailable (non-fatal): {_clf_err}")

    if not is_json:
        console.print(
            f"📄 [bold cyan]Intent Payload:[/bold cyan]\n{yaml.dump(intent_data, default_flow_style=False)}"
        )

    if not args.yes and not is_json:
        if not sys.stdin.isatty():
            _print_error_payload({"error": {"code": "non_interactive", "message": "Non-interactive session detected.", "hint": "Re-run with --yes to skip confirmation."}}, "Usage Error")
            sys.exit(EXIT_USAGE)
        if not Confirm.ask("Do you want to submit this intent to the Swarm?"):
            print_warning("Aborted.")
            return

    # Submission
    try:
        if not is_json:
            with Live(Spinner("dots", text="Submitting intent to Z-Microkernel..."), transient=True) as live:
                result = bos_call("bos://execution/intent/digest", intent_data)
                time.sleep(0.5)
        else:
            result = bos_call("bos://execution/intent/digest", intent_data)
    except DaemonConnectionError as e:
        if is_json:
            print(json.dumps({"status": "error", "message": "Daemon unreachable"}))
        else:
            _print_error_payload({"error": {"code": "daemon_unreachable", "message": "Daemon unreachable", "hint": "Try: bos daemon start — then retry bos task submit"}}, "Daemon unreachable")
        sys.exit(EXIT_ERROR)
    except (OSError, ValueError) as e:
        if is_json:
            print(json.dumps({"status": "error", "message": str(e)}))
        else:
            _print_error_payload({"error": {"code": "invalid_payload", "message": str(e), "hint": "check your intent payload — use bos task submit --help for usage"}}, "Submission Error")
        sys.exit(EXIT_ERROR)

    if result.get("status") == "success":
        if is_json:
            print(json.dumps(result))
        else:
            print_success(f"Intent accepted! Task ID: {result.get('data', {}).get('task_id', 'unknown')}")
    else:
        if is_json:
            print(json.dumps(result))
        else:
            _print_error_payload(result, "Task submission failed")
        sys.exit(EXIT_ERROR)


def handle_task_list(args: argparse.Namespace) -> None:
    """List recent BOS tasks and their status."""
    show_all: bool = getattr(args, "all", False)
    is_json = getattr(args, "json", False)

    try:
        result = bos_call("bos://execution/task/list")
        if result.get("status") == "success":
            tasks = result.get("data", [])
            if not tasks:
                if is_json:
                    print(json.dumps([]))
                else:
                    print_info("No tasks recorded yet.")
                return

            if is_json:
                print(json.dumps(tasks, indent=2))
                return

            if show_all:
                print_warning("Audit notice: showing private tasks (audit logged)")

            table = create_table("B-OS Swarm Tasks", ["Task ID", "Status", "Phase", "Progress"])
            for t in tasks:
                status = t.get("status", "UNKNOWN")
                status_fmt = f"[green]{status}[/]" if status == "COMPLETED" else f"[yellow]{status}[/]"
                table.add_row(
                    t.get("task_id", "N/A"),
                    status_fmt,
                    t.get("phase", "N/A"),
                    f"{t.get('progress', 0)}%",
                )
            console.print(table)
        else:
            if is_json:
                print(json.dumps(result))
            else:
                _print_error_payload(result, "Failed to list tasks")
    except DaemonConnectionError:
        if is_json:
            print(json.dumps([]))
        else:
            print_info("No tasks recorded yet (Offline).")
    except (OSError, ValueError) as e:
        if is_json:
            print(json.dumps({"status": "error", "message": str(e)}))
        else:
            _print_error_payload({"error": {"code": "daemon_error", "message": str(e), "hint": "Try: bos daemon start — daemon may not be running"}}, "List Error")


def handle_task_status(args: argparse.Namespace) -> None:
    is_json = getattr(args, "json", False)
    try:
        result = bos_call("bos://execution/task/status", {"task_id": args.task_id})
        if result.get("status") == "success":
            data = result.get("data", {})
            if is_json:
                print(json.dumps(result))
                return

            console.rule(f"[bold magenta]Task Status: {args.task_id}")
            console.print(f"**Intent**: {data.get('intent', 'N/A')}")
            console.print(f"**Phase**: {data.get('phase', 'N/A')}")
            console.print(f"**Worker**: {data.get('assigned_worker', 'Unassigned')}")

            progress = data.get("progress", 0)
            bar_len = 40
            filled = int(bar_len * progress / 100)
            bar = "█" * filled + "░" * (bar_len - filled)
            console.print(f"**Progress**: [{bar}] {progress}%")

            if data.get("error"):
                console.print(f"[red]**Error**:[/] {data.get('error')}")
        else:
            if is_json:
                print(json.dumps(result))
            else:
                # Add "Did you mean?" diagnostic hint
                _print_error_payload({"error": {
                    "code": result.get("error", {}).get("code", "unknown"),
                    "message": result.get("message", "Failed to get task status"),
                    "hint": "Check if the task ID is correct. Did you mean to run 'bos task list'?"
                }}, "Status Error")
            sys.exit(EXIT_ERROR)
    except DaemonConnectionError as e:
        if is_json:
            print(json.dumps({"status": "error", "message": "Daemon unreachable"}))
        else:
            _print_error_payload({"error": {"code": "daemon_unreachable", "message": "Daemon unreachable", "hint": f"Try: bos daemon start — then retry bos task status {args.task_id}"}}, "Daemon Error")
        sys.exit(EXIT_ERROR)
    except (ValueError, TypeError) as e:
        if is_json:
            print(json.dumps({"status": "error", "message": str(e)}))
        else:
            _print_error_payload({"error": {"code": "invalid_args", "message": str(e), "hint": "verify the task ID — use bos task list to see active tasks"}}, "Input Error")
        sys.exit(EXIT_ERROR)


def handle_task_watch(args: argparse.Namespace) -> None:
    """Watch running BOS task execution in real-time."""
    import click
    
    task_id: str | None = getattr(args, "task_id", None)
    follow: bool = getattr(args, "follow", False)
    is_json = getattr(args, "json", False)

    if not task_id:
        if is_json:
            print(json.dumps({"status": "error", "message": "task_id is required"}))
        else:
            _print_error_payload({"error": {"code": "missing_arg", "message": "task_id is required for watch command.", "hint": "bos task watch <task_id>"}}, "Usage Error")
        return

    if is_json:
        # For JSON, just return the current status once (watch is interactive by nature)
        handle_task_status(args)
        return

    click.echo(f"👁  Watching task {task_id}...")
    max_polls: int | None = None if follow else 15
    polls = 0
    last_status: str | None = None

    while True:
        try:
            result = bos_call("bos://execution/task/status", {"task_id": task_id})
            data = result.get("data", {})
            status = data.get("status", "unknown")
            
            if status != last_status:
                ts = time.strftime("%H:%M:%S")
                click.echo(f"  [{ts}] Status: {status}")
                if data.get("error"):
                    click.echo(f"  [Error]: {data.get('error')}")
                last_status = status

            if status in ("COMPLETED", "FAILED", "ERROR"):
                click.echo(f"✅ Task {task_id} finished with status: {status}")
                break
        except Exception:
            click.echo(f"Task connection lost for {task_id}")
            break

        polls += 1
        if max_polls is not None and polls >= max_polls:
            click.echo(f"⏰ Watch timeout after {polls * 2}s. Task still running.")
            break

        time.sleep(2)


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------

def handle_task(args: argparse.Namespace) -> None:
    subcmd = getattr(args, "task_cmd", None)
    if subcmd == "submit":
        handle_task_submit(args)
    elif subcmd == "list":
        handle_task_list(args)
    elif subcmd == "status":
        handle_task_status(args)
    elif subcmd == "watch":
        handle_task_watch(args)
    else:
        if getattr(args, "json", False):
            print(json.dumps({"status": "error", "message": f"Unknown task subcommand: {subcmd}"}))
        else:
            _print_error_payload({"error": {"code": "unknown_command", "message": f"Unknown task subcommand: {subcmd}", "hint": "Valid subcommands: submit | list | status | watch"}}, "Usage Error")

def register_task_parser(subparsers: argparse._SubParsersAction) -> None:
    task_parser = subparsers.add_parser("task", help="Manage and monitor B-OS tasks")
    task_sub = task_parser.add_subparsers(dest="task_cmd", required=True)

    # submit
    submit_p = task_sub.add_parser("submit", help="Submit a new intent to the Swarm")
    submit_p.add_argument("--intent", help="Natural language intent/goal")
    submit_p.add_argument("--file", "-f", help="Path to a YAML intent specification")
    submit_p.add_argument("--yes", "-y", action="store_true", help="Skip confirmation prompt")
    submit_p.add_argument("--json", action="store_true", default=False, help="Output as machine-readable JSON")

    # list
    list_p = task_sub.add_parser("list", help="List recent BOS tasks and their status")
    list_p.add_argument("--all", action="store_true", dest="all", help="Show private tasks")
    list_p.add_argument("--json", action="store_true", default=False, help="Output as machine-readable JSON")

    # status
    status_p = task_sub.add_parser("status", help="Get detailed status of a specific task")
    status_p.add_argument("task_id", help="Task ID to inspect")
    status_p.add_argument("--json", action="store_true", default=False, help="Output as machine-readable JSON")

    # watch
    watch_p = task_sub.add_parser("watch", help="Watch task execution in real-time")
    watch_p.add_argument("task_id", nargs="?", help="Task ID to watch")
    watch_p.add_argument("--follow", action="store_true", help="Poll indefinitely until task reaches done/failed")
    watch_p.add_argument("--json", action="store_true", default=False, help="Output as machine-readable JSON (falls back to status)")

    task_parser.set_defaults(func=handle_task)
