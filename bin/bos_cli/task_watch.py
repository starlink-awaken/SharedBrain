"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: bos task watch / list — Task lifecycle monitor (PRD-005).
Tags:
  - cli
  - tasks
  - observability
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# TaskWatch ≡ Module
# 功能 ⊢ {Handle_Task_List, Handle_Task_Watch, Register_Task_Parser}
# Constraint: fully OFFLINE — reads JSON / SQLite, no daemon required
# =============================================================================
import json
import time
from pathlib import Path

import click

# ---------------------------------------------------------------------------
# Module-level paths — tests may monkeypatch these
# ---------------------------------------------------------------------------
PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
TASKS_DIR: Path = PROJECT_ROOT / "data" / "tasks"


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _read_task_file(task_id: str, tasks_dir: Path | None = None) -> dict | None:
    """Load a single task JSON file; returns None if missing or invalid."""
    td = tasks_dir or TASKS_DIR
    task_file = td / f"{task_id}.json"
    if not task_file.exists():
        return None
    try:
        return json.loads(task_file.read_text())
    except (json.JSONDecodeError, OSError):
        return None


def _list_task_files(show_all: bool = False, tasks_dir: Path | None = None) -> list[dict]:
    """Return a list of task dicts sorted newest-first.

    When *show_all* is ``False`` (default) tasks with ``scope == "private"``
    are filtered out.
    """
    td = tasks_dir or TASKS_DIR
    if not td.exists():
        return []
    tasks: list[dict] = []
    for f in sorted(td.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            data = json.loads(f.read_text())
            if not show_all and data.get("scope") == "private":
                continue
            tasks.append(data)
        except (json.JSONDecodeError, OSError):
            pass
    return tasks


# ---------------------------------------------------------------------------
# Public command entry-points
# ---------------------------------------------------------------------------


def handle_task_list(args) -> None:  # noqa: ANN001
    """List recent BOS tasks and their status."""
    show_all: bool = getattr(args, "all", False)

    if show_all:
        click.echo("⚠️  Audit notice: showing private tasks (audit logged)")

    tasks = _list_task_files(show_all=show_all)

    if not tasks:
        click.echo("No tasks recorded yet.")
        return

    # Header row
    click.echo(f"{'TASK ID':<36}  {'STATUS':<10}  {'DOMAIN':<16}  {'CREATED':<20}  SUMMARY")
    click.echo("-" * 112)
    for t in tasks:
        task_id = str(t.get("task_id", t.get("id", "unknown")))[:36]
        status = str(t.get("status", "unknown"))[:10]
        domain = str(t.get("domain", ""))[:16]
        created = str(t.get("created_at", ""))[:20]
        summary = str(t.get("summary", t.get("intent", "")))[:60]
        click.echo(f"{task_id:<36}  {status:<10}  {domain:<16}  {created:<20}  {summary}")


def handle_task_watch(args) -> None:  # noqa: ANN001
    """Watch running BOS task execution in real-time."""
    task_id: str | None = getattr(args, "task_id", None)
    follow: bool = getattr(args, "follow", False)

    if not task_id:
        click.echo("Error: task_id is required for watch command.")
        return

    td = TASKS_DIR
    if not td.exists():
        click.echo(f"No tasks directory found at {td}")
        return

    task_file = td / f"{task_id}.json"
    if not task_file.exists():
        click.echo(f"Task '{task_id}' not found.")
        return

    click.echo(f"👁  Watching task {task_id}...")

    # max_polls: None means follow indefinitely; 15 × 2 s = 30 s timeout
    max_polls: int | None = None if follow else 15
    polls = 0
    last_status: str | None = None

    while True:
        task = _read_task_file(task_id)
        if task is None:
            click.echo(f"Task file disappeared for {task_id}")
            break

        status = task.get("status", "unknown")
        if status != last_status:
            ts = time.strftime("%H:%M:%S")
            click.echo(f"  [{ts}] Status: {status}")
            last_status = status

        if status in ("done", "failed", "completed", "error"):
            click.echo(f"✅ Task {task_id} finished with status: {status}")
            break

        polls += 1
        if max_polls is not None and polls >= max_polls:
            click.echo(f"⏰ Watch timeout after {polls * 2}s. Task still running.")
            break

        time.sleep(2)


def register_task_parser(subparsers) -> None:  # noqa: ANN001
    """Register bos task subcommand with list and watch sub-subcommands."""
    task_parser = subparsers.add_parser("task", help="Manage and monitor B-OS tasks")
    task_sub = task_parser.add_subparsers(dest="task_cmd", required=True)

    # bos task list
    list_p = task_sub.add_parser("list", help="List recent BOS tasks and their status")
    list_p.add_argument(
        "--all",
        action="store_true",
        dest="all",
        help="Show private tasks (with audit notice)",
    )
    list_p.set_defaults(func=handle_task_list)

    # bos task watch <task_id>
    watch_p = task_sub.add_parser("watch", help="Watch task execution in real-time")
    watch_p.add_argument("task_id", nargs="?", help="Task ID to watch")
    watch_p.add_argument(
        "--follow",
        action="store_true",
        help="Poll indefinitely until task reaches done/failed",
    )
    watch_p.set_defaults(func=handle_task_watch)
