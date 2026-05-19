from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos execution — CLI surface for Execution Engine management."
Tags:
  - cli
  - execution
  - tasks
  - workers
  - swarm
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution ≡ Module
# 内涵 ≝ {Execution}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Execution)}
# 功能 ⊢ {Init_Execution, Execute_Execution, Validate_Execution}
# =============================================================================



# =============================================================================
# B-OS Execution CLI Surface
#
# Exposes Execution Engine management via CLI:
# - Task queue inspection and management
# - Worker pool status and capabilities
# - Execution history and results
# - Symphony protocol interactions
#
# Security: most bos execution commands work primarily through daemon RPC.
# Collective synthesis runs locally against the in-process execution stack.
# =============================================================================
import argparse
import asyncio
import json
from pathlib import Path

# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------
from typing import Any, TypeAlias

import click

# Import shared utilities
from .api_client import DaemonConnectionError, bos_call
from .ui import (
    console,
    create_table,
    print_info,
)

JSONScalar: TypeAlias = "str | int | float | bool | None"
JSONValue: TypeAlias = "JSONScalar | list[JSONValue] | dict[str, JSONValue]"


def handle_execution_queue(args: argparse.Namespace) -> None:
    """查看任务队列

    显示当前待处理、进行中和已完成的任务列表。
    """
    status_filter: str | None = getattr(args, "status", None)
    limit: int = getattr(args, "limit", 50)
    as_json: bool = getattr(args, "json", False)

    try:
        result = bos_call("bos://execution/queue/list", {"limit": limit})

        if result.get("status") != "success":
            print_error_payload(result, "Failed to fetch task queue")
            return

        tasks = result.get("data", [])

        # 应用状态过滤
        if status_filter:
            tasks = [t for t in tasks if t.get("status") == status_filter]

        if as_json:
            click.echo(json.dumps(tasks, indent=2, ensure_ascii=False))
            return

        if not tasks:
            print_info(
                "No tasks found" + (f" with status '{status_filter}'" if status_filter else "")
            )
            return

        table = create_table(
            f"Task Queue ({len(tasks)} tasks)",
            ["Task ID", "Intent", "Status", "Priority", "Worker", "Created"],
        )

        for t in tasks[:limit]:
            task_id = t.get("task_id", "?")[:12]
            intent = str(t.get("intent", ""))[:40]
            status = t.get("status", "UNKNOWN")
            priority = t.get("priority", "P2")
            worker = t.get("assigned_worker", "--")
            created = t.get("created_at", "--")

            # 状态颜色
            status_fmt = status
            if status == "completed":
                status_fmt = f"[green]{status}[/]"
            elif status == "failed":
                status_fmt = f"[red]{status}[/]"
            elif status == "running":
                status_fmt = f"[yellow]{status}[/]"

            table.add_row(task_id, intent, status_fmt, priority, worker, str(created))

        console.print(table)

    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Try: bos daemon start — execution queue requires daemon connection")


def handle_execution_workers(args: argparse.Namespace) -> None:
    """查看Worker状态

    显示所有已注册Worker的状态、能力和EU使用情况。
    """
    capability_filter: str | None = getattr(args, "capability", None)
    as_json: bool = getattr(args, "json", False)

    try:
        result = bos_call("bos://execution/workers/list")

        if result.get("status") != "success":
            print_error_payload(result, "Failed to fetch workers")
            return

        workers = result.get("data", [])

        # 应用能力过滤
        if capability_filter:
            workers = [w for w in workers if capability_filter in w.get("capabilities", [])]

        if as_json:
            click.echo(json.dumps(workers, indent=2, ensure_ascii=False))
            return

        if not workers:
            print_info(
                "No workers found"
                + (f" with capability '{capability_filter}'" if capability_filter else "")
            )
            return

        table = create_table(
            f"Worker Pool ({len(workers)} workers)",
            ["Worker ID", "Type", "State", "EU Budget", "Consumed", "Capabilities"],
        )

        for w in workers:
            worker_id = w.get("worker_id", "?")[:16]
            worker_type = w.get("worker_type", "unknown")
            state = w.get("state", "UNKNOWN")
            budget = w.get("eu_budget", 0)
            consumed = w.get("eu_consumed", 0)
            caps = w.get("capabilities", [])

            # 状态颜色
            state_fmt = state
            if state == "ACTIVE":
                state_fmt = f"[green]{state}[/]"
            elif state == "IDLE":
                state_fmt = f"[dim]{state}[/]"
            elif state == "FAILED":
                state_fmt = f"[red]{state}[/]"

            # 能力列表
            caps_str = ", ".join(caps[:3])
            if len(caps) > 3:
                caps_str += f" +{len(caps) - 3}"

            # EU百分比
            pct = (consumed / budget * 100) if budget > 0 else 0
            eu_str = f"{consumed:.1f}/{budget:.1f} ({pct:.0f}%)"

            table.add_row(worker_id, worker_type, state_fmt, eu_str, caps_str)

        console.print(table)

    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Try: bos daemon start — worker status requires daemon connection")


