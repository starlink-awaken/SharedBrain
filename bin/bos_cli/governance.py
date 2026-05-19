from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Governance ≡ Module
# 内涵 ≝ {Governance}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Governance)}
# 功能 ⊢ {Init_Governance, Execute_Governance, Validate_Governance}
# =============================================================================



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
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

try:
    import click
except ModuleNotFoundError:  # pragma: no cover - test env compatibility
    class _ClickCompat:
        @staticmethod
        def echo(message: object) -> None:
            print(message)

    click = _ClickCompat()

from nucleus.Z_Spore.interfaces.lineage_compat import lineage_from_result_record

# Local imports
from .api_client import DaemonConnectionError, bos_call
from .approval import emit_approval_journey_hints, emit_approval_preflight
from .ui import console, create_table, print_error, print_info, print_success

# ---------------------------------------------------------------------------
# Default paths
# ---------------------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
SESSION_FILE = Path.cwd() / ".bos_session"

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


_HIVE_ROUTE_ERRORS = (
    AttributeError,
    DaemonConnectionError,
    KeyError,
    OSError,
    TypeError,
    ValueError,
)


def _call_hive_route(
    uri: str,
    payload: dict[str, Any],
    *,
    failure_message: str,
) -> dict[str, Any] | None:
    try:
        result = bos_call(uri, payload)
    except _HIVE_ROUTE_ERRORS as exc:
        print_error(f"{failure_message}: {exc}")
        return None

    if result.get("status") not in {"success", "approval_required"}:
        print_error(str(result.get("message", failure_message)))
        return None

    return result


def _emit_hive_approval_required(result: dict[str, Any], *, failure_message: str) -> None:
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
    suffix = f" ({', '.join(details)})" if details else ""
    print_error(f"{failure_message}: approval required{suffix}")
    summary = str(result.get("summary", "") or "").strip()
    if summary:
        print_info(f"Summary: {summary}")
    requested_by = str(result.get("requested_by", "") or "").strip()
    if requested_by:
        print_info(f"Requested by: {requested_by}")
    required_fields = result.get("required_fields", [])
    if isinstance(required_fields, list) and required_fields:
        print_info("Required fields: " + ", ".join(str(field) for field in required_fields if field))
    emit_approval_preflight(result, actor_label="governance flow")
    emit_approval_journey_hints()


def _get_result_bus_instance(result_bus_cls: Any) -> Any:
    getter = getattr(result_bus_cls, "get_instance", None)
    if callable(getter):
        return getter()
    return result_bus_cls()


def handle_governance_hive_members(args: argparse.Namespace) -> None:
    """Family hive membership surface."""
    action = str(getattr(args, "action", "list"))
    payload: dict[str, Any] = {}
    twin_id = ""

    if action == "register":
        twin_id = str(getattr(args, "twin_id", "") or "").strip()
        member_name = str(getattr(args, "member_name", "") or "").strip()
        if not twin_id or not member_name:
            print_error("register requires --twin-id and --member-name")
            return
        payload["twin_id"] = twin_id
        payload["member_name"] = member_name
        payload["role"] = str(getattr(args, "role", "member") or "member")
    elif action == "remove":
        twin_id = str(getattr(args, "twin_id", "") or "").strip()
        if not twin_id:
            print_error("remove requires --twin-id")
            return
        payload["twin_id"] = twin_id
    elif action == "trust":
        twin_id = str(getattr(args, "twin_id", "") or "").strip()
        trust_level = str(getattr(args, "trust_level", "") or "").strip()
        if not twin_id or not trust_level:
            print_error("trust requires --twin-id and --trust-level")
            return
        payload["twin_id"] = twin_id
        payload["trust_level"] = trust_level
    elif action == "get":
        twin_id = str(getattr(args, "twin_id", "") or "").strip()
        if not twin_id:
            print_error("get requires --twin-id")
            return
        payload["twin_id"] = twin_id

    result = _call_hive_route(
        f"bos://hive/members/{action}",
        payload,
        failure_message="Hive member request failed",
    )
    if result is None:
        return

    if action == "list":
        members = result.get("members", []) if isinstance(result.get("members"), list) else []
        data: dict[str, Any] = {"count": len(members), "members": members}
    elif action == "remove":
        data = {"removed": bool(result.get("removed", False)), "twin_id": twin_id}
    else:
        member = result.get("member")
        data = member if isinstance(member, dict) else dict(result)

    if getattr(args, "json", False):
        click.echo(json.dumps(data, indent=2, ensure_ascii=False))
        return

    if action == "list":
        members = data.get("members", []) if isinstance(data, dict) else []
        table = create_table("Hive Members", ["Twin", "Name", "Role", "Trust"])
        for member in members:
            if isinstance(member, dict):
                table.add_row(
                    str(member.get("twin_id", "")),
                    str(member.get("member_name", "")),
                    str(member.get("role", "")),
                    str(member.get("trust_level", "")),
                )
        console.print(table)
        print_info(f"Summary: {len(members)} members")
        return

    if action == "remove":
        print_success(f"Removed hive member {twin_id}" if data.get("removed") else f"No hive member removed for {twin_id}")
        return

    print_success(json.dumps(data, ensure_ascii=False))


def handle_governance_hive_deliberate(args: argparse.Namespace) -> None:
    """Collective deliberation surface."""
    action = str(getattr(args, "action", "create"))
    payload: dict[str, Any] = {}

    if action == "create":
        topic = str(getattr(args, "topic", "") or "").strip()
        participants = [
            str(participant).strip()
            for participant in getattr(args, "participant", []) or []
            if str(participant).strip()
        ]
        if not topic or not participants:
            print_error("create requires --topic and at least one --participant")
            return
        payload["topic"] = topic
        payload["participant_twin_ids"] = participants
        payload["consensus_mode"] = str(getattr(args, "consensus_mode", "majority"))
        payload["anonymous"] = bool(getattr(args, "anonymous", False))
        uri = "bos://hive/deliberate/create_session"
    elif action == "submit_proposal":
        session_id = str(getattr(args, "session_id", "") or "").strip()
        twin_id = str(getattr(args, "twin_id", "") or "").strip()
        content = str(getattr(args, "content", "") or "").strip()
        if not session_id or not twin_id or not content:
            print_error("submit_proposal requires --session-id, --twin-id, and --content")
            return
        payload["session_id"] = session_id
        payload["twin_id"] = twin_id
        payload["content"] = content
        uri = "bos://hive/deliberate/submit_proposal"
    elif action == "vote":
        session_id = str(getattr(args, "session_id", "") or "").strip()
        twin_id = str(getattr(args, "twin_id", "") or "").strip()
        proposal_id = str(getattr(args, "proposal_id", "") or "").strip()
        vote_type = str(getattr(args, "vote_type", "") or "").strip()
        if not session_id or not twin_id or not proposal_id or not vote_type:
            print_error("vote requires --session-id, --twin-id, --proposal-id, and --vote-type")
            return
        payload["session_id"] = session_id
        payload["twin_id"] = twin_id
        payload["proposal_id"] = proposal_id
        payload["vote_type"] = vote_type
        payload["weight"] = float(getattr(args, "weight", 1.0))
        uri = "bos://hive/deliberate/vote"
    elif action == "resolve":
        session_id = str(getattr(args, "session_id", "") or "").strip()
        if not session_id:
            print_error("resolve requires --session-id")
            return
        payload["session_id"] = session_id
        uri = "bos://hive/deliberate/resolve"
    else:
        uri = "bos://hive/deliberate/active"

    result = _call_hive_route(uri, payload, failure_message="Hive deliberation request failed")
    if result is None:
        return

    if action == "active":
        sessions = result.get("sessions", []) if isinstance(result.get("sessions"), list) else []
        data: dict[str, Any] = {"count": len(sessions), "sessions": sessions}
    elif action == "create":
        session = result.get("session")
        data = session if isinstance(session, dict) else dict(result)
    elif action == "submit_proposal":
        data = {"submitted": True, "proposal": result.get("proposal", {})}
    elif action == "vote":
        data = {"recorded": True}
    else:
        outcome = result.get("outcome")
        if isinstance(outcome, dict):
            data = {
                "session_id": str(outcome.get("session_id", "")),
                "decision": str(outcome.get("decision", "")),
                "consensus_level": outcome.get("consensus_level"),
                "minority_position": str(outcome.get("minority_position", "")),
            }
        else:
            data = dict(result)

    if getattr(args, "json", False):
        click.echo(json.dumps(data, indent=2, ensure_ascii=False))
        return

    if action == "active" and isinstance(data, dict):
        print_info(f"Active deliberations: {data.get('count', 0)}")
        return

    if action == "submit_proposal" and isinstance(data, dict):
        proposal = data.get("proposal", {}) if isinstance(data.get("proposal"), dict) else {}
        print_success("Submitted proposal " + str(proposal.get("proposal_id", "")))
        return

    if action == "vote" and isinstance(data, dict):
        print_success("Vote recorded" if data.get("recorded") else "Vote rejected")
        return

    if action == "resolve" and isinstance(data, dict):
        print_success(
            "Resolved deliberation "
            + str(data.get("session_id", ""))
            + " => "
            + str(data.get("decision", ""))
        )
        return

    if isinstance(data, dict):
        print_success(
            "Created deliberation "
            + str(data.get("session_id", ""))
            + " for "
            + str(data.get("topic", ""))
        )
        return

    print_success("Hive deliberation request completed")


def _parse_json_list_arg(raw: str | None, flag_name: str) -> list[Any] | None:
    if raw is None:
        return None
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        print_error(f"{flag_name} must be valid JSON")
        return None
    if not isinstance(value, list):
        print_error(f"{flag_name} must decode to a JSON list")
        return None
    return value


