from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.2.0
Owner: "@Builder"
Layer: L0
Summary: bos task — Unified Swarm Task Lifecycle Management (submit, list, status, watch) + HEADLESS MODE.
Tags:
  - cli
  - tasks
  - observability
  - headless
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Task Cmd ≡ Module
# 内涵 ≝ {Task, Cmd}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, TaskCmd)}
# 功能 ⊢ {Task_Cmd, Init_Task, Validate_Cmd}
# =============================================================================



import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path
from typing import Any

from .api_client import DaemonConnectionError, bos_call
from .approval import emit_approval_journey_hints, emit_approval_preflight
from .ui import (
    console,
    create_table,
    print_error_payload,
    print_info,
    print_success,
    print_warning,
)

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


def _unwrap_success_data(result: dict[str, Any]) -> Any:
    data = result.get("data")
    if isinstance(data, dict) and data.get("status") == "success" and "data" in data:
        return data.get("data")
    return data


def _task_status_next_step(task_id: str, data: dict[str, Any]) -> str:
    status = str(data.get("status") or data.get("status_text") or "").upper()
    if status in {"COMPLETED", "DONE", "FAILED", "ERROR", "CANCELLED"}:
        return f"Next: run bos results show {task_id}."
    if status in {"RUNNING", "IN_PROGRESS", "ACTIVE", "ASSIGNED"}:
        return f"Next: rerun bos task status {task_id} or inspect live activity with bos pulse --limit 10."
    return f"Next: rerun bos task status {task_id} or use bos task list to inspect the queue."


def _resolve_flagship_journey_payload(intent_text: str) -> dict[str, str]:
    try:
        from nucleus.Z_Microkernel.organs.flagship_research_journey import (
            FlagshipResearchJourneyRegistry,
        )

        contract = FlagshipResearchJourneyRegistry().match_goal(intent_text)
    except (ImportError, AttributeError, OSError, ValueError):
        return {}
    if contract is None:
        return {}
    return {
        "journey_id": contract.journey_id,
        "journey_display_name": contract.display_name,
    }


def _emit_task_approval_required(
    result: dict[str, Any],
    *,
    failure_message: str,
    actor_label: str,
) -> None:
    details: list[str] = []
    proposal_id = str(result.get("proposal_id", "") or "").strip()
    if proposal_id:
        details.append(f"proposal_id={proposal_id}")
    approval_type = str(result.get("approval_type", "") or "").strip()
    if approval_type:
        details.append(f"approval_type={approval_type}")
    governance_scope = str(result.get("governance_scope", "") or "").strip()
    if governance_scope:
        details.append(f"governance_scope={governance_scope}")
    blast_radius = str(result.get("blast_radius", "") or "").strip()
    if blast_radius:
        details.append(f"blast_radius={blast_radius}")
    suffix = f" ({', '.join(details)})" if details else ""
    print_warning(f"{failure_message}: approval required{suffix}")

    summary = str(result.get("summary", "") or "").strip()
    if summary:
        console.print(f"Summary: {summary}")
    requested_by = str(result.get("requested_by", "") or "").strip()
    if requested_by:
        console.print(f"Requested by: {requested_by}")
    if approval_type:
        console.print(f"Approval type: {approval_type}")
    if governance_scope:
        console.print(f"Scope: {governance_scope}")
    if blast_radius:
        console.print(f"Blast radius: {blast_radius}")
    required_fields = result.get("required_fields", [])
    if isinstance(required_fields, list) and required_fields:
        console.print(f"Required fields: {', '.join(str(field) for field in required_fields)}")

    emit_approval_preflight(result, actor_label=actor_label)
    print_info("List the current approval queue with `bos approval pending --limit 10`.")
    if proposal_id:
        print_info(f"Inspect this proposal with `bos approval show {proposal_id}`.")
    emit_approval_journey_hints()