def handle_execution_history(args: argparse.Namespace) -> None:
    """执行历史

    显示任务执行历史记录。
    """
    limit: int = getattr(args, "limit", 50)
    task_id: str | None = getattr(args, "task_id", None)
    as_json: bool = getattr(args, "json", False)

    try:
        payload = {"limit": limit}
        if task_id:
            payload["task_id"] = task_id

        result = bos_call("bos://execution/history/list", payload)

        if result.get("status") != "success":
            print_error_payload(result, "Failed to fetch execution history")
            return

        history = result.get("data", [])

        if as_json:
            click.echo(json.dumps(history, indent=2, ensure_ascii=False))
            return

        if not history:
            print_info("No execution history found" + (f" for task '{task_id}'" if task_id else ""))
            return

        table = create_table(
            f"Execution History ({len(history)} records)",
            ["Task ID", "Worker", "Success", "Quality", "Duration", "EU", "Timestamp"],
        )

        for h in history[:limit]:
            t_id = h.get("task_id", "?")[:12]
            worker = h.get("worker_id", "?")[:12]
            success = h.get("success", False)
            quality = h.get("quality_score", 0)
            duration = h.get("duration_s", 0)
            eu = h.get("eu_consumed", 0)
            ts = h.get("timestamp", "--")

            success_fmt = "[green]✓[/]" if success else "[red]✗[/]"
            quality_str = f"{quality:.2f}" if quality > 0 else "N/A"

            table.add_row(
                t_id, worker, success_fmt, quality_str, f"{duration:.1f}s", f"{eu:.1f}", str(ts)
            )

        console.print(table)

    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Try: bos daemon start — execution history requires daemon connection")


def handle_execution_capabilities(args: argparse.Namespace) -> None:
    """能力列表

    显示系统中所有可用的Worker能力。
    """
    search: str | None = getattr(args, "search", None)
    as_json: bool = getattr(args, "json", False)

    try:
        result = bos_call("bos://execution/capabilities/list")

        if result.get("status") != "success":
            print_error_payload(result, "Failed to fetch capabilities")
            return

        capabilities = result.get("data", [])

        # 应用搜索过滤
        if search:
            search_lower = search.lower()
            capabilities = [
                c
                for c in capabilities
                if search_lower in c.get("name", "").lower()
                or search_lower in c.get("description", "").lower()
            ]

        if as_json:
            click.echo(json.dumps(capabilities, indent=2, ensure_ascii=False))
            return

        if not capabilities:
            print_info("No capabilities found" + (f" matching '{search}'" if search else ""))
            return

        # 按类别分组
        by_category: dict[str, list[dict]] = {}
        for cap in capabilities:
            cat = cap.get("category", "general")
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(cap)

        console.print(f"[bold]Available Capabilities[/] ({len(capabilities)} total)")
        console.print()

        for cat, caps in sorted(by_category.items()):
            console.print(f"[bold cyan]{cat.upper()}[/]")
            for cap in caps:
                name = cap.get("name", "?")
                desc = cap.get("description", "")
                workers = cap.get("worker_count", 0)
                console.print(f"  • [bold]{name}[/] ({workers} workers)")
                if desc:
                    console.print(f"    {desc}")
            console.print()

    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Try: bos daemon start — capabilities require daemon connection")