def handle_governance_hive_federate(args: argparse.Namespace) -> None:
    """Federated learning surface."""
    action = str(getattr(args, "action", "status"))
    payload: dict[str, Any] = {}
    governance_scope = str(getattr(args, "governance_scope", "family") or "family").strip()
    payload["governance_scope"] = governance_scope
    if bool(getattr(args, "consent_acknowledged", False)):
        payload["consent_acknowledged"] = True

    if action == "init":
        participants = [
            str(participant).strip()
            for participant in getattr(args, "participant", []) or []
            if str(participant).strip()
        ]
        if not participants:
            print_error("init requires at least one --participant")
            return
        payload["participant_twin_ids"] = participants
        uri = "bos://hive/federate/init_round"
    elif action == "submit_gradient":
        round_id = str(getattr(args, "round_id", "") or "").strip()
        twin_id = str(getattr(args, "twin_id", "") or "").strip()
        if not round_id or not twin_id:
            print_error("submit_gradient requires --round-id and --twin-id")
            return
        payload["round_id"] = round_id
        payload["twin_id"] = twin_id
        gradient = _parse_json_list_arg(getattr(args, "gradient_json", None), "--gradient-json")
        if getattr(args, "gradient_json", None) is not None and gradient is None:
            return
        if gradient is not None:
            payload["gradient"] = gradient
        uri = "bos://hive/federate/submit_gradient"
    elif action in {"aggregate", "status"}:
        round_id = str(getattr(args, "round_id", "") or "").strip()
        if not round_id:
            print_error(f"{action} requires --round-id")
            return
        payload["round_id"] = round_id
        uri = f"bos://hive/federate/{'aggregate' if action == 'aggregate' else 'status'}"
    elif action == "apply":
        round_id = str(getattr(args, "round_id", "") or "").strip()
        if not round_id:
            print_error("apply requires --round-id")
            return
        global_model = _parse_json_list_arg(
            getattr(args, "global_model_json", None),
            "--global-model-json",
        )
        if global_model is None:
            return
        payload["round_id"] = round_id
        payload["global_model"] = global_model
        uri = "bos://hive/federate/apply"
    else:
        print_error(f"Unsupported federate action: {action}")
        return

    result = _call_hive_route(uri, payload, failure_message="Hive federation request failed")
    if result is None:
        return

    if result.get("status") == "approval_required":
        if getattr(args, "json", False):
            click.echo(json.dumps(result, indent=2, ensure_ascii=False))
            return
        _emit_hive_approval_required(result, failure_message="Hive federation request failed")
        return

    governance_scope = str(result.get("governance_scope", governance_scope))
    if action == "init":
        round_info = result.get("round") if isinstance(result.get("round"), dict) else {}
        data = {**round_info, "governance_scope": governance_scope}
    elif action == "submit_gradient":
        data = {"accepted": bool(result.get("accepted", False)), "governance_scope": governance_scope}
    elif action == "aggregate":
        aggregation = result.get("aggregation") if isinstance(result.get("aggregation"), dict) else {}
        data = {**aggregation, "governance_scope": governance_scope}
    elif action == "status":
        round_info = result.get("round") if isinstance(result.get("round"), dict) else {}
        data = {**round_info, "governance_scope": governance_scope}
    else:
        apply_result = result.get("result") if isinstance(result.get("result"), dict) else {}
        data = {**apply_result, "governance_scope": governance_scope}

    if getattr(args, "json", False):
        click.echo(json.dumps(data, indent=2, ensure_ascii=False))
        return
    print_success(json.dumps(data, ensure_ascii=False))


def handle_governance_hive_insights(args: argparse.Namespace) -> None:
    """Emergent insights surface."""
    action = str(getattr(args, "action", "detect"))

    if action == "detect":
        patterns = _parse_json_list_arg(getattr(args, "patterns_json", None), "--patterns-json")
        if patterns is None:
            return
        payload: dict[str, Any] = {"pattern_cluster": patterns}
        uri = "bos://hive/insights/detect"
    elif action == "recommend":
        payload = {}
        uri = "bos://hive/insights/recommend"
    else:
        print_error(f"Unsupported insights action: {action}")
        return

    result = _call_hive_route(uri, payload, failure_message="Hive insights request failed")
    if result is None:
        return

    if action == "detect":
        insights = result.get("insights", []) if isinstance(result.get("insights"), list) else []
        data: dict[str, Any] = {"count": len(insights), "insights": insights}
    else:
        data = {"recommendation": str(result.get("recommendation", ""))}

    if getattr(args, "json", False):
        click.echo(json.dumps(data, indent=2, ensure_ascii=False))
        return
    print_success(json.dumps(data, ensure_ascii=False))


def _load_execution_results() -> list[dict[str, object]]:
    """Load execution results from daemon and local ResultBus, preferring richer records."""
    daemon_results: list[dict[str, object]] = []
    local_results: list[dict[str, object]] = []

    try:
        resp = bos_call("bos://execution/results/list")
        if resp.get("status") == "success":
            daemon_results = resp.get("data", [])
    except (AttributeError, DaemonConnectionError, KeyError, OSError, TypeError, ValueError):
        pass

    try:
        from organs.D_Execution.organs.engine.result_bus import ResultBus  # type: ignore

        rb = _get_result_bus_instance(ResultBus)
        local_results = rb.list_results() if hasattr(rb, "list_results") else []
    except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError):
        local_results = []

    if not daemon_results:
        return local_results
    if not local_results:
        return daemon_results

    return _merge_execution_results(daemon_results, local_results)


def _result_record_score(result: dict[str, object]) -> int:
    """Return a simple completeness score for audit-bearing execution results."""
    weighted_fields = (
        "orchestration_id",
        "orchestration_target",
        "control_plane",
        "controller_session_id",
        "controller_node_id",
        "governance_status",
        "governance_history",
    )
    score = 0
    for field_name in weighted_fields:
        value = result.get(field_name)
        if value not in (None, "", [], {}):
            score += 1
    return score


def _merge_execution_results(
    primary: list[dict[str, object]], secondary: list[dict[str, object]]
) -> list[dict[str, object]]:
    """Merge execution result streams, preferring the richer record per task/worker pair."""
    merged: dict[tuple[str, str], dict[str, object]] = {}

    for result in primary + secondary:
        key = (str(result.get("task_id", "")), str(result.get("worker_id", "")))
        existing = merged.get(key)
        if existing is None or _result_record_score(result) >= _result_record_score(existing):
            merged[key] = result

    return list(merged.values())


def _extract_orchestration_audit_records(
    results: list[dict[str, object]],
    task_id: str | None = None,
    worker_id: str | None = None,
) -> list[dict[str, str]]:
    records: list[dict[str, str]] = []
    for result in results:
        current_task_id = str(result.get("task_id", ""))
        if task_id and current_task_id != task_id:
            continue
        current_worker_id = str(result.get("worker_id", ""))
        if worker_id and current_worker_id != worker_id:
            continue
        lineage = lineage_from_result_record(result)
        last_event = lineage.governance.history[-1] if lineage.governance.history else None
        record = {
            "task_id": current_task_id,
            "worker_id": current_worker_id,
            "orchestration_id": str(result.get("orchestration_id", "")),
            "orchestration_target": str(result.get("orchestration_target", "")),
            "control_plane": str(result.get("control_plane", "")),
            "governance_status": str(lineage.governance.status),
            "last_action": str(last_event.action) if last_event else "",
            "last_reason": str(last_event.reason) if last_event else "",
            "lineage_path": list(lineage.lineage_path),
            "lineage_display": " → ".join(lineage.lineage_path) if lineage.lineage_path else "",
            "controller_session_id": str(result.get("controller_session_id", "")),
            "controller_node_id": str(result.get("controller_node_id", "")),
        }
        if record["orchestration_id"] or record["orchestration_target"] or record["control_plane"]:
            records.append(record)
    return records


def _recommended_audit_next_steps(records: list[dict[str, str]]) -> list[str]:
    """Generate lightweight operator guidance from filtered audit records."""
    if not records:
        return []

    if len(records) > 1:
        task_ids = {
            str(record.get("task_id", "")).strip()
            for record in records
            if str(record.get("task_id", "")).strip()
        }
        degraded_workers = [
            str(record.get("worker_id", "")).strip()
            for record in records
            if str(record.get("governance_status", "")).strip().upper() in {"DEGRADED", "FROZEN"}
            and str(record.get("worker_id", "")).strip()
        ]
        if len(task_ids) == 1 and degraded_workers:
            task_id = next(iter(task_ids))
            inspected_workers = " / ".join(sorted(dict.fromkeys(degraded_workers)))
            return [
                "Next: inspect impacted workers via "
                f"bos swarm radar --worker-id {inspected_workers}",
                "Next: bos governance apply-action "
                f"--task-id {task_id} "
                '--action restore --actor-id <actor> --reason "resume after review"',
            ]
        return []

    record = records[0]
    worker_id = str(record.get("worker_id", "")).strip()
    task_id = str(record.get("task_id", "")).strip()
    governance_status = str(record.get("governance_status", "")).strip().upper()
    if not worker_id:
        return []

    recommendations = [f"Next: bos swarm radar --worker-id {worker_id}"]
    if governance_status in {"DEGRADED", "FROZEN"} and task_id:
        recommendations.append(
            "Next: bos governance apply-action "
            f"--task-id {task_id} --worker-id {worker_id} "
            '--action restore --actor-id <actor> --reason "resume after review"'
        )
    return recommendations


def _summarize_governance_statuses(records: list[dict[str, str]]) -> str:
    """Build a compact task-level governance summary for audit output."""
    preferred_order = ("ACTIVE", "DEGRADED", "FROZEN", "RECLAIMED")
    counts: dict[str, int] = {}
    for record in records:
        status = str(record.get("governance_status", "")).strip().upper() or "ACTIVE"
        counts[status] = counts.get(status, 0) + 1

    ordered_statuses = [status for status in preferred_order if status in counts]
    ordered_statuses.extend(
        status for status in sorted(counts) if status not in preferred_order
    )
    return ", ".join(f"{status}={counts[status]}" for status in ordered_statuses)


def _build_task_governance_summary(
    records: list[dict[str, str]],
    *,
    task_id: str,
) -> dict[str, Any]:
    """Project filtered audit records into a compact task-level governance summary."""
    status_counts = {
        "ACTIVE": 0,
        "DEGRADED": 0,
        "FROZEN": 0,
        "RECLAIMED": 0,
    }
    impacted_workers: list[str] = []
    restorable_workers: list[str] = []

    for record in records:
        status = str(record.get("governance_status", "")).strip().upper() or "ACTIVE"
        status_counts.setdefault(status, 0)
        status_counts[status] += 1
        worker_id = str(record.get("worker_id", "")).strip()
        if status in {"DEGRADED", "FROZEN", "RECLAIMED"} and worker_id:
            impacted_workers.append(worker_id)
        if status in {"DEGRADED", "FROZEN"} and worker_id:
            restorable_workers.append(worker_id)

    return {
        "task_id": task_id,
        "total_workers": len(records),
        "status_counts": status_counts,
        "impacted_workers": sorted(dict.fromkeys(impacted_workers)),
        "restorable_workers": sorted(dict.fromkeys(restorable_workers)),
        "impacted_count": len(sorted(dict.fromkeys(impacted_workers))),
        "restorable_count": len(sorted(dict.fromkeys(restorable_workers))),
    }