def _handle_task_submit_headless(args: argparse.Namespace) -> None:
    """
    艹，无头模式处理器 - 无需 daemon 即可执行简单任务！

    这个SB函数让用户不用等那个慢吞吞的daemon启动，
    直接在本地执行简单任务，5秒搞定！

    Args:
        args: 命令行参数，必须包含 intent
    """
    from nucleus.Z_Microkernel.orchestrator.quick_exec import QuickExec, print_result

    is_json = getattr(args, "json", False)

    # 获取意图
    intent_text = getattr(args, "intent", None)
    if not intent_text:
        if is_json:
            print(
                json.dumps({"status": "error", "message": "--intent is required for headless mode"})
            )
        else:
            print_error_payload(
                {
                    "error": {
                        "code": "missing_intent",
                        "message": "--intent is required for headless mode",
                    }
                },
                "Usage Error",
            )
        sys.exit(EXIT_USAGE)

    # 提取参数
    params = {}
    if hasattr(args, "file") and args.file:
        params["path"] = args.file
    if hasattr(args, "param"):
        for p in args.param:
            if "=" in p:
                k, v = p.split("=", 1)
                params[k] = v

    # 执行
    if not is_json:
        console.print("⚡ [bold yellow]HEADLESS MODE[/bold yellow] - No daemon required!")
        console.print(f"🎯 [bold]Intent:[/bold] {intent_text}")

    exec = QuickExec(timeout=5.0)  # 5秒超时 - 验收标准
    result = exec.execute(intent_text, params)

    # 输出结果
    print_result(result, is_json)

    # 返回码
    if result.status != "success":
        sys.exit(EXIT_ERROR)


def handle_task_submit(args: argparse.Namespace) -> None:
    # 艹，无头模式检查 - 如果用户指定了 --headless，直接本地执行
    headless = getattr(args, "headless", False)

    if headless:
        _handle_task_submit_headless(args)
        return

    # 原来的daemon模式逻辑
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
                print(
                    json.dumps({"status": "error", "message": f"Failed to read intent file: {e}"})
                )
            else:
                print_error_payload(
                    {
                        "error": {
                            "code": "invalid_yaml",
                            "message": str(e),
                            "hint": "verify the file path exists and contains valid YAML",
                        }
                    },
                    "Input Error",
                )
            return
    elif args.intent:
        intent_data = {"goal": args.intent}
    else:
        if is_json:
            print(
                json.dumps(
                    {"status": "error", "message": "You must provide either --file or --intent"}
                )
            )
        else:
            print_error_payload(
                {
                    "error": {
                        "code": "missing_argument",
                        "message": "You must provide either --file or --intent",
                        "hint": "bos task submit --intent 'Do something'",
                    }
                },
                "Usage Error",
            )
        return

    # ── IntentClassifier ───────────
    intent_text = intent_data.get("goal", "") or ""
    try:
        from organs.D_Execution.organs.intent_classifier import IntentClassifier

        _clf = IntentClassifier()
        _result = _clf.classify(intent_text)
        if not is_json:
            _swarm_flag = (
                "triggering swarm mode" if _result.level.value != "SIMPLE" else "direct execution"
            )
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

    for key, value in _resolve_flagship_journey_payload(intent_text).items():
        intent_data.setdefault(key, value)

    if not is_json:
        console.print(
            f"📄 [bold cyan]Intent Payload:[/bold cyan]\n{yaml.dump(intent_data, default_flow_style=False)}"
        )

    if not args.yes and not is_json:
        if not sys.stdin.isatty():
            print_error_payload(
                {
                    "error": {
                        "code": "non_interactive",
                        "message": "Non-interactive session detected.",
                        "hint": "Re-run with --yes to skip confirmation.",
                    }
                },
                "Usage Error",
            )
            sys.exit(EXIT_USAGE)
        if not Confirm.ask("Do you want to submit this intent to the Swarm?"):
            print_warning("Aborted.")
            return

    # Submission
    try:
        if not is_json:
            with Live(
                Spinner("dots", text="Submitting intent to Z-Microkernel..."), transient=True
            ):
                result = bos_call("bos://execution/intent/digest", intent_data)
                time.sleep(0.5)
        else:
            result = bos_call("bos://execution/intent/digest", intent_data)
    except DaemonConnectionError:
        if is_json:
            print(json.dumps({"status": "error", "message": "Daemon unreachable"}))
        else:
            print_error_payload(
                {
                    "error": {
                        "code": "daemon_unreachable",
                        "message": "Daemon unreachable",
                        "hint": (
                            "Run bos daemon start, then retry bos task submit. "
                            "If startup keeps failing, run bos doctor."
                        ),
                    }
                },
                "Daemon unreachable",
            )
        sys.exit(EXIT_ERROR)
    except (OSError, ValueError) as e:
        if is_json:
            print(json.dumps({"status": "error", "message": str(e)}))
        else:
            print_error_payload(
                {
                    "error": {
                        "code": "invalid_payload",
                        "message": str(e),
                        "hint": "check your intent payload — use bos task submit --help for usage",
                    }
                },
                "Submission Error",
            )
        sys.exit(EXIT_ERROR)

    if result.get("status") == "approval_required":
        if is_json:
            print(json.dumps(result))
        else:
            _emit_task_approval_required(
                result,
                failure_message="Task submission blocked",
                actor_label="task submission",
            )
        sys.exit(EXIT_ERROR)
    if result.get("status") == "success":
        if is_json:
            print(json.dumps(result))
        else:
            task_id = result.get("data", {}).get("task_id", "unknown")
            print_success(
                f"Intent accepted! Task ID: {task_id}"
            )
            print_info(f"Next: run bos task status {task_id}.")
            print_info("Use bos task list if you want to inspect the broader queue.")
    else:
        if is_json:
            print(json.dumps(result))
        else:
            print_error_payload(result, "Task submission failed")
        sys.exit(EXIT_ERROR)