def handle_execution_symphony(args: argparse.Namespace) -> None:
    """Symphony协议状态

    显示Symphony多阶段协议的执行状态。
    """
    as_json: bool = getattr(args, "json", False)

    try:
        result = bos_call("bos://execution/symphony/status")

        if result.get("status") != "success":
            print_error_payload(result, "Failed to fetch Symphony status")
            return

        status = result.get("data", {})

        if as_json:
            click.echo(json.dumps(status, indent=2, ensure_ascii=False))
            return

        console.print("[bold]Symphony Protocol Status[/]")
        console.print("=" * 50)
        console.print()

        # 显示阶段状态
        stages = status.get("stages", [])
        for stage in stages:
            stage_name = stage.get("name", "?")
            stage_status = stage.get("status", "unknown")
            progress = stage.get("progress", 0)

            console.print(f"  [{stage_status}] {stage_name} - {progress}%")

        # 显示总体状态
        console.print()
        console.print(f"Active Tasks: {status.get('active_tasks', 0)}")
        console.print(f"Completed Tasks: {status.get('completed_tasks', 0)}")
        console.print(f"Failed Tasks: {status.get('failed_tasks', 0)}")

    except DaemonConnectionError as e:
        print_error_payload(e.to_payload(), "Daemon unreachable")
        print_info("Try: bos daemon start — Symphony status requires daemon connection")


def _load_json_payload(raw: str | None, *, field_name: str) -> JSONValue:
    """Load JSON either from an inline string or from a file path."""
    if raw is None:
        return None

    candidate = Path(raw)
    text = candidate.read_text(encoding="utf-8") if candidate.exists() else raw
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON for {field_name}: {exc}") from exc


def _normalize_allowed_keys(raw: str | None) -> list[str] | None:
    """Normalize allowed_keys from a comma-separated string."""
    if raw is None:
        return None
    keys = [part.strip() for part in raw.split(",")]
    normalized = [key for key in keys if key]
    return normalized or None


async def _run_collective_synthesis(
    vision: str,
    tasks: list[dict[str, object]],
    *,
    context: dict[str, object] | None = None,
    allowed_keys: list[str] | None = None,
) -> dict[str, object]:
    """Run sub-agent dispatch and synthesize the final response."""
    from organs.D_Execution.organs.sub_agent_runner import SubAgentRunner
    from organs.D_Execution.organs.synthesis_engine import SynthesisEngine

    runner = SubAgentRunner()
    results = await runner.run_batch(tasks, context=context, allowed_keys=allowed_keys)
    engine = SynthesisEngine()
    summary = await engine.synthesize(vision, results)
    return {
        "vision": vision,
        "results": results,
        "summary": summary,
        "complete": engine.is_complete(results),
    }


def handle_execution_synthesize(args: argparse.Namespace) -> None:
    """Dispatch a batch of sub-agents and synthesize the results locally."""
    vision = str(getattr(args, "vision", "")).strip()
    if not vision:
        print_error_payload({"message": "vision is required"}, "Invalid request")
        sys.exit(1)

    try:
        raw_tasks = _load_json_payload(getattr(args, "tasks_json", None), field_name="tasks_json")
        raw_context = _load_json_payload(getattr(args, "context_json", None), field_name="context_json")
        allowed_keys = _normalize_allowed_keys(getattr(args, "allowed_keys", None))
    except ValueError as exc:
        print_error_payload({"message": str(exc)}, "Invalid request")
        sys.exit(1)

    if not isinstance(raw_tasks, list) or not all(isinstance(item, dict) for item in raw_tasks):
        print_error_payload({"message": "tasks_json must decode to a list"}, "Invalid request")
        sys.exit(1)
    tasks: list[dict[str, object]] = [dict(item) for item in raw_tasks]

    context: dict[str, object] | None = None
    if raw_context is not None and not isinstance(raw_context, dict):
        print_error_payload({"message": "context_json must decode to an object"}, "Invalid request")
        sys.exit(1)
    if isinstance(raw_context, dict):
        context = dict(raw_context)

    try:
        payload = asyncio.run(
            _run_collective_synthesis(
                vision,
                tasks,
                context=context,
                allowed_keys=allowed_keys,
            )
        )
    except Exception as exc:  # noqa: BLE001
        print_error_payload({"message": str(exc)}, "Collective synthesis failed")
        sys.exit(1)

    if getattr(args, "json", False):
        click.echo(json.dumps(payload, indent=2, ensure_ascii=False))
        return

    print_info(f"Vision: {payload['vision']}")
    print_info(f"Complete: {payload['complete']}")
    print_info(f"Summary: {payload['summary']}")
    if payload["results"]:
        console.print()
        table = create_table("Collective Synthesis Results", ["Task", "Status", "Result"])
        for item in payload["results"]:
            result = item.get("result")
            if isinstance(result, dict):
                result_repr = json.dumps(result, ensure_ascii=False)
            else:
                result_repr = str(result)
            table.add_row(
                str(item.get("id", "")),
                str(item.get("status", "")),
                result_repr[:80],
            )
        console.print(table)