def _load_swarm_radar_workers() -> list[dict[str, object]]:
    """Best-effort read of the live swarm radar view."""
    try:
        response = bos_call("bos://execution/swarm/radar")
    except (AttributeError, DaemonConnectionError, KeyError, OSError, TypeError, ValueError):
        return []
    if response.get("status") != "success":
        return []
    data = response.get("data", [])
    return data if isinstance(data, list) else []


def _load_local_possession_runtime_projection() -> dict[str, Any] | None:
    """Best-effort read of the locally persisted possession runtime projection."""
    try:
        data = json.loads(SESSION_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError, TypeError, ValueError):
        return None

    runtime_projection = data.get("runtime_projection")
    if not isinstance(runtime_projection, dict):
        return None

    node_identity = runtime_projection.get("node_identity", {})
    role_context = runtime_projection.get("role_context", {})
    if not isinstance(node_identity, dict):
        node_identity = {}
    if not isinstance(role_context, dict):
        role_context = {}

    session_id = str(runtime_projection.get("session_id", data.get("session_id", ""))).strip()
    role_id = str(
        role_context.get("role_id")
        or node_identity.get("role_id")
        or data.get("role_id", "")
    ).strip()
    governance_scope = str(
        runtime_projection.get("governance_scope")
        or role_context.get("governance_scope")
        or node_identity.get("governance_scope", "")
    ).strip()
    owner_id = str(node_identity.get("owner_id", "")).strip()
    if not session_id and not role_id:
        return None
    workers = runtime_projection.get("workers", [])
    if not isinstance(workers, list):
        workers = []
    return {
        "session_id": session_id,
        "role_id": role_id,
        "owner_id": owner_id,
        "parent_node_id": str(node_identity.get("parent_node_id", "")).strip(),
        "hive_id": str(
            runtime_projection.get("hive_id") or role_context.get("hive_id", "")
        ).strip(),
        "governance_scope": governance_scope,
        "sovereignty_level": str(
            runtime_projection.get("sovereignty_level")
            or role_context.get("sovereignty_level", "")
        ).strip(),
        "cockpit_mode": bool(role_context.get("cockpit_mode", False)),
        "control_plane": str(
            runtime_projection.get("control_plane")
            or role_context.get("control_plane", "passive")
        ).strip(),
        "controller_session_id": str(
            runtime_projection.get("controller_session_id")
            or role_context.get("controller_session_id", "")
        ).strip(),
        "controller_node_id": str(
            runtime_projection.get("controller_node_id")
            or role_context.get("controller_node_id", "")
        ).strip(),
        "workers": workers,
        "binding_mode": str(runtime_projection.get("binding_mode", "")).strip(),
        "session_kind": str(runtime_projection.get("session_kind", "")).strip(),
        "persona": str(role_context.get("persona", "")).strip(),
    }


def _local_possession_label(local_possession: dict[str, Any] | None) -> str:
    """Render a compact local possession label for cockpit views."""
    if not local_possession:
        return "—"
    role_id = str(local_possession.get("role_id", "—")).strip() or "—"
    scope = str(local_possession.get("governance_scope", "")).strip() or "passive"
    hive_id = str(local_possession.get("hive_id", "")).strip()
    sovereignty = str(local_possession.get("sovereignty_level", "")).strip()
    owner = str(local_possession.get("owner_id", "")).strip() or "local"
    controller = str(local_possession.get("controller_node_id", "")).strip()
    workers = list(local_possession.get("workers", []) or [])
    suffix = []
    if hive_id:
        suffix.append(f"hive={hive_id}")
    if sovereignty:
        suffix.append(f"sovereignty={sovereignty}")
    if controller:
        suffix.append(f"controller={controller}")
    if workers:
        suffix.append(f"workers={len(workers)}")
    extras = " | ".join(suffix)
    if extras:
        extras = " | " + extras
    return f"{role_id} | scope={scope} | owner={owner}{extras}"


def _local_possession_command(local_possession: dict[str, Any] | None) -> dict[str, Any]:
    """Return the local cockpit control command derived from active possession state."""
    if not local_possession:
        return {}
    session_id = str(local_possession.get("session_id", "")).strip()
    role_id = str(local_possession.get("role_id", "")).strip()
    if not session_id and not role_id:
        return {}
    return {
        "kind": "local_possession",
        "title": "Exit Local Possession",
        "intent": "local-control",
        "severity": "neutral",
        "badge": "local-possession",
        "args": {
            "session_id": session_id,
            "role_id": role_id,
        },
        "command": "bos unpossess",
    }


def _is_active_runtime_worker(worker: dict[str, object]) -> bool:
    """Return True when a swarm radar worker is still live enough for operator action."""
    state = str(worker.get("state", "")).strip().upper()
    if not state:
        return True
    return state not in {"TERMINATED", "REAPED", "DONE", "FAILED", "EXITED"}


def _recommended_task_summary_next_steps(summary: dict[str, Any]) -> list[str]:
    """Generate lightweight operator guidance from a task-level summary."""
    task_id = str(summary.get("task_id", "")).strip()
    if not task_id:
        return []

    recommendations = [f"Next: bos governance audit-results --task-id {task_id}"]
    active_runtime_impacted_workers = [
        str(worker_id).strip()
        for worker_id in summary.get("active_runtime_impacted_workers", [])
        if str(worker_id).strip()
    ]
    active_runtime_impacted_statuses = {
        str(status).strip().upper()
        for status in summary.get("active_runtime_impacted_statuses", [])
        if str(status).strip()
    }
    if active_runtime_impacted_workers:
        recommendations.append(
            "Runtime active impacted workers: "
            + " / ".join(active_runtime_impacted_workers)
        )

    impacted_workers = [
        str(worker_id).strip()
        for worker_id in summary.get("impacted_workers", [])
        if str(worker_id).strip()
    ]
    if impacted_workers:
        recommendations.append(
            "Next: bos swarm radar --worker-id " + " / ".join(impacted_workers)
        )

    if "FROZEN" in active_runtime_impacted_statuses:
        recommendations.append(
            "Next: bos governance apply-action "
            f"--task-id {task_id} "
            '--action freeze --actor-id <actor> --reason "contain runtime risk"'
        )
    if "DEGRADED" in active_runtime_impacted_statuses:
        recommendations.append(
            "Next: bos governance apply-action "
            f"--task-id {task_id} "
            '--action downgrade --actor-id <actor> --reason "enter safe mode"'
        )

    restorable_workers = {
        str(worker_id).strip()
        for worker_id in summary.get("restorable_workers", [])
        if str(worker_id).strip()
    }
    if restorable_workers and any(worker_id in restorable_workers for worker_id in active_runtime_impacted_workers):
        recommendations.append(
            "Next: bos governance apply-action "
            f"--task-id {task_id} "
            '--action restore --actor-id <actor> --reason "resume after review"'
        )
    return recommendations


def _recommended_task_summary_actions(summary: dict[str, Any]) -> list[dict[str, str]]:
    """Return structured governance actions for dashboards and JSON consumers."""
    task_id = str(summary.get("task_id", "")).strip()
    if not task_id:
        return []

    active_runtime_impacted_workers = {
        str(worker_id).strip()
        for worker_id in summary.get("active_runtime_impacted_workers", [])
        if str(worker_id).strip()
    }
    active_runtime_impacted_statuses = {
        str(status).strip().upper()
        for status in summary.get("active_runtime_impacted_statuses", [])
        if str(status).strip()
    }
    restorable_workers = {
        str(worker_id).strip()
        for worker_id in summary.get("restorable_workers", [])
        if str(worker_id).strip()
    }

    actions: list[dict[str, str]] = []
    if "FROZEN" in active_runtime_impacted_statuses:
        actions.append(
            {
                "action": "freeze",
                "scope": "task",
                "task_id": task_id,
                "reason": "contain runtime risk",
                "severity": "danger",
                "badge": "containment",
            }
        )
    if "DEGRADED" in active_runtime_impacted_statuses:
        actions.append(
            {
                "action": "downgrade",
                "scope": "task",
                "task_id": task_id,
                "reason": "enter safe mode",
                "severity": "warning",
                "badge": "safe-mode",
            }
        )
    if restorable_workers and any(worker_id in restorable_workers for worker_id in active_runtime_impacted_workers):
        actions.append(
            {
                "action": "restore",
                "scope": "task",
                "task_id": task_id,
                "reason": "resume after review",
                "severity": "success",
                "badge": "restore",
            }
        )
    return actions


def _recommended_task_summary_commands(summary: dict[str, Any]) -> list[dict[str, str]]:
    """Return structured command suggestions for UI layers."""
    task_id = str(summary.get("task_id", "")).strip()
    if not task_id:
        return []

    commands: list[dict[str, str]] = [
        {
            "kind": "audit",
            "title": "Review Audit",
            "intent": "inspect",
            "severity": "info",
            "badge": "audit",
            "args": {"task_id": task_id},
            "command": f"bos governance audit-results --task-id {task_id}",
        }
    ]

    impacted_workers = [
        str(worker_id).strip()
        for worker_id in summary.get("impacted_workers", [])
        if str(worker_id).strip()
    ]
    if impacted_workers:
        commands.append(
            {
                "kind": "observe",
                "title": "Review Workers",
                "intent": "observe",
                "severity": "neutral",
                "badge": "workers",
                "args": {"worker_ids": impacted_workers},
                "command": "bos swarm radar --worker-id " + " / ".join(impacted_workers),
            }
        )

    active_runtime_impacted_workers = [
        str(worker_id).strip()
        for worker_id in summary.get("active_runtime_impacted_workers", [])
        if str(worker_id).strip()
    ]
    if active_runtime_impacted_workers:
        commands.append(
            {
                "kind": "observe_live",
                "title": "Inspect Live Workers",
                "intent": "observe-live",
                "severity": "warning",
                "badge": "live",
                "args": {"worker_ids": active_runtime_impacted_workers},
                "command": "bos swarm radar --worker-id " + " / ".join(active_runtime_impacted_workers),
            }
        )

    for action in summary.get("recommended_actions", []):
        action_name = str(action.get("action", "")).strip()
        reason = str(action.get("reason", "")).strip()
        if not action_name:
            continue
        commands.append(
            {
                "kind": "governance_action",
                "title": (
                    "Contain Risk"
                    if action_name == "freeze"
                    else "Enter Safe Mode"
                    if action_name == "downgrade"
                    else "Restore Workers"
                    if action_name == "restore"
                    else action_name.replace("_", " ").title()
                ),
                "intent": (
                    "mitigate"
                    if action_name in {"freeze", "downgrade"}
                    else "recover"
                    if action_name == "restore"
                    else "act"
                ),
                "severity": (
                    "danger"
                    if action_name == "freeze"
                    else "warning"
                    if action_name == "downgrade"
                    else "success"
                    if action_name == "restore"
                    else "neutral"
                ),
                "badge": (
                    "containment"
                    if action_name == "freeze"
                    else "safe-mode"
                    if action_name == "downgrade"
                    else "restore"
                    if action_name == "restore"
                    else action_name.replace("_", "-")
                ),
                "args": {
                    "task_id": task_id,
                    "action": action_name,
                    "reason": reason,
                },
                "command": "bos governance apply-action "
                f"--task-id {task_id} "
                f"--action {action_name} "
                '--actor-id <actor> '
                f'--reason "{reason}"',
            }
        )
    return commands


