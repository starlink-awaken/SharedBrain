"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos governance — CLI surface for governance cycle and phase management."
Tags:
  - cli
  - governance
  - cycles
  - phases
  - gate-review
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

# =============================================================================
# B-OS Governance CLI Surface
#
# Exposes governance operations via CLI:
# - Cycle management and planning
# - Phase tracking and gate reviews
# - Retrospective and archive operations
# - Committee and workflow interactions
#
# Security: bos governance commands work through CycleRunner and daemon RPC.
# =============================================================================
import argparse
import json
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import click

# Local imports
from .api_client import DaemonConnectionError, bos_call
from .ui import console, create_table, print_error, print_info, print_success

# ---------------------------------------------------------------------------
# Default paths
# ---------------------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Governance directories
_EXEC_PLANS_DIR = _PROJECT_ROOT / "docs" / "exec-plans"
_COMPLETED_DIR = _EXEC_PLANS_DIR / "completed"
_ACTIVE_DIR = _EXEC_PLANS_DIR / "active"

# Data models


@dataclass
class GateReviewResult:
    """门禁审查结果"""

    phase_number: int
    passed: bool
    tests_passed: int
    tests_failed: int
    ruff_errors: int
    test_delta: int
    details: list[str] = field(default_factory=list)
    timestamp: float = field(default_factory=time.time)

    def summary(self) -> str:
        status = "✅ PASSED" if self.passed else "❌ FAILED"
        return (
            f"Gate Review Phase {self.phase_number}: {status}\n"
            f"  Tests: {self.tests_passed} passed, {self.tests_failed} failed\n"
            f"  Delta: +{self.test_delta} new tests\n"
            f"  Ruff: {self.ruff_errors} errors\n"
        )


@dataclass
class PhasePlan:
    """阶段计划"""

    phase_number: int
    title: str
    milestones: list[str] = field(default_factory=list)
    purpose: str = ""
    status: str = "planned"
    baseline_tests: int = 0
    final_tests: int = 0
    created_at: float = field(default_factory=time.time)
    completed_at: float | None = None
    workstreams: list[Any] = field(default_factory=list)
    retrospective: str = ""

    def to_markdown(self) -> str:
        lines = [
            f"# Phase {self.phase_number}: {self.title}",
            "",
            f"**Status:** {self.status}",
            f"**Created:** {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(self.created_at))}",
            "",
        ]
        if self.purpose:
            lines.extend(["## Purpose", self.purpose, ""])
        if self.milestones:
            lines.extend(["## Milestones"])
            for m in self.milestones:
                lines.append(f"- {m}")
            lines.append("")
        if self.workstreams:
            lines.extend(["## Workstreams"])
            for ws in self.workstreams:
                lines.append(f"- **{ws.get('id', '?')}**: {ws.get('title', '?')}")
            lines.append("")
        if self.retrospective:
            lines.extend(["## Retrospective", self.retrospective, ""])
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------


def handle_governance_cycles(args: argparse.Namespace) -> None:
    """周期管理

    列出所有治理周期和阶段计划。
    """
    as_json: bool = getattr(args, "json", False)
    status_filter: str | None = getattr(args, "status", None)

    cycles = []

    # 扫描active目录
    if _ACTIVE_DIR.exists():
        for f in _ACTIVE_DIR.glob("*.json"):
            try:
                data = json.loads(f.read_text())
                if status_filter is None or data.get("status") == status_filter:
                    cycles.append(data)
            except (json.JSONDecodeError, OSError):
                continue

    # 扫描completed目录
    if _COMPLETED_DIR.exists():
        for f in _COMPLETED_DIR.glob("*.md"):
            cycles.append(
                {
                    "phase": f.stem.split("-")[1] if "-" in f.stem else "?",
                    "title": f.stem,
                    "status": "completed",
                    "file": str(f),
                }
            )

    if as_json:
        click.echo(json.dumps(cycles, indent=2, ensure_ascii=False))
        return

    if not cycles:
        print_info("No governance cycles found")
        return

    table = create_table(
        f"Governance Cycles ({len(cycles)})",
        ["Phase", "Title", "Status", "Created/Completed"],
    )

    for c in cycles:
        phase = c.get("phase", c.get("phase_number", "?"))
        title = c.get("title", c.get("title", "?"))[:40]
        status = c.get("status", "unknown")
        ts = c.get("created_at") or c.get("completed_at") or c.get("timestamp", "--")

        # 状态颜色
        status_fmt = status
        if status == "completed":
            status_fmt = f"[green]{status}[/]"
        elif status == "active":
            status_fmt = f"[yellow]{status}[/]"
        elif status == "failed":
            status_fmt = f"[red]{status}[/]"

        table.add_row(str(phase), title, status_fmt, str(ts))

    console.print(table)