# 辅助函数：打印错误payload
def print_error_payload(payload: dict[str, Any], title: str = "Error") -> None:
    """打印错误响应"""
    console.print(f"[red][bold]✗ {title}[/][/]")
    if isinstance(payload, dict):
        error = payload.get("error", {})
        if isinstance(error, dict):
            message = error.get("message", str(payload))
        else:
            message = str(payload)
        console.print(f"  {message}")

        hint = payload.get("hint") or error.get("hint")
        if hint:
            console.print(f"  [dim]Hint: {hint}[/]")
    else:
        console.print(f"  {payload}")


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_execution_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    """Register `bos execution` subcommand group."""
    exec_parser = subparsers.add_parser(
        "execution",
        help="Manage Execution Engine: tasks, workers, capabilities, and synthesis",
    )
    exec_sub = exec_parser.add_subparsers(dest="execution_cmd", metavar="<command>")
    exec_sub.required = True

    # bos execution queue
    p_queue = exec_sub.add_parser("queue", help="查看任务队列状态")
    p_queue.add_argument(
        "--status",
        choices=["pending", "running", "completed", "failed"],
        help="按状态过滤任务",
    )
    p_queue.add_argument("--limit", type=int, default=50, help="最大任务数")
    p_queue.add_argument("--json", action="store_true", help="JSON格式输出")
    p_queue.set_defaults(func=handle_execution_queue)

    # bos execution workers
    p_workers = exec_sub.add_parser("workers", help="查看Worker池状态和能力")
    p_workers.add_argument(
        "--capability",
        help="按能力过滤Worker",
    )
    p_workers.add_argument("--json", action="store_true", help="JSON格式输出")
    p_workers.set_defaults(func=handle_execution_workers)

    # bos execution history
    p_history = exec_sub.add_parser("history", help="查看任务执行历史")
    p_history.add_argument(
        "--task-id",
        help="按任务ID过滤",
    )
    p_history.add_argument("--limit", type=int, default=50, help="最大记录数")
    p_history.add_argument("--json", action="store_true", help="JSON格式输出")
    p_history.set_defaults(func=handle_execution_history)

    # bos execution capabilities
    p_caps = exec_sub.add_parser("capabilities", help="列出所有可用能力")
    p_caps.add_argument(
        "--search",
        help="搜索能力名称或描述",
    )
    p_caps.add_argument("--json", action="store_true", help="JSON格式输出")
    p_caps.set_defaults(func=handle_execution_capabilities)

    # bos execution symphony
    p_symphony = exec_sub.add_parser("symphony", help="Symphony协议状态")
    p_symphony.add_argument("--json", action="store_true", help="JSON格式输出")
    p_symphony.set_defaults(func=handle_execution_symphony)

    # bos execution synthesize
    p_synthesize = exec_sub.add_parser(
        "synthesize",
        help="Dispatch sub-agents and synthesize the results locally",
    )
    p_synthesize.add_argument(
        "--vision",
        required=True,
        help="Original mission or vision to summarize",
    )
    p_synthesize.add_argument(
        "--tasks-json",
        required=True,
        help="Inline JSON string or file path with a list of sub-agent tasks",
    )
    p_synthesize.add_argument(
        "--context-json",
        help="Inline JSON string or file path with shared context",
    )
    p_synthesize.add_argument(
        "--allowed-keys",
        help="Comma-separated whitelist of context keys to pass to sub-agents",
    )
    p_synthesize.add_argument("--json", action="store_true", help="JSON格式输出")
    p_synthesize.set_defaults(func=handle_execution_synthesize)