def _hero_task_summary_action(summary: dict[str, Any]) -> dict[str, Any] | None:
    """Return the single top-priority command object for cockpit primary action."""
    recommended_commands = list(summary.get("recommended_commands", []) or [])
    if not recommended_commands:
        return None

    for command in recommended_commands:
        if str(command.get("kind", "")).strip() == "governance_action":
            hero_action = dict(command)
            action_name = str(hero_action.get("args", {}).get("action", "")).strip()
            task_id = str(hero_action.get("args", {}).get("task_id", "")).strip()
            hero_action["confirmation_required"] = action_name in {"freeze", "downgrade"}
            hero_action["confirmation_prompt"] = (
                f"Contain runtime risk for impacted workers in task {task_id}?"
                if action_name == "freeze" and task_id
                else f"Enter safe mode for impacted workers in task {task_id}?"
                if action_name == "downgrade" and task_id
                else f"Restore impacted workers in task {task_id} after review?"
                if action_name == "restore" and task_id
                else ""
            )
            hero_action["safety_level"] = (
                "high"
                if action_name == "freeze"
                else "medium"
                if action_name in {"downgrade", "restore"}
                else "low"
            )
            hero_action["button_style"] = (
                "danger"
                if action_name == "freeze"
                else "warning"
                if action_name == "downgrade"
                else "success"
                if action_name == "restore"
                else "primary"
            )
            hero_action["emphasis"] = "high"
            return hero_action

    hero_action = dict(recommended_commands[0])
    hero_action["confirmation_required"] = False
    hero_action["confirmation_prompt"] = ""
    hero_action["safety_level"] = "low"
    hero_action["button_style"] = "secondary"
    hero_action["emphasis"] = "low"
    return hero_action


def _task_summary_risk_level(summary: dict[str, Any]) -> str:
    """Classify task risk from live runtime impacted statuses."""
    active_runtime_impacted_statuses = {
        str(status).strip().upper()
        for status in summary.get("active_runtime_impacted_statuses", [])
        if str(status).strip()
    }
    if "FROZEN" in active_runtime_impacted_statuses:
        return "high"
    if "DEGRADED" in active_runtime_impacted_statuses:
        return "medium"
    return "low"


def _task_summary_stability(summary: dict[str, Any]) -> str:
    """Project a human-readable stability classification for task-level governance."""
    risk_level = str(summary.get("risk_level", "low")).strip().lower()
    if risk_level == "high":
        return "critical"
    if risk_level == "medium":
        return "degraded"
    impacted_count = int(summary.get("impacted_count", 0) or 0)
    return "contained" if impacted_count > 0 else "stable"


def _task_summary_visual_semantics(summary: dict[str, Any]) -> tuple[str, str]:
    """Return top-level severity and badge for task-summary UI consumers."""
    risk_level = str(summary.get("risk_level", "low")).strip().lower()
    impacted_count = int(summary.get("impacted_count", 0) or 0)
    active_runtime_impacted_statuses = {
        str(status).strip().upper()
        for status in summary.get("active_runtime_impacted_statuses", [])
        if str(status).strip()
    }

    if risk_level == "high" or "FROZEN" in active_runtime_impacted_statuses:
        return ("danger", "frozen")
    if risk_level == "medium" or "DEGRADED" in active_runtime_impacted_statuses:
        return ("warning", "degraded")
    if impacted_count > 0:
        return ("neutral", "contained")
    return ("success", "stable")


def _task_summary_attention(summary: dict[str, Any]) -> tuple[str, str]:
    """Explain the primary operator concern behind the current task summary."""
    risk_level = str(summary.get("risk_level", "low")).strip().lower()
    active_runtime_impacted_statuses = {
        str(status).strip().upper()
        for status in summary.get("active_runtime_impacted_statuses", [])
        if str(status).strip()
    }
    impacted_count = int(summary.get("impacted_count", 0) or 0)

    if risk_level == "high" or "FROZEN" in active_runtime_impacted_statuses:
        return (
            "live_frozen_workers",
            "Live frozen workers still require containment.",
        )
    if risk_level == "medium" or "DEGRADED" in active_runtime_impacted_statuses:
        return (
            "live_degraded_workers",
            "Live degraded workers are still running in safe mode.",
        )
    if impacted_count > 0:
        return (
            "historical_impact_only",
            "Only historical impacted workers remain; no live runtime action needed.",
        )
    return ("stable", "No active or historical governance concern detected.")


def _build_governance_task_summary(task_id: str) -> dict[str, Any] | None:
    """Build the canonical task-level governance summary shared by CLI views."""
    records = _extract_orchestration_audit_records(
        _load_execution_results(),
        task_id=task_id,
    )
    if not records:
        return None

    summary = _build_task_governance_summary(records, task_id=task_id)
    record_statuses = {
        str(record.get("worker_id", "")).strip(): str(record.get("governance_status", "")).strip().upper() or "ACTIVE"
        for record in records
        if str(record.get("worker_id", "")).strip()
    }
    radar_workers = _load_swarm_radar_workers()
    active_runtime_workers = sorted(
        {
            str(worker.get("worker_id", "")).strip()
            for worker in radar_workers
            if str(worker.get("worker_id", "")).strip() and _is_active_runtime_worker(worker)
        }
    )
    summary["active_runtime_workers"] = active_runtime_workers
    summary["active_runtime_impacted_workers"] = [
        worker_id
        for worker_id in summary["impacted_workers"]
        if worker_id in active_runtime_workers
    ]
    summary["live_impacted_count"] = len(summary["active_runtime_impacted_workers"])
    radar_statuses = {
        str(worker.get("worker_id", "")).strip(): str(worker.get("governance_status", "")).strip().upper()
        for worker in radar_workers
        if str(worker.get("worker_id", "")).strip() and _is_active_runtime_worker(worker)
    }
    active_impacted_statuses = [
        radar_statuses.get(worker_id) or record_statuses.get(worker_id, "ACTIVE")
        for worker_id in summary["active_runtime_impacted_workers"]
    ]
    if active_impacted_statuses:
        summary["active_runtime_impacted_statuses"] = sorted(dict.fromkeys(active_impacted_statuses))
    summary["recommended_actions"] = _recommended_task_summary_actions(summary)
    summary["recommended_commands"] = _recommended_task_summary_commands(summary)
    summary["hero_action"] = _hero_task_summary_action(summary)
    summary["risk_level"] = _task_summary_risk_level(summary)
    summary["recommended_priority"] = (
        str(summary["recommended_actions"][0].get("action", "")).strip()
        if summary["recommended_actions"]
        else ""
    )
    severity, badge = _task_summary_visual_semantics(summary)
    summary["severity"] = severity
    summary["badge"] = badge
    summary["stability"] = _task_summary_stability(summary)
    summary["needs_attention"] = str(summary["risk_level"]).strip().lower() in {"high", "medium"}
    primary_concern, attention_reason = _task_summary_attention(summary)
    summary["primary_concern"] = primary_concern
    summary["attention_reason"] = attention_reason
    return summary


def _runtime_state_label(summary: dict[str, Any]) -> str:
    """Render a compact live runtime state label for cockpit views."""
    runtime_statuses = [
        str(status).strip().upper()
        for status in summary.get("active_runtime_impacted_statuses", [])
        if str(status).strip()
    ]
    live_count = int(summary.get("live_impacted_count", 0) or 0)
    if runtime_statuses:
        return " / ".join(runtime_statuses) + f" ({live_count} live)"
    return f"ACTIVE ({live_count} live)"


def _command_group(command: dict[str, Any]) -> str:
    """Classify cockpit command objects for UI grouping."""
    kind = str(command.get("kind", "")).strip()
    if kind == "governance_action":
        return "governance"
    if kind in {"audit", "observe", "observe_live"}:
        return "inspection"
    return "general"


def _decorate_cockpit_command(
    command: dict[str, Any] | None,
    *,
    slot: str | None = None,
) -> dict[str, Any]:
    """Attach UI-friendly cockpit metadata to a command object."""
    payload = dict(command or {})
    if not payload:
        return payload
    if slot:
        payload["slot"] = slot
    payload.setdefault("label", str(payload.get("title", "")).strip())
    payload.setdefault("description", str(payload.get("label", "")).strip())
    payload.setdefault("group", _command_group(payload))
    return payload


def _build_compact_cockpit_payload(summary: dict[str, Any], task_id: str) -> dict[str, Any]:
    """Build the lightweight cockpit payload used by compact consumers."""
    hero_action = dict(summary.get("hero_action") or {})
    next_commands = list(summary.get("recommended_commands", []) or [])
    next_command = dict(next_commands[0]) if next_commands else {}
    hero_command = _decorate_cockpit_command(hero_action)
    local_possession = _load_local_possession_runtime_projection()
    local_command = _decorate_cockpit_command(
        _local_possession_command(local_possession),
        slot="local",
    )
    unified_commands = list(next_commands)
    if local_command:
        unified_commands = [local_command, *unified_commands]
    return {
        "task_id": summary.get("task_id", task_id),
        "local_possession": local_possession,
        "local_command": local_command,
        "hero_action": hero_action,
        "hero_command": hero_command,
        "next_command": next_command,
        "commands": {
            "primary": _decorate_cockpit_command(hero_action, slot="primary"),
            "hero": _decorate_cockpit_command(hero_action, slot="hero"),
            "local": local_command,
            "next": _decorate_cockpit_command(next_command, slot="next"),
            "all": unified_commands,
        },
        "next_commands": next_commands,
    }


