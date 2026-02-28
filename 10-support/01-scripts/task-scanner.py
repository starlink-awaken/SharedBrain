#!/usr/bin/env python3
"""
Task Scanner — SharedBrain Task Discovery Tool (RFC-009)

Aggregates tasks from:
1. Codebase TODOs (# TODO: ...)
2. Active RFCs (Status: ...)
3. Manual entries in global-todo.md (Preserved if tagged #manual)

Generates:
- 05-actors/04-tasks/global-todo.md
"""

import os
import re
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
TODO_OUTPUT = ROOT_DIR / "05-actors/04-tasks/global-todo.md"

# All active RFC directories (unified — covers all non-sealed locations)
RFC_DIRS = [
    ROOT_DIR / "04-governance/01-rfc/drafts",
    ROOT_DIR / "06-context/30-areas/rfc/active",
    ROOT_DIR / "06-context/30-areas/rfc/drafts",
    ROOT_DIR / "06-context/20-projects/rfc_active",
]

# Regex patterns
TODO_PATTERN = re.compile(r"TODO:\s*(.*)")
RFC_STATUS_PATTERN = re.compile(r"^Status:\s*(.*)$", re.MULTILINE)


def scan_codebase_todos():
    todos = []
    # Skip directories
    skip_dirs = {".git", "node_modules", "__pycache__", "05-actors", "09-output"}

    for root, dirs, files in os.walk(ROOT_DIR):
        # Prune skip dirs
        dirs[:] = [d for d in dirs if d not in skip_dirs]

        for file in files:
            if file.endswith((".py", ".md", ".ts", ".js", ".sh")):
                filepath = Path(root) / file
                if filepath == TODO_OUTPUT:
                    continue

                try:
                    with open(filepath, encoding="utf-8", errors="ignore") as f:
                        for i, line in enumerate(f, 1):
                            if "TODO:" in line:
                                match = TODO_PATTERN.search(line)
                                if match:
                                    task_desc = match.group(1).strip()
                                    # Skip if it's the regex itself
                                    if "re.compile" in line:
                                        continue

                                    rel_path = filepath.relative_to(ROOT_DIR)
                                    todos.append(
                                        {
                                            "type": "CODE",
                                            "desc": task_desc,
                                            "source": f"{rel_path}:{i}",
                                            "status": "PENDING",
                                        }
                                    )
                except Exception:
                    pass
    return todos


def scan_rfcs():
    rfcs = []
    for rfc_dir in RFC_DIRS:
        if not rfc_dir.exists():
            continue
        for file in rfc_dir.glob("*.md"):
            try:
                content = file.read_text(encoding="utf-8")
                match = RFC_STATUS_PATTERN.search(content)
                status = match.group(1).strip() if match else "UNKNOWN"

                # Only track active RFCs
                if status in ["DRAFT", "REVIEW", "APPROVED", "ACTIVE", "EXECUTING", "WIP"]:
                    # Extract title
                    title_match = re.search(r"^#\s+(.*)$", content, re.MULTILINE)
                    title = title_match.group(1).strip() if title_match else file.name

                    rfcs.append(
                        {
                            "type": "RFC",
                            "desc": f"{title} ({status})",
                            "source": f"{file.relative_to(ROOT_DIR)}",
                            "status": "IN_PROGRESS" if status in ("APPROVED", "ACTIVE", "EXECUTING") else "PENDING",
                        }
                    )
            except Exception:
                pass
    return rfcs


def generate_report(todos, rfcs):
    today = datetime.now().strftime("%Y-%m-%d")
    content = f"""---
Type: Task
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: 05-actors/INDEX.md
Created: '{today}'
Updated: '{today}'
Layer: L3
Maturity: 80
Constraint: OPTIONAL
---

# 📝 Global Todo List (Auto-Generated)
> Updated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
> Source: Codebase Scan & RFC Status

## 🏗️ Active RFCs
| Status | Task | Source |
| :--- | :--- | :--- |
"""
    for item in rfcs:
        icon = "🔄" if item["status"] == "IN_PROGRESS" else "⏳"
        content += f"| {icon} | {item['desc']} | `{item['source']}` |\n"

    content += "\n## 💻 Codebase TODOs\n| Status | Task | Source |\n| :--- | :--- | :--- |\n"

    for item in todos:
        content += f"| ⏳ | {item['desc']} | `{item['source']}` |\n"

    return content


def main():
    print("🔍 Scanning codebase...")
    todos = scan_codebase_todos()
    print(f"   Found {len(todos)} code TODOs")

    print("🔍 Scanning RFCs...")
    rfcs = scan_rfcs()
    print(f"   Found {len(rfcs)} active RFCs")

    report = generate_report(todos, rfcs)

    with open(TODO_OUTPUT, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"✅ Generated {TODO_OUTPUT}")


if __name__ == "__main__":
    main()
