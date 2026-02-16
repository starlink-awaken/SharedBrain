#!/usr/bin/env python3
"""
Task Scanner — SharedBrain Task Discovery Tool

自动扫描 GLOBAL_TODO.md，提取活跃任务（进行中/待开始），
生成任务索引以优化任务发现链路 (RFC-TDS Quick Win #2)。

Usage:
    python task_scanner.py [options]

Options:
    --update-bulletin   Update Hive/Bulletin.md with the task index
    --dry-run           Print the index to stdout without modifying files

Authority: RFC-TDS-20260214 (Task Dispatch System)
Version: 1.0.0
Author: @Worker-GLM
"""

import re
import sys
from pathlib import Path
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Optional

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
TODO_FILE = ROOT_DIR / "05-actors/04-tasks/global-todo.md"
BULLETIN_FILE = ROOT_DIR / "08-infrastructure/01-hive/Bulletin.md"

TABLE_ROW_REGEX = re.compile(
    r"^\s*\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|"
)

ACTIVE_STATUSES: Dict[str, str] = {
    "🔄": "IN_PROGRESS",
    "⏳": "PENDING",
    "▶▶": "IN_PROGRESS",
    "▷▷": "PENDING",
}


def scan_tasks() -> List[Dict[str, str]]:
    """Scan TODO file and extract active tasks.
    
    Returns:
        List of task dictionaries with id, name, status, owner, section, type
    """
    if not TODO_FILE.exists():
        print(f"Error: {TODO_FILE} not found.")
        return []

    content = TODO_FILE.read_text(encoding="utf-8")
    tasks: List[Dict[str, str]] = []
    current_section = "Unknown"

    for line in content.split("\n"):
        line = line.strip()

        if line.startswith("## "):
            current_section = line.replace("## ", "").strip()
            continue

        match = TABLE_ROW_REGEX.match(line)
        if match:
            task_id = match.group(1).strip()
            task_name = match.group(2).strip()
            status_raw = match.group(3).strip()
            owner = match.group(4).strip()

            if "---" in task_id:
                continue

            status_type = None
            for marker, stype in ACTIVE_STATUSES.items():
                if marker in status_raw:
                    status_type = stype
                    break

            if not status_type:
                if "进行中" in status_raw or "Doing" in status_raw:
                    status_type = "IN_PROGRESS"
                elif "待开始" in status_raw or "To Start" in status_raw:
                    status_type = "PENDING"

            if status_type:
                tasks.append(
                    {
                        "id": task_id,
                        "name": task_name,
                        "status": status_raw,
                        "owner": owner,
                        "section": current_section,
                        "type": status_type,
                    }
                )

    return tasks


def generate_index(tasks: List[Dict[str, str]]) -> str:
    """Generate markdown index from task list.
    
    Args:
        tasks: List of task dictionaries
        
    Returns:
        Formatted markdown string
    """
    if not tasks:
        return "> *当前无活跃任务或待开始任务。*"

    tz = timezone(timedelta(hours=8))
    now = datetime.now(tz).strftime("%Y-%m-%d %H:%M")

    lines = []
    lines.append(f"### 🚀 当前活跃任务索引 (Updated: {now})")
    lines.append("")
    lines.append("| ID | 任务 | 状态 | 负责人 | 阶段 |")
    lines.append("| :--- | :--- | :--- | :--- | :--- |")

    sorted_tasks = sorted(
        tasks, key=lambda x: (0 if x["type"] == "IN_PROGRESS" else 1, x["section"])
    )

    for t in sorted_tasks:
        name = t["name"] if len(t["name"]) < 40 else t["name"][:37] + "..."
        lines.append(
            f"| **{t['id']}** | {name} | {t['status']} | {t['owner']} | {t['section']} |"
        )

    lines.append("")
    lines.append(f"> *数据来源: `05-actors/04-tasks/global-todo.md`*")
    return "\n".join(lines)


def update_bulletin(index_content):
    if not BULLETIN_FILE.exists():
        print(f"Error: {BULLETIN_FILE} not found.")
        return False

    content = BULLETIN_FILE.read_text(encoding="utf-8")

    header_end_idx = content.find("---\n", 4)
    if header_end_idx == -1:
        print("Error: Bulletin header format not recognized.")
        return False

    insert_pos = header_end_idx + 4
    start_marker = "### 🚀 当前活跃任务索引"

    if start_marker in content:
        pattern = re.compile(
            r"### 🚀 当前活跃任务索引.*?数据来源: `05-actors/04-tasks/global-todo\.md`\*",
            re.DOTALL,
        )
        new_content = pattern.sub(index_content.strip(), content)
    else:
        new_content = (
            content[:insert_pos]
            + "\n"
            + index_content
            + "\n\n---\n"
            + content[insert_pos:]
        )

    BULLETIN_FILE.write_text(new_content, encoding="utf-8")
    print(f"✅ Bulletin updated successfully.")
    return True


def main():
    args = sys.argv[1:]
    dry_run = "--dry-run" in args or ("--update-bulletin" not in args)

    print("🔍 Scanning for active tasks...")
    tasks = scan_tasks()
    print(f"   Found {len(tasks)} active tasks.")

    index = generate_index(tasks)

    if dry_run:
        print("\n" + "=" * 40)
        print("PREVIEW (Use --update-bulletin to apply)")
        print("=" * 40)
        print(index)
        print("=" * 40 + "\n")
    else:
        update_bulletin(index)


if __name__ == "__main__":
    main()