def _build_snapshot_cockpit_payload(summary: dict[str, Any], task_id: str) -> dict[str, Any]:
    """Build a dashboard-like snapshot payload from the canonical cockpit summary."""
    compact = _build_compact_cockpit_payload(summary, task_id)
    return {
        "view": "snapshot",
        "task_id": compact["task_id"],
        "signals": {
            "risk": str(summary.get("risk_level", "low")).strip(),
            "severity": str(summary.get("severity", "neutral")).strip(),
            "stability": str(summary.get("stability", "stable")).strip(),
            "runtime_state": _runtime_state_label(summary),
            "concern": str(summary.get("primary_concern", "stable")).strip(),
        },
        "local_possession": compact.get("local_possession"),
        "local_command": compact.get("local_command"),
        "hero_action": compact["hero_action"],
        "primary_command": compact["commands"]["primary"],
        "next_command": compact["next_command"],
        "next_commands": compact["next_commands"],
        "commands": compact["commands"],
    }


def _render_snapshot_cockpit_html(payload: dict[str, Any]) -> str:
    """Render a minimal HTML dashboard mock from snapshot payload."""
    signals = payload.get("signals", {}) or {}
    local_possession = payload.get("local_possession", {}) or {}
    hero_action = payload.get("hero_action", {}) or {}
    primary_command = payload.get("primary_command", {}) or {}
    local_command = payload.get("local_command", {}) or {}
    next_command = payload.get("next_command", {}) or {}
    next_commands = list(payload.get("next_commands", []) or [])
    severity = str(signals.get("severity", "neutral")).strip() or "neutral"
    task_id = str(payload.get("task_id", "")).strip()
    risk = str(signals.get("risk", "low")).strip()
    stability = str(signals.get("stability", "stable")).strip()
    runtime_state = str(signals.get("runtime_state", "ACTIVE (0 live)")).strip()
    concern = str(signals.get("concern", "stable")).strip()
    local_possession_label = _local_possession_label(local_possession)
    hero_title = str(hero_action.get("title", "—")).strip()
    primary_label = str(primary_command.get("title", primary_command.get("label", "—"))).strip()
    primary_cmd = str(primary_command.get("command", "")).strip()
    local_label = str(local_command.get("title", local_command.get("label", "—"))).strip()
    local_cmd = str(local_command.get("command", "")).strip()
    next_label = str(next_command.get("title", next_command.get("label", "—"))).strip()
    hero_status = (
        str(hero_action.get("button_style", "secondary")).strip()
        + " | safety="
        + str(hero_action.get("safety_level", "low")).strip()
        + " | confirm="
        + ("yes" if bool(hero_action.get("confirmation_required")) else "no")
    )
    signal_cards = "\n".join(
        [
            f'      <article class="signal-card"><strong>Risk</strong><span>{risk}</span></article>',
            f'      <article class="signal-card"><strong>Stability</strong><span>{stability}</span></article>',
            f'      <article class="signal-card"><strong>Runtime</strong><span>{runtime_state}</span></article>',
            f'      <article class="signal-card"><strong>Concern</strong><span>{concern}</span></article>',
        ]
    )
    local_possession_card = (
        '    <section class="local-possession">\n'
        f'      <article class="signal-card"><strong>Local Possession</strong><span>{local_possession_label}</span></article>\n'
        "    </section>"
        if local_possession_label != "—"
        else ""
    )
    action_cards = "\n".join(
        [
            "\n".join(
                [
                    f'      <article class="action-card severity-{str(command.get("severity", "neutral")).strip()}">',
                    f'        <strong>{str(command.get("title", command.get("label", "—"))).strip()}</strong>',
                    '        <div class="action-meta">',
                    f'          <span class="badge">{str(command.get("badge", "general")).strip()}</span>',
                    f'          <span class="intent">{str(command.get("intent", "act")).strip()}</span>',
                    "        </div>",
                    f'        <code>{str(command.get("command", "")).strip()}</code>',
                    "      </article>",
                ]
            )
            for command in next_commands
            if str(command.get("command", "")).strip()
        ]
    )
    return "\n".join(
        [
            "<!doctype html>",
            '<html lang="zh-CN">',
            "<head>",
            '  <meta charset="utf-8" />',
            '  <meta name="viewport" content="width=device-width, initial-scale=1" />',
            "  <title>Hive Sovereignty Cockpit Snapshot</title>",
            "  <style>",
            "    :root { color-scheme: light; }",
            "    body { margin: 0; padding: 32px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f5f7fb; color: #172033; }",
            "    .governance-cockpit-snapshot { max-width: 860px; margin: 0 auto; background: #ffffff; border-radius: 20px; box-shadow: 0 18px 50px rgba(23, 32, 51, 0.10); padding: 28px; border-top: 8px solid #7a8aa0; }",
            "    .governance-cockpit-snapshot.warning { border-top-color: #d97706; }",
            "    .governance-cockpit-snapshot.danger { border-top-color: #dc2626; }",
            "    .governance-cockpit-snapshot.success { border-top-color: #16a34a; }",
            "    h1 { margin: 0 0 20px; font-size: 28px; line-height: 1.2; }",
            "    .hero-panel, .signals, .actions, .local-possession { display: grid; gap: 12px; margin-top: 20px; }",
            "    .hero-panel { grid-template-columns: 1.2fr 1fr; align-items: stretch; }",
            "    .signals { grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); }",
            "    .hero-card, .command-card, .signal-card, .action-card { background: #f8fafc; border-radius: 14px; padding: 14px 16px; }",
            "    .actions { grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }",
            "    .action-card.severity-warning { border: 1px solid rgba(217, 119, 6, 0.35); }",
            "    .action-card.severity-success { border: 1px solid rgba(22, 163, 74, 0.35); }",
            "    .action-card.severity-danger { border: 1px solid rgba(220, 38, 38, 0.35); }",
            "    .action-meta { display: flex; gap: 8px; align-items: center; margin-top: 8px; }",
            "    .badge, .intent { display: inline-flex; align-items: center; border-radius: 999px; padding: 4px 10px; font-size: 12px; font-weight: 700; }",
            "    .badge { background: #e2e8f0; color: #334155; }",
            "    .intent { background: #dbeafe; color: #1d4ed8; }",
            "    strong { display: block; font-size: 12px; text-transform: uppercase; letter-spacing: 0.08em; color: #64748b; margin-bottom: 6px; }",
            "    span { font-size: 16px; font-weight: 600; color: #172033; }",
            "    code { display: block; margin-top: 10px; padding: 12px 14px; background: #0f172a; color: #e2e8f0; border-radius: 14px; overflow-wrap: anywhere; }",
            "  </style>",
            "</head>",
            "<body>",
            f'  <section class="governance-cockpit-snapshot {severity}">',
            f"    <h1>{task_id}</h1>",
            '    <section class="hero-panel">',
            '      <article class="hero-card">',
            f"        <strong>Hero</strong><span>{hero_title}</span>",
            f"        <strong>Hero Status</strong><span>{hero_status}</span>",
            (
                f"        <strong>Local Next</strong><span>{local_label}</span>"
                if local_cmd
                else ""
            ),
            f"        <strong>Next</strong><span>{next_label}</span>",
            "      </article>",
            '      <article class="command-card">',
            f"        <strong>Primary Command</strong><span>{primary_label}</span>",
            f"        <code>{primary_cmd}</code>",
            (
                f"        <strong>Local Command</strong><span>{local_label}</span>"
                if local_cmd
                else ""
            ),
            (f"        <code>{local_cmd}</code>" if local_cmd else ""),
            "      </article>",
            "    </section>",
            '    <section class="signals">',
            signal_cards,
            "    </section>",
            local_possession_card,
            '    <section class="actions">',
            action_cards,
            "    </section>",
            "  </section>",
            "</body>",
            "</html>",
        ]
    )