def handle_task_list(args: argparse.Namespace) -> None:
    """List recent BOS tasks and their status."""
    show_all: bool = getattr(args, "all", False)
    is_json = getattr(args, "json", False)

    try:
        result = bos_call("bos://execution/task/list")
        if result.get("status") == "success":
            tasks = _unwrap_success_data(result) or []
            if not tasks:
                if is_json:
                    print(json.dumps([]))
                else:
                    print_info("No tasks recorded yet.")
                    print_info('Next: run bos task submit --intent "..." --yes.')
                return

            if is_json:
                print(json.dumps(tasks, indent=2))
                return

            if show_all:
                print_warning("Audit notice: showing private tasks (audit logged)")

            table = create_table("B-OS Swarm Tasks", ["Task ID", "Status", "Phase", "Progress"])
            for t in tasks:
                status = t.get("status", "UNKNOWN")
                status_fmt = (
                    f"[green]{status}[/]" if status == "COMPLETED" else f"[yellow]{status}[/]"
                )
                table.add_row(
                    t.get("task_id", "N/A"),
                    status_fmt,
                    t.get("phase", "N/A"),
                    f"{t.get('progress', 0)}%",
                )
            console.print(table)
            print_info("Next: pick a task ID and run bos task status <task_id>.")
        else:
            if is_json:
                print(json.dumps(result))
            else:
                print_error_payload(result, "Failed to list tasks")
    except DaemonConnectionError:
        if is_json:
            print(json.dumps([]))
        else:
            print_info("Daemon is offline, so remote task history is unavailable.")
            print_info("Next: run bos daemon start, then retry bos task list.")
    except (OSError, ValueError) as e:
        if is_json:
            print(json.dumps({"status": "error", "message": str(e)}))
        else:
            print_error_payload(
                {
                    "error": {
                        "code": "daemon_error",
                        "message": str(e),
                        "hint": "Try: bos daemon start — daemon may not be running",
                    }
                },
                "List Error",
            )