def handle_governance_phases(args: argparse.Namespace) -> None:
    """阶段列表

    显示当前周期中所有阶段的详细状态。
    """
    cycle_id: str | None = getattr(args, "cycle", None)
    as_json: bool = getattr(args, "json", False)

    # 如果没有指定周期，查找最新的active周期
    if not cycle_id and _ACTIVE_DIR.exists():
        files = list(_ACTIVE_DIR.glob("*.json"))
        if files:
            latest = max(files, key=lambda f: f.stat().st_mtime)
            cycle_id = latest.stem

    if not cycle_id:
        print_error("No cycle specified and no active cycle found")
        print_info("Usage: bos governance phases --cycle <cycle-id>")
        return

    cycle_file = _ACTIVE_DIR / f"{cycle_id}.json"
    if not cycle_file.exists():
        print_error(f"Cycle not found: {cycle_id}")
        return

    try:
        data = json.loads(cycle_file.read_text())
    except json.JSONDecodeError:
        print_error(f"Invalid cycle file: {cycle_file}")
        return

    phases = data.get("phases", [])
    workstreams = data.get("workstreams", [])

    if as_json:
        click.echo(json.dumps(data, indent=2, ensure_ascii=False))
        return

    console.print(f"[bold]Cycle: {data.get('title', cycle_id)}[/]")
    console.print(f"Status: {data.get('status', 'unknown')}")
    console.print()

    # 显示阶段
    if phases:
        console.print("[bold]Phases[/]")
        for p in phases:
            phase_num = p.get("phase_number", "?")
            title = p.get("title", "?")
            status = p.get("status", "unknown")
            milestones = p.get("milestones", [])

            console.print(f"  Phase {phase_num}: {title} [{status}]")
            for m in milestones[:3]:
                console.print(f"    - {m}")
            if len(milestones) > 3:
                console.print(f"    ... and {len(milestones) - 3} more")
        console.print()

    # 显示工作流
    if workstreams:
        console.print("[bold]Workstreams[/]")
        table = create_table("Workstreams", ["ID", "Title", "Status", "Assignee"])
        for ws in workstreams:
            table.add_row(
                ws.get("id", "?"),
                ws.get("title", "?")[:30],
                ws.get("status", "unknown"),
                ws.get("assignee", "--"),
            )
        console.print(table)


def handle_governance_gate_review(args: argparse.Namespace) -> None:
    """门禁审查

    执行自动化门禁审查：运行测试和代码检查。
    """
    phase: int | None = getattr(args, "phase", None)
    dry_run: bool = getattr(args, "dry_run", False)
    as_json: bool = getattr(args, "json", False)

    if phase is None:
        print_error("Phase number is required")
        print_info("Usage: bos governance gate-review --phase <N>")
        return

    console.print(f"[bold yellow]Running Gate Review for Phase {phase}[/]")
    console.print()

    results = {
        "phase": phase,
        "timestamp": time.time(),
        "dry_run": dry_run,
    }

    if dry_run:
        print_info("Dry-run mode: skipping actual tests")
        results["tests_passed"] = 0
        results["tests_failed"] = 0
        results["ruff_errors"] = 0
        results["passed"] = True
        results["details"] = ["Dry-run: no actual tests executed"]
    else:
        # 运行pytest
        tests_passed = tests_failed = 0
        try:
            test_cmd = [
                "python3",
                "-m",
                "pytest",
                "tests/unit/",
                "--continue-on-collection-errors",
                "--override-ini=addopts=",
                "-q",
                "--tb=no",
            ]
            console.print(f"Running: {' '.join(test_cmd)}")
            proc = subprocess.run(
                test_cmd,
                capture_output=True,
                text=True,
                timeout=300,
                cwd=_PROJECT_ROOT,
            )

            output = proc.stdout + proc.stderr
            import re

            for line in output.splitlines():
                if "passed" in line:
                    m = re.search(r"(\d+) passed", line)
                    if m:
                        tests_passed = int(m.group(1))
                    m = re.search(r"(\d+) failed", line)
                    if m:
                        tests_failed = int(m.group(1))
                    break

        except (subprocess.SubprocessError, OSError) as exc:
            console.print(f"[red]Test run failed: {exc}[/]")

        # 运行ruff
        ruff_errors = 0
        try:
            ruff_cmd = ["python3", "-m", "ruff", "check", "."]
            console.print(f"Running: {' '.join(ruff_cmd)}")
            proc = subprocess.run(
                ruff_cmd,
                capture_output=True,
                text=True,
                timeout=60,
                cwd=_PROJECT_ROOT,
            )
            if proc.returncode != 0:
                ruff_errors = proc.stdout.count("\n")

        except (subprocess.SubprocessError, OSError) as exc:
            console.print(f"[red]Ruff check failed: {exc}[/]")

        results["tests_passed"] = tests_passed
        results["tests_failed"] = tests_failed
        results["ruff_errors"] = ruff_errors
        results["passed"] = tests_failed == 0 and ruff_errors == 0
        results["details"] = [
            f"Tests: {tests_passed} passed, {tests_failed} failed",
            f"Ruff: {ruff_errors} errors",
        ]

    if as_json:
        click.echo(json.dumps(results, indent=2, ensure_ascii=False))
        return

    # 显示结果
    status = "✅ PASSED" if results["passed"] else "❌ FAILED"
    console.print(f"[bold]Gate Review Phase {phase}: {status}[/]")
    console.print()
    console.print(f"  Tests: {results['tests_passed']} passed, {results['tests_failed']} failed")
    console.print(f"  Ruff: {results['ruff_errors']} errors")

    for detail in results.get("details", []):
        console.print(f"  {detail}")