def _render_snapshot_bundle_index(entries: list[dict[str, Any]]) -> str:
    """Render a tiny bundle index page for snapshot demo export."""
    severity_order = {"danger": 0, "warning": 1, "neutral": 2, "success": 3}
    section_titles = {
        "danger": "Critical Tasks",
        "warning": "Attention Tasks",
        "neutral": "Contained Tasks",
        "success": "Stable Tasks",
    }
    grouped_cards: list[str] = []
    sorted_entries = sorted(
        entries,
        key=lambda entry: (
            severity_order.get(str(entry.get("severity", "neutral")).strip(), 99),
            str(entry.get("task_id", "")).strip(),
        ),
    )
    for severity in ["danger", "warning", "neutral", "success"]:
        severity_entries = [
            entry
            for entry in sorted_entries
            if str(entry.get("severity", "neutral")).strip() == severity
        ]
        if not severity_entries:
            continue
        cards = "\n".join(
            [
                "\n".join(
                    [
                        f'      <article class="demo-card {severity}">',
                        f'        <h3>{str(entry.get("task_id", "")).strip()}</h3>',
                        '        <div class="meta">',
                        f'          <div><strong>Risk</strong><span>{str(entry.get("risk", "low")).strip()}</span></div>',
                        f'          <div><strong>Concern</strong><span>{str(entry.get("concern", "stable")).strip()}</span></div>',
                        f'          <div><strong>Hero</strong><span>{str(entry.get("hero", "—")).strip()}</span></div>',
                        "        </div>",
                        f'        <a href="{str(entry.get("page_name", "")).strip()}">Open snapshot page</a>',
                        "      </article>",
                    ]
                )
                for entry in severity_entries
            ]
        )
        grouped_cards.append(
            "\n".join(
                [
                    f'    <section class="demo-section severity-{severity}">',
                    f'      <h2>{section_titles[severity]}</h2>',
                    '      <div class="demo-grid">',
                    cards,
                    "      </div>",
                    "    </section>",
                ]
            )
        )
    summary_counts = {
        "total": len(entries),
        "danger": len([entry for entry in entries if str(entry.get("severity", "")).strip() == "danger"]),
        "warning": len([entry for entry in entries if str(entry.get("severity", "")).strip() == "warning"]),
        "success": len([entry for entry in entries if str(entry.get("severity", "")).strip() == "success"]),
    }
    generated_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
    return "\n".join(
        [
            "<!doctype html>",
            '<html lang="zh-CN">',
            "<head>",
            '  <meta charset="utf-8" />',
            '  <meta name="viewport" content="width=device-width, initial-scale=1" />',
            "  <title>Hive Sovereignty Cockpit Demo</title>",
            "  <style>",
            "    body { margin: 0; padding: 32px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f5f7fb; color: #172033; }",
            "    .summary { max-width: 960px; margin: 0 auto 18px; display: grid; gap: 12px; }",
            "    .summary-meta { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; }",
            "    .summary-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; }",
            "    .summary-card { background: #ffffff; border-radius: 16px; padding: 16px 18px; box-shadow: 0 12px 36px rgba(23, 32, 51, 0.08); }",
            "    .demo-stack { max-width: 960px; margin: 0 auto; display: grid; gap: 22px; }",
            "    .demo-section { display: grid; gap: 14px; }",
            "    .demo-grid { display: grid; gap: 16px; }",
            "    .demo-card { background: #ffffff; border-radius: 18px; padding: 24px; box-shadow: 0 18px 50px rgba(23, 32, 51, 0.10); border-left: 8px solid #7a8aa0; }",
            "    .demo-card.warning { border-left-color: #d97706; }",
            "    .demo-card.danger { border-left-color: #dc2626; }",
            "    .demo-card.success { border-left-color: #16a34a; }",
            "    h1 { max-width: 960px; margin: 0 auto 18px; font-size: 28px; }",
            "    h2 { margin: 0 0 18px; font-size: 22px; }",
            "    h3 { margin: 0 0 18px; font-size: 20px; }",
            "    .meta { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin: 18px 0; }",
            "    .meta div { background: #f8fafc; border-radius: 14px; padding: 12px 14px; }",
            "    strong { display: block; font-size: 12px; text-transform: uppercase; letter-spacing: 0.08em; color: #64748b; margin-bottom: 6px; }",
            "    span { font-size: 16px; font-weight: 600; }",
            "    a { display: inline-block; margin-top: 12px; color: #1d4ed8; font-weight: 700; text-decoration: none; }",
            "  </style>",
            "</head>",
            "<body>",
            "  <h1>Hive Sovereignty Cockpit Demo</h1>",
            '  <section class="summary">',
            "    <h2>Summary</h2>",
            '    <div class="summary-meta">',
            f'      <article class="summary-card"><strong>Last Updated</strong><span>{generated_at}</span></article>',
            f'      <article class="summary-card"><strong>Generated At</strong><span>{generated_at}</span></article>',
            "    </div>",
            '    <div class="summary-grid">',
            f'      <article class="summary-card"><strong>Total Tasks</strong><span>{summary_counts["total"]}</span></article>',
            f'      <article class="summary-card"><strong>Critical</strong><span>{summary_counts["danger"]}</span></article>',
            f'      <article class="summary-card"><strong>Attention</strong><span>{summary_counts["warning"]}</span></article>',
            f'      <article class="summary-card"><strong>Stable</strong><span>{summary_counts["success"]}</span></article>',
            "    </div>",
            "  </section>",
            '  <section class="demo-stack">',
            "\n".join(grouped_cards),
            "  </section>",
            "</body>",
            "</html>",
        ]
    )


def _build_snapshot_bundle_manifest(
    entries: list[dict[str, Any]],
    *,
    primary_task_id: str,
) -> dict[str, Any]:
    """Build a lightweight machine-readable manifest for snapshot demo bundles."""
    normalized_entries = [
        {
            "task_id": str(entry.get("task_id", "")).strip(),
            "page_name": str(entry.get("page_name", "")).strip(),
            "risk": str(entry.get("risk", "low")).strip(),
            "severity": str(entry.get("severity", "neutral")).strip(),
            "concern": str(entry.get("concern", "stable")).strip(),
            "hero": str(entry.get("hero", "—")).strip(),
            "local_possession": dict(entry.get("local_possession") or {}),
            "local_command": dict(entry.get("local_command") or {}),
            "commands": dict(entry.get("commands") or {}),
        }
        for entry in entries
    ]
    summary = {
        "total_tasks": len(normalized_entries),
        "critical": len([entry for entry in normalized_entries if entry["severity"] == "danger"]),
        "attention": len([entry for entry in normalized_entries if entry["severity"] == "warning"]),
        "contained": len([entry for entry in normalized_entries if entry["severity"] == "neutral"]),
        "stable": len([entry for entry in normalized_entries if entry["severity"] == "success"]),
    }
    generated_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
    return {
        "view": "snapshot-bundle",
        "primary_task_id": primary_task_id,
        "primary_page": f"{primary_task_id}.html",
        "index_page": "index.html",
        "generated_at": generated_at,
        "site": {
            "title": "Hive Sovereignty Cockpit Demo",
            "kind": "governance-cockpit-demo",
            "generated_at": generated_at,
            "primary_task_id": primary_task_id,
        },
        "total_tasks": len(normalized_entries),
        "summary": summary,
        "pages": {
            "index": "index.html",
            "primary": f"{primary_task_id}.html",
            "tasks": {
                entry["task_id"]: entry["page_name"]
                for entry in normalized_entries
            },
        },
        "tasks": normalized_entries,
    }


def _parse_bundle_task_ids(primary_task_id: str, raw_bundle_tasks: str) -> list[str]:
    """Parse and normalize bundle task ids, keeping the primary task first."""
    task_ids: list[str] = []
    for candidate in [primary_task_id, *raw_bundle_tasks.split(",")]:
        task_id = str(candidate).strip()
        if task_id and task_id not in task_ids:
            task_ids.append(task_id)
    return task_ids


def handle_governance_audit_results(args: argparse.Namespace) -> None:
    """Render orchestration audit records from execution results."""
    task_id: str | None = getattr(args, "task_id", None)
    worker_id: str | None = getattr(args, "worker_id", None)
    as_json: bool = getattr(args, "json", False)

    records = _extract_orchestration_audit_records(
        _load_execution_results(),
        task_id=task_id,
        worker_id=worker_id,
    )

    if as_json:
        click.echo(json.dumps(records, indent=2, ensure_ascii=False))
        return

    if not records:
        print_info("No orchestration audit results found")
        return

    title = "Governance Audit Results"
    if task_id:
        title = f"Governance Audit Results ({task_id})"

    table = create_table(
        title,
        [
            "Task ID",
            "Worker ID",
            "Orchestration ID",
            "Target",
            "Control Plane",
            "Governance",
            "Last Action",
            "Reason",
            "Lineage",
            "Controller Session",
            "Controller Node",
        ],
    )
    for record in records:
        table.add_row(
            record["task_id"] or "—",
            record["worker_id"] or "—",
            record["orchestration_id"] or "—",
            record["orchestration_target"] or "—",
            record["control_plane"] or "passive",
            record["governance_status"] or "ACTIVE",
            record["last_action"] or "—",
            record["last_reason"] or "—",
            record["lineage_display"] or record["worker_id"] or "—",
            record["controller_session_id"] or "—",
            record["controller_node_id"] or "—",
        )
    console.print(table)
    if task_id:
        print_info(f"Summary: {_summarize_governance_statuses(records)}")
    for recommendation in _recommended_audit_next_steps(records):
        print_info(recommendation)


def handle_governance_task_summary(args: argparse.Namespace) -> None:
    """Render a compact governance summary for a single task."""
    task_id = str(getattr(args, "task_id", "") or "").strip()
    as_json: bool = getattr(args, "json", False)
    if not task_id:
        print_error("task_id is required")
        return

    summary = _build_governance_task_summary(task_id)
    if summary is None:
        print_info(f"No governance task summary found for task_id {task_id}")
        return

    if as_json:
        click.echo(json.dumps(summary, indent=2, ensure_ascii=False))
        return

    table = create_table(
        f"Governance Task Summary ({task_id})",
        [
            "Task ID",
            "Total",
            "Active",
            "Degraded",
            "Frozen",
            "Reclaimed",
            "Impacted",
            "Restorable",
        ],
    )
    counts = summary["status_counts"]
    table.add_row(
        summary["task_id"],
        str(summary["total_workers"]),
        str(counts.get("ACTIVE", 0)),
        str(counts.get("DEGRADED", 0)),
        str(counts.get("FROZEN", 0)),
        str(counts.get("RECLAIMED", 0)),
        " / ".join(summary["impacted_workers"]) or "—",
        " / ".join(summary["restorable_workers"]) or "—",
    )
    console.print(table)
    print_info(
        "Counts: impacted="
        + str(summary.get("impacted_count", 0))
        + " | live="
        + str(summary.get("live_impacted_count", 0))
        + " | restorable="
        + str(summary.get("restorable_count", 0))
    )
    print_info(
        "Risk: "
        + str(summary.get("risk_level", "low")).strip()
        + " | Priority: "
        + (str(summary.get("recommended_priority", "")).strip() or "—")
    )
    print_info(
        "Severity: "
        + str(summary.get("severity", "neutral")).strip()
        + " | Badge: "
        + str(summary.get("badge", "stable")).strip()
    )
    print_info(
        "Stability: "
        + str(summary.get("stability", "stable")).strip()
        + " | Needs Attention: "
        + ("yes" if bool(summary.get("needs_attention")) else "no")
    )
    print_info(
        "Concern: "
        + str(summary.get("primary_concern", "stable")).strip()
        + " | "
        + str(summary.get("attention_reason", "No active or historical governance concern detected.")).strip()
    )
    for recommendation in _recommended_task_summary_next_steps(summary):
        print_info(recommendation)