def handle_task_status(args: argparse.Namespace) -> None:
    is_json = getattr(args, "json", False)
    try:
        result = bos_call("bos://execution/task/status", {"task_id": args.task_id})
        if result.get("status") == "success":
            data = _unwrap_success_data(result) or {}
            if is_json:
                normalized = dict(result)
                normalized["data"] = data
                print(json.dumps(normalized))
                return

            console.rule(f"[bold magenta]Task Status: {args.task_id}")
            console.print(f"**Intent**: {data.get('intent', 'N/A')}")
            if data.get("journey_display_name"):
                console.print(f"**Journey**: {data.get('journey_display_name')}")
            console.print(f"**Phase**: {data.get('phase', 'N/A')}")
            console.print(f"**Worker**: {data.get('assigned_worker', 'Unassigned')}")

            progress = data.get("progress", 0)
            bar_len = 40
            filled = int(bar_len * progress / 100)
            bar = "█" * filled + "░" * (bar_len - filled)
            console.print(f"**Progress**: [{bar}] {progress}%")

            if data.get("error"):
                console.print(f"[red]**Error**:[/] {data.get('error')}")
            console.print(_task_status_next_step(args.task_id, data))
        elif result.get("status") == "approval_required":
            if is_json:
                print(json.dumps(result))
            else:
                _emit_task_approval_required(
                    result,
                    failure_message=f"Task {args.task_id} is blocked",
                    actor_label="task status",
                )
            sys.exit(EXIT_ERROR)
        else:
            if is_json:
                print(json.dumps(result))
            else:
                # Add "Did you mean?" diagnostic hint
                print_error_payload(
                    {
                        "error": {
                        "code": result.get("error", {}).get("code", "unknown"),
                        "message": result.get("message", "Failed to get task status"),
                        "hint": "Run 'bos task list' to pick a valid task ID.",
                    }
                },
                "Status Error",
            )
            sys.exit(EXIT_ERROR)
    except DaemonConnectionError:
        if is_json:
            print(json.dumps({"status": "error", "message": "Daemon unreachable"}))
        else:
            print_error_payload(
                {
                    "error": {
                        "code": "daemon_unreachable",
                        "message": "Daemon unreachable",
                        "hint": (
                            f"Run bos daemon start, then retry bos task status {args.task_id}. "
                            "If startup keeps failing, run bos doctor."
                        ),
                    }
                },
                "Daemon Error",
            )
        sys.exit(EXIT_ERROR)
    except (ValueError, TypeError) as e:
        if is_json:
            print(json.dumps({"status": "error", "message": str(e)}))
        else:
            print_error_payload(
                {
                    "error": {
                        "code": "invalid_args",
                        "message": str(e),
                        "hint": "verify the task ID — use bos task list to see active tasks",
                    }
                },
                "Input Error",
            )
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
            print_error_payload(
                {
                    "error": {
                        "code": "missing_arg",
                        "message": "task_id is required for watch command.",
                        "hint": "bos task watch <task_id>",
                    }
                },
                "Usage Error",
            )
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
        except (DaemonConnectionError, OSError, ValueError):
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
            print_error_payload(
                {
                    "error": {
                        "code": "unknown_command",
                        "message": f"Unknown task subcommand: {subcmd}",
                        "hint": "Valid subcommands: submit | list | status | watch",
                    }
                },
                "Usage Error",
            )


def register_task_parser(subparsers: argparse._SubParsersAction) -> None:
    task_parser = subparsers.add_parser("task", help="Manage and monitor B-OS tasks")
    task_sub = task_parser.add_subparsers(dest="task_cmd", required=True)

    # submit
    submit_p = task_sub.add_parser("submit", help="Submit a new intent to the Swarm")
    submit_p.add_argument("--intent", help="Natural language intent/goal")
    submit_p.add_argument("--file", "-f", help="Path to a YAML intent specification")
    submit_p.add_argument("--yes", "-y", action="store_true", help="Skip confirmation prompt")
    submit_p.add_argument(
        "--json", action="store_true", default=False, help="Output as machine-readable JSON"
    )
    # 艹，无头模式参数 - 无需启动daemon！
    submit_p.add_argument(
        "--headless",
        action="store_true",
        default=False,
        help="HEADLESS MODE: Execute without daemon (fast, 5s timeout for simple tasks)",
    )
    submit_p.add_argument(
        "--param",
        action="append",
        default=[],
        help="Additional parameters (e.g., --param path=file.txt)",
    )

    # list
    list_p = task_sub.add_parser("list", help="List recent BOS tasks and their status")
    list_p.add_argument("--all", action="store_true", dest="all", help="Show private tasks")
    list_p.add_argument(
        "--json", action="store_true", default=False, help="Output as machine-readable JSON"
    )

    # status
    status_p = task_sub.add_parser("status", help="Get detailed status of a specific task")
    status_p.add_argument("task_id", help="Task ID to inspect")
    status_p.add_argument(
        "--json", action="store_true", default=False, help="Output as machine-readable JSON"
    )

    # watch
    watch_p = task_sub.add_parser("watch", help="Watch task execution in real-time")
    watch_p.add_argument("task_id", nargs="?", help="Task ID to watch")
    watch_p.add_argument(
        "--follow", action="store_true", help="Poll indefinitely until task reaches done/failed"
    )
    watch_p.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output as machine-readable JSON (falls back to status)",
    )

    task_parser.set_defaults(func=handle_task)
