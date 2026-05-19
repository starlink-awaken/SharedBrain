from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Helpers ≡ Module
# 内涵 ≝ {Helpers}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Helpers)}
# 功能 ⊢ {Init_Helpers, Execute_Helpers, Validate_Helpers}
# =============================================================================

# ---
# domain: D-Gateway
# layer: interfaces/tools
# status: active
# ---

from .models import Task, TaskPriority, TaskStatusEnum


def _todoist_priority(p: int) -> TaskPriority:
    return {4: TaskPriority.P1, 3: TaskPriority.P2, 2: TaskPriority.P3, 1: TaskPriority.P4}.get(p, TaskPriority.NONE)


def _priority_todoist(p: TaskPriority) -> int:
    return {TaskPriority.P1: 4, TaskPriority.P2: 3, TaskPriority.P3: 2, TaskPriority.P4: 1, TaskPriority.NONE: 1}.get(p, 1)


def _linear_priority(p: int | None) -> TaskPriority:
    if p is None:
        return TaskPriority.NONE
    return {0: TaskPriority.NONE, 1: TaskPriority.P4, 2: TaskPriority.P3, 3: TaskPriority.P2, 4: TaskPriority.P1}.get(p, TaskPriority.NONE)


def _priority_linear(p: TaskPriority) -> int:
    return {TaskPriority.P1: 4, TaskPriority.P2: 3, TaskPriority.P3: 2, TaskPriority.P4: 1, TaskPriority.NONE: 0}.get(p, 0)


def _linear_status(s: str | None) -> TaskStatusEnum:
    if not s:
        return TaskStatusEnum.ACTIVE
    lower = s.lower()
    if "done" in lower or "completed" in lower:
        return TaskStatusEnum.COMPLETED
    if "cancelled" in lower:
        return TaskStatusEnum.CANCELLED
    return TaskStatusEnum.ACTIVE


def _notion_page_to_task(page: dict) -> Task:
    props = page.get("properties", {})
    name_arr = props.get("Name", {}).get("title", [])
    title = "".join(t.get("plain_text", "") for t in name_arr) if name_arr else ""
    status_val = props.get("Status", {}).get("select", {})
    status_str = status_val.get("name", "To Do") if isinstance(status_val, dict) else "To Do"
    prio_val = props.get("Priority", {}).get("select", {})
    prio_str = prio_val.get("name", "None") if isinstance(prio_val, dict) else "None"
    due_arr = props.get("Due Date", {}).get("date", {})
    due = due_arr.get("start") if isinstance(due_arr, dict) else None
    return Task(
        id=page.get("id", ""),
        title=title,
        description="",
        due_date=due,
        priority=_notion_priority(prio_str),
        status=_notion_status(status_str),
        source="notion",
        url=page.get("url"),
    )


def _notion_priority(s: str) -> TaskPriority:
    return {
        "P1": TaskPriority.P1,
        "P2": TaskPriority.P2,
        "P3": TaskPriority.P3,
        "P4": TaskPriority.P4,
    }.get(s.upper(), TaskPriority.NONE)


def _notion_status(s: str) -> TaskStatusEnum:
    lower = s.lower()
    if "done" in lower or "completed" in lower:
        return TaskStatusEnum.COMPLETED
    if "cancelled" in lower or "archived" in lower:
        return TaskStatusEnum.CANCELLED
    return TaskStatusEnum.ACTIVE


def _run_reminders_script(script_str: str) -> list[Task]:
    """Execute an osascript command against Apple Reminders and parse results."""
    import subprocess

    full = f'tell application "Reminders"\n{script_str}end tell'
    try:
        out = subprocess.run(["osascript", "-e", full], capture_output=True, text=True, timeout=10)
        lines = out.stdout.strip().splitlines()
        tasks = []
        for line in lines:
            if ":" in line:
                parts = line.split(":", 1)
                tid = parts[0].strip()
                name = parts[1].strip().strip('"')
                tasks.append(Task(id=tid, title=name, source="apple_reminders"))
        return tasks
    except Exception:  # noqa: BLE001
        return []