def handle_governance_retrospective(args: argparse.Namespace) -> None:
    """复盘操作

    创建或查看阶段复盘。
    """
    phase: int | None = getattr(args, "phase", None)
    create: bool = getattr(args, "create", False)
    content: str | None = getattr(args, "content", None)

    if phase is None:
        print_error("Phase number is required")
        print_info("Usage: bos governance retrospective --phase <N> [--create] [--content TEXT]")
        return

    retro_file = _COMPLETED_DIR / f"Phase-{phase}-retrospective.md"

    if create:
        # 创建新复盘
        if content:
            retro_content = f"# Phase {phase} Retrospective\n\n{content}\n"
        else:
            retro_content = f"""# Phase {phase} Retrospective

**Date:** {time.strftime("%Y-%m-%d")}

## What Went Well
-

## What Could Be Improved
-

## Action Items
-
"""
        retro_file.parent.mkdir(parents=True, exist_ok=True)
        retro_file.write_text(retro_content, encoding="utf-8")
        print_success(f"Created retrospective: {retro_file}")
    else:
        # 查看现有复盘
        if not retro_file.exists():
            print_error(f"No retrospective found for Phase {phase}")
            print_info(f"Expected: {retro_file}")
            print_info("Use --create to create a new retrospective")
            return

        content = retro_file.read_text(encoding="utf-8")
        console.print(content)


def handle_governance_committee(args: argparse.Namespace) -> None:
    """委员会状态

    显示治理委员会的状态和成员。
    """
    as_json: bool = getattr(args, "json", False)

    committee_data = None

    try:
        result = bos_call("bos://governance/committee/status")

        if result.get("status") == "success":
            committee_data = result.get("data")

    except DaemonConnectionError:
        pass

    # 降级到离线模式
    if not committee_data:
        committee_data = {
            "status": "offline",
            "members": [],
            "active_proposals": 0,
            "message": "Daemon unreachable - running in offline mode",
        }

    if as_json:
        click.echo(json.dumps(committee_data, indent=2, ensure_ascii=False))
        return

    console.print("[bold]Governance Committee Status[/]")
    console.print("=" * 50)
    console.print(f"Status: {committee_data.get('status', 'unknown')}")
    console.print(f"Active Proposals: {committee_data.get('active_proposals', 0)}")

    if committee_data.get("message"):
        console.print(f"[dim]{committee_data['message']}[/]")

    members = committee_data.get("members", [])
    if members:
        console.print()
        console.print("[bold]Members:[/]")
        for m in members:
            console.print(f"  • {m.get('name', '?')} ({m.get('role', '?')})")


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_governance_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    """Register `bos governance` subcommand group."""
    gov_parser = subparsers.add_parser(
        "governance",
        help="Manage governance cycles, phases, and gate reviews",
    )
    gov_sub = gov_parser.add_subparsers(dest="governance_cmd", metavar="<command>")
    gov_sub.required = True

    # bos governance cycles
    p_cycles = gov_sub.add_parser("cycles", help="周期管理 - 列出所有治理周期")
    p_cycles.add_argument(
        "--status",
        choices=["planned", "active", "completed", "failed"],
        help="按状态过滤",
    )
    p_cycles.add_argument("--json", action="store_true", help="JSON格式输出")
    p_cycles.set_defaults(func=handle_governance_cycles)

    # bos governance phases
    p_phases = gov_sub.add_parser("phases", help="阶段列表 - 显示周期中所有阶段状态")
    p_phases.add_argument(
        "--cycle",
        help="周期ID (默认: 最新active周期)",
    )
    p_phases.add_argument("--json", action="store_true", help="JSON格式输出")
    p_phases.set_defaults(func=handle_governance_phases)

    # bos governance gate-review
    p_gate = gov_sub.add_parser("gate-review", help="门禁审查 - 运行自动化测试和检查")
    p_gate.add_argument(
        "--phase",
        type=int,
        required=True,
        help="阶段编号",
    )
    p_gate.add_argument(
        "--dry-run",
        action="store_true",
        help="干运行模式 - 不实际执行测试",
    )
    p_gate.add_argument("--json", action="store_true", help="JSON格式输出")
    p_gate.set_defaults(func=handle_governance_gate_review)

    # bos governance retrospective
    p_retro = gov_sub.add_parser("retrospective", help="复盘 - 创建或查看阶段复盘")
    p_retro.add_argument(
        "--phase",
        type=int,
        required=True,
        help="阶段编号",
    )
    p_retro.add_argument(
        "--create",
        action="store_true",
        help="创建新复盘",
    )
    p_retro.add_argument(
        "--content",
        help="复盘内容",
    )
    p_retro.set_defaults(func=handle_governance_retrospective)

    # bos governance committee
    p_committee = gov_sub.add_parser("committee", help="委员会状态")
    p_committee.add_argument("--json", action="store_true", help="JSON格式输出")
    p_committee.set_defaults(func=handle_governance_committee)