def handle_governance_cockpit(args: argparse.Namespace) -> None:
    """Render a focused cockpit view centered on the current hero action."""
    task_id = str(getattr(args, "task_id", "") or "").strip()
    as_json: bool = getattr(args, "json", False)
    hero_only: bool = bool(getattr(args, "hero_only", False) or getattr(args, "compact", False))
    as_card: bool = bool(getattr(args, "card", False))
    as_snapshot: bool = bool(getattr(args, "snapshot", False))
    as_html: bool = bool(getattr(args, "html", False))
    output_path = str(getattr(args, "output", "") or "").strip()
    bundle_dir = str(getattr(args, "bundle_dir", "") or "").strip()
    bundle_tasks = str(getattr(args, "bundle_tasks", "") or "").strip()
    copy_command: bool = bool(getattr(args, "copy_command", False))
    if not task_id:
        print_error("task_id is required")
        return

    summary = _build_governance_task_summary(task_id)
    if summary is None:
        print_info(f"No governance cockpit found for task_id {task_id}")
        return
    local_possession = _load_local_possession_runtime_projection()

    if as_json:
        if as_snapshot:
            click.echo(
                json.dumps(
                    _build_snapshot_cockpit_payload(summary, task_id),
                    indent=2,
                    ensure_ascii=False,
                )
            )
            return
        if hero_only:
            click.echo(
                json.dumps(
                    _build_compact_cockpit_payload(summary, task_id),
                    indent=2,
                    ensure_ascii=False,
                )
            )
            return
        click.echo(
            json.dumps(
                {
                    "summary": summary,
                    "local_possession": local_possession,
                    "hero_action": summary.get("hero_action"),
                    "next_commands": summary.get("recommended_commands", []),
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return

    hero_action = dict(summary.get("hero_action") or {})
    hero_command = str(hero_action.get("command", "")).strip()
    fallback_next_command = ""
    if not hero_command:
        for candidate in summary.get("recommended_commands", []):
            command = str(candidate.get("command", "")).strip()
            if command:
                fallback_next_command = command
                break
    copy_friendly_command = hero_command or fallback_next_command
    if as_snapshot and as_html:
        payload = _build_snapshot_cockpit_payload(summary, task_id)
        html = _render_snapshot_cockpit_html(payload)
        if bundle_dir:
            bundle_path = Path(bundle_dir)
            bundle_path.mkdir(parents=True, exist_ok=True)
            bundle_entries: list[dict[str, Any]] = []
            for bundled_task_id in _parse_bundle_task_ids(task_id, bundle_tasks):
                bundled_summary = (
                    summary if bundled_task_id == task_id else _build_governance_task_summary(bundled_task_id)
                )
                if bundled_summary is None:
                    continue
                bundled_payload = _build_snapshot_cockpit_payload(
                    bundled_summary,
                    bundled_task_id,
                )
                page_name = f"{bundled_task_id}.html"
                (bundle_path / page_name).write_text(
                    _render_snapshot_cockpit_html(bundled_payload),
                    encoding="utf-8",
                )
                bundle_entries.append(
                    {
                        "task_id": str(bundled_payload.get("task_id", bundled_task_id)).strip(),
                        "page_name": page_name,
                        "risk": str(bundled_payload.get("signals", {}).get("risk", "low")).strip(),
                        "severity": str(
                            bundled_payload.get("signals", {}).get("severity", "neutral")
                        ).strip(),
                        "concern": str(
                            bundled_payload.get("signals", {}).get("concern", "stable")
                        ).strip(),
                        "hero": str(
                            bundled_payload.get("hero_action", {}).get("title", "—")
                        ).strip(),
                        "local_possession": dict(bundled_payload.get("local_possession") or {}),
                        "local_command": dict(bundled_payload.get("local_command") or {}),
                        "commands": dict(bundled_payload.get("commands") or {}),
                    }
                )
            (bundle_path / "index.html").write_text(
                _render_snapshot_bundle_index(bundle_entries),
                encoding="utf-8",
            )
            (bundle_path / "manifest.json").write_text(
                json.dumps(
                    _build_snapshot_bundle_manifest(
                        bundle_entries,
                        primary_task_id=task_id,
                    ),
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            print_success(f"Cockpit snapshot bundle written to {bundle_path}")
        elif output_path:
            Path(output_path).write_text(html, encoding="utf-8")
            print_success(f"Snapshot HTML written to {output_path}")
        else:
            click.echo(html)
        return

    if as_snapshot:
        compact = _build_compact_cockpit_payload(summary, task_id)
        print_info("Snapshot: " + str(summary.get("task_id", task_id)))
        print_info(
            "Signals: risk="
            + str(summary.get("risk_level", "low")).strip()
            + " | severity="
            + str(summary.get("severity", "neutral")).strip()
            + " | stability="
            + str(summary.get("stability", "stable")).strip()
        )
        print_info("Runtime: " + _runtime_state_label(summary))
        if local_possession:
            print_info("Local Possession: " + _local_possession_label(local_possession))
        local_command = str(compact.get("local_command", {}).get("command", "")).strip()
        if local_command:
            print_info("Local Next: " + local_command)
        print_info("Hero: " + str(hero_action.get("title", "—")).strip())
        primary_command = str(
            compact.get("commands", {}).get("primary", {}).get("command", "")
        ).strip()
        if primary_command:
            print_info("Primary Command: " + primary_command)
        next_title = str(compact.get("next_command", {}).get("title", "")).strip()
        if next_title:
            print_info("Next: " + next_title)
        next_followup_command = str(compact.get("next_command", {}).get("command", "")).strip()
        if next_followup_command:
            print_info("Next Command: " + next_followup_command)
        return
    if not hero_only:
        if as_card:
            table = create_table(
                f"Governance Cockpit Card ({task_id})",
                ["Field", "Value"],
            )
            runtime_state = _runtime_state_label(summary)
            table.add_row("Task ID", str(summary.get("task_id", task_id)))
            table.add_row("Risk", str(summary.get("risk_level", "low")))
            table.add_row("Runtime State", runtime_state)
            table.add_row("Priority", str(summary.get("recommended_priority", "") or "—"))
            table.add_row("Severity", str(summary.get("severity", "neutral")))
            if local_possession:
                table.add_row("Local Possession", _local_possession_label(local_possession))
                local_command = str(
                    _build_compact_cockpit_payload(summary, task_id)
                    .get("local_command", {})
                    .get("command", "")
                ).strip()
                if local_command:
                    table.add_row("Local Next", local_command)
            table.add_row("Hero", str(hero_action.get("title", "—")))
            table.add_row(
                "Hero Status",
                str(hero_action.get("button_style", "secondary"))
                + " | safety="
                + str(hero_action.get("safety_level", "low"))
                + " | confirm="
                + ("yes" if bool(hero_action.get("confirmation_required")) else "no"),
            )
            table.add_row("Next Step", str(hero_action.get("title", "—")))
            table.add_row("Concern", str(summary.get("primary_concern", "stable")))
            if copy_command and copy_friendly_command:
                table.add_row("Next Command", copy_friendly_command)
        else:
            table = create_table(
                f"Governance Cockpit ({task_id})",
                ["Task ID", "Risk", "Priority", "Hero", "Concern"],
            )
            table.add_row(
                str(summary.get("task_id", task_id)),
                str(summary.get("risk_level", "low")),
                str(summary.get("recommended_priority", "") or "—"),
                str(hero_action.get("title", "—")),
                str(summary.get("primary_concern", "stable")),
            )
        console.print(table)
    if local_possession:
        print_info("Local Possession: " + _local_possession_label(local_possession))
        local_command = str(
            _build_compact_cockpit_payload(summary, task_id).get("local_command", {}).get("command", "")
        ).strip()
        if local_command:
            print_info("Local Next: " + local_command)
    print_info(
        "Hero: "
        + str(hero_action.get("title", "—"))
        + " | style="
        + str(hero_action.get("button_style", "secondary"))
        + " | emphasis="
        + str(hero_action.get("emphasis", "low"))
    )
    print_info(
        "Hero Risk: safety="
        + str(hero_action.get("safety_level", "low"))
        + " | confirmation="
        + ("yes" if bool(hero_action.get("confirmation_required")) else "no")
    )
    if str(hero_action.get("confirmation_prompt", "")).strip():
        print_info("Hero Prompt: " + str(hero_action.get("confirmation_prompt", "")).strip())
    if hero_command:
        print_info("Hero Command: " + hero_command)
        if copy_command and not as_json and not as_card:
            print_info("Next Command: " + hero_command)
    elif copy_command and not as_json and not as_card and fallback_next_command:
        print_info("Next Command: " + fallback_next_command)


def handle_governance_apply_action(args: argparse.Namespace) -> None:
    """Apply a governance action to persisted execution audit records."""
    runtime_result: dict[str, object] | None = None
    runtime_payload = {
        "action": str(args.action),
        "actor_id": str(args.actor_id),
        "reason": str(args.reason),
    }
    worker_id_arg = str(getattr(args, "worker_id", "") or "").strip()
    if worker_id_arg:
        runtime_payload["worker_id"] = worker_id_arg
    else:
        runtime_payload["task_id"] = str(args.task_id)

    if worker_id_arg or str(args.task_id).strip():
        try:
            daemon_result = bos_call(
                "bos://execution/swarm/governance_action",
                runtime_payload,
            )
            if daemon_result.get("status") == "success":
                data = daemon_result.get("data", daemon_result)
                if isinstance(data, dict):
                    runtime_result = data
        except (AttributeError, DaemonConnectionError, KeyError, OSError, TypeError, ValueError):
            runtime_result = None

    try:
        from organs.D_Execution.organs.engine.result_bus import ResultBus  # type: ignore
    except ImportError as exc:
        print_error(f"ResultBus unavailable: {exc}")
        return

    result_bus = _get_result_bus_instance(ResultBus)
    runtime_scope = (
        str(runtime_result.get("target_scope", "")).strip().lower() if runtime_result else ""
    )
    runtime_success_workers = [
        str(worker).strip()
        for worker in (runtime_result or {}).get("affected_workers", [])
        if str(worker).strip()
    ]
    if runtime_scope == "task" and runtime_success_workers:
        persisted_updates = [
            result_bus.apply_governance_action(
                task_id=str(args.task_id),
                worker_id=runtime_worker_id,
                action=str(args.action),
                actor_id=str(args.actor_id),
                reason=str(args.reason),
            )
            for runtime_worker_id in runtime_success_workers
        ]
        last_update = persisted_updates[-1]
        result = {
            "task_id": str(args.task_id),
            "worker_id": "",
            "target_scope": "task",
            "affected_count": len(runtime_success_workers),
            "affected_workers": runtime_success_workers,
            "governance_status": last_update.get("governance_status", ""),
            "last_action": last_update.get("last_action", ""),
            "last_reason": last_update.get("last_reason", ""),
        }
    else:
        result = result_bus.apply_governance_action(
            task_id=str(args.task_id),
            worker_id=str(args.worker_id) if getattr(args, "worker_id", None) else None,
            action=str(args.action),
            actor_id=str(args.actor_id),
            reason=str(args.reason),
        )

    if runtime_result:
        result.update(
            {
                "runtime_effect": runtime_result.get("runtime_effect", ""),
                "runtime_governance_status": runtime_result.get(
                    "governance_status",
                    result.get("governance_status", ""),
                ),
                "target_scope": runtime_result.get(
                    "target_scope",
                    result.get("target_scope", ""),
                ),
                "affected_count": runtime_result.get(
                    "affected_count",
                    result.get("affected_count", 0),
                ),
                "affected_workers": runtime_result.get(
                    "affected_workers",
                    result.get("affected_workers", []),
                ),
                "total_workers": runtime_result.get(
                    "total_workers",
                    result.get("total_workers", 0),
                ),
                "skipped_workers": runtime_result.get("skipped_workers", []),
                "failed_workers": runtime_result.get("failed_workers", []),
                "partial_failure": runtime_result.get("partial_failure", False),
            }
        )

    if getattr(args, "json", False):
        click.echo(json.dumps(result, indent=2, ensure_ascii=False))
        return

    runtime_suffix = ""
    if result.get("runtime_effect"):
        runtime_suffix = f" [runtime={result['runtime_effect']}]"

    target_scope = str(result.get("target_scope", "worker")).strip().lower()
    affected_count = int(result.get("affected_count", 0) or 0)
    total_workers = int(result.get("total_workers", 0) or 0)
    affected_workers = [
        str(worker).strip()
        for worker in result.get("affected_workers", [])
        if str(worker).strip()
    ]
    skipped_workers = [
        str(worker).strip()
        for worker in result.get("skipped_workers", [])
        if str(worker).strip()
    ]
    failed_workers = [
        (
            str(item.get("worker_id", "")).strip(),
            str(item.get("message", "")).strip(),
        )
        for item in result.get("failed_workers", [])
        if str(item.get("worker_id", "")).strip()
    ]
    worker_id = str(result.get("worker_id", "")).strip()
    if target_scope == "task":
        worker_label = f"task {args.task_id}"
        if total_workers > 0 and affected_count != total_workers:
            suffix = "worker" if total_workers == 1 else "workers"
            worker_label += f" ({affected_count}/{total_workers} {suffix})"
        elif affected_count > 0:
            suffix = "worker" if affected_count == 1 else "workers"
            worker_label += f" ({affected_count} {suffix})"
    else:
        worker_label = worker_id or (affected_workers[0] if affected_workers else "unknown-worker")

    print_success(
        "Applied governance action "
        f"{result['last_action']} to {worker_label} "
        f"-> {result['governance_status']} ({result['last_reason']})"
        f"{runtime_suffix}"
    )
    if target_scope == "task":
        if skipped_workers:
            print_info(
                "Runtime skipped inactive workers: " + ", ".join(skipped_workers)
            )
        if failed_workers:
            print_info(
                "Runtime failed workers: "
                + ", ".join(f"{worker} ({message})" for worker, message in failed_workers)
            )
        print_info(f"Next: bos governance audit-results --task-id {args.task_id}")
    elif worker_id:
        print_info(f"Next: bos swarm radar --worker-id {worker_id}")
        print_info(f"Next: bos governance audit-results --worker-id {worker_id}")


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

    p_hive = gov_sub.add_parser("hive", help="Hive runtime operator surfaces")
    hive_sub = p_hive.add_subparsers(dest="governance_hive_cmd", metavar="<hive-command>")
    hive_sub.required = True

    p_hive_members = hive_sub.add_parser("members", help="Family hive membership surface")
    p_hive_members.add_argument(
        "--action",
        choices=["list", "register", "remove", "trust", "get"],
        default="list",
        help="Membership action",
    )
    p_hive_members.add_argument("--twin-id", help="Twin identifier")
    p_hive_members.add_argument("--member-name", help="Member display name")
    p_hive_members.add_argument("--role", default="member", help="Member role")
    p_hive_members.add_argument("--trust-level", help="Trust level")
    p_hive_members.add_argument("--json", action="store_true", help="JSON格式输出")
    p_hive_members.set_defaults(func=handle_governance_hive_members)

    p_hive_deliberate = hive_sub.add_parser("deliberate", help="Hive deliberation surface")
    p_hive_deliberate.add_argument(
        "--action",
        choices=["create", "submit_proposal", "vote", "resolve", "active"],
        default="create",
        help="Deliberation action",
    )
    p_hive_deliberate.add_argument("--topic", help="Deliberation topic")
    p_hive_deliberate.add_argument(
        "--participant",
        action="append",
        default=[],
        help="Participant twin_id (repeatable)",
    )
    p_hive_deliberate.add_argument("--consensus-mode", default="majority", help="Consensus mode")
    p_hive_deliberate.add_argument("--anonymous", action="store_true", help="Anonymous voting")
    p_hive_deliberate.add_argument("--session-id", help="Session identifier")
    p_hive_deliberate.add_argument("--twin-id", help="Twin identifier")
    p_hive_deliberate.add_argument("--content", help="Proposal content")
    p_hive_deliberate.add_argument("--proposal-id", help="Proposal identifier")
    p_hive_deliberate.add_argument("--vote-type", help="Vote type")
    p_hive_deliberate.add_argument("--weight", type=float, default=1.0, help="Vote weight")
    p_hive_deliberate.add_argument("--json", action="store_true", help="JSON格式输出")
    p_hive_deliberate.set_defaults(func=handle_governance_hive_deliberate)

    p_hive_federate = hive_sub.add_parser("federate", help="Hive federated learning surface")
    p_hive_federate.add_argument(
        "--action",
        choices=["init", "submit_gradient", "aggregate", "status", "apply"],
        default="status",
        help="Federated learning action",
    )
    p_hive_federate.add_argument(
        "--participant",
        action="append",
        default=[],
        help="Participant twin_id (repeatable)",
    )
    p_hive_federate.add_argument(
        "--governance-scope",
        choices=["family", "cluster"],
        default="family",
        help="Governance scope for the federated action",
    )
    p_hive_federate.add_argument(
        "--consent-acknowledged",
        action="store_true",
        help="Explicitly acknowledge consent when replaying an approved cluster-scope action",
    )
    p_hive_federate.add_argument("--round-id", help="Round identifier")
    p_hive_federate.add_argument("--twin-id", help="Twin identifier")
    p_hive_federate.add_argument("--gradient-json", help="Gradient vector as JSON list")
    p_hive_federate.add_argument("--global-model-json", help="Global model as JSON list")
    p_hive_federate.add_argument("--json", action="store_true", help="JSON格式输出")
    p_hive_federate.set_defaults(func=handle_governance_hive_federate)

    p_hive_insights = hive_sub.add_parser("insights", help="Hive emergent insights surface")
    p_hive_insights.add_argument(
        "--action",
        choices=["detect", "recommend"],
        default="detect",
        help="Insight action",
    )
    p_hive_insights.add_argument(
        "--patterns-json",
        help="JSON list of patterns to inspect (required for --action detect)",
    )
    p_hive_insights.add_argument("--json", action="store_true", help="JSON格式输出")
    p_hive_insights.set_defaults(func=handle_governance_hive_insights)

    # bos governance audit-results
    p_audit_results = gov_sub.add_parser(
        "audit-results",
        help="编排审计结果 - 显示 orchestration/control-plane 结果投影",
    )
    p_audit_results.add_argument(
        "--task-id",
        help="仅查看指定 task_id 的审计结果",
    )
    p_audit_results.add_argument(
        "--worker-id",
        help="仅查看指定 worker_id 的审计结果",
    )
    p_audit_results.add_argument("--json", action="store_true", help="JSON格式输出")
    p_audit_results.set_defaults(func=handle_governance_audit_results)

    p_task_summary = gov_sub.add_parser(
        "task-summary",
        help="任务治理摘要 - 汇总单个 task 的治理状态分布",
    )
    p_task_summary.add_argument("--task-id", required=True, help="目标 task_id")
    p_task_summary.add_argument("--json", action="store_true", help="JSON格式输出")
    p_task_summary.set_defaults(func=handle_governance_task_summary)

    p_cockpit = gov_sub.add_parser(
        "cockpit",
        help="治理驾驶舱 - 聚焦 task 的主动作与风险信号",
    )
    p_cockpit.add_argument("--task-id", required=True, help="目标 task_id")
    p_cockpit.add_argument("--json", action="store_true", help="JSON格式输出；配合 --compact 获取轻量控制面")
    p_cockpit.add_argument(
        "--hero-only",
        action="store_true",
        help="仅显示主动作与关键风险，不渲染摘要表；适合快速决策",
    )
    p_cockpit.add_argument(
        "--compact",
        action="store_true",
        help="紧凑模式，等价于 --hero-only；终端快速决策优先用它",
    )
    p_cockpit.add_argument(
        "--copy-command",
        action="store_true",
        help="额外输出可直接复制执行的主动作命令；在 --card 下会内嵌到卡片底部",
    )
    p_cockpit.add_argument(
        "--card",
        action="store_true",
        help="使用卡片表格展示关键治理信号；适合值班终端或截图汇报",
    )
    p_cockpit.add_argument(
        "--snapshot",
        action="store_true",
        help="渲染最小 dashboard 快照；适合验证上层消费样板或做终端演示",
    )
    p_cockpit.add_argument(
        "--html",
        action="store_true",
        help="输出 HTML mock；通常与 --snapshot 一起使用，验证上层页面消费",
    )
    p_cockpit.add_argument(
        "--output",
        help="将 snapshot/html 输出写入目标文件；适合演示或分享 mock 页面",
    )
    p_cockpit.add_argument(
        "--bundle-dir",
        help="将 snapshot/html 输出写入 demo 目录，生成 task 页面和 index.html",
    )
    p_cockpit.add_argument(
        "--bundle-tasks",
        help="逗号分隔的额外 task_id 列表；配合 --bundle-dir 生成多 task demo 目录",
    )
    p_cockpit.set_defaults(func=handle_governance_cockpit)

    p_apply = gov_sub.add_parser(
        "apply-action",
        help="治理动作 - 将 freeze/downgrade/reclaim/restore 写回结果治理状态",
    )
    p_apply.add_argument("--task-id", required=True, help="目标 task_id")
    p_apply.add_argument("--worker-id", help="可选 worker_id；缺省时应用到该 task 最新结果")
    p_apply.add_argument(
        "--action",
        required=True,
        choices=["freeze", "downgrade", "reclaim", "restore"],
        help="治理动作类型",
    )
    p_apply.add_argument("--actor-id", required=True, help="执行治理动作的 actor")
    p_apply.add_argument("--reason", required=True, help="治理动作原因")
    p_apply.add_argument("--json", action="store_true", help="JSON格式输出")
    p_apply.set_defaults(func=handle_governance_apply_action)
