"""Phase Plan generator and model for B-OS cycle execution."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class WorkstreamStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    BLOCKED = "blocked"
    FAILED = "failed"


class PhaseStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    GATE_REVIEW = "gate_review"
    DONE = "done"
    ARCHIVED = "archived"


@dataclass
class GateCriteria:
    """Quantitative criteria for phase gate review."""

    min_tests_passed: int = 0
    max_tests_failed: int = 0
    ruff_errors: int = 0
    min_test_delta: int = 0  # min new tests this phase
    required_files: list[str] = field(default_factory=list)
    custom_checks: list[str] = field(default_factory=list)


@dataclass
class WorkstreamSpec:
    """Specification for a single workstream (maps to one Agent task)."""

    id: str  # e.g. "WS-A"
    title: str
    description: str
    assignee: str = ""  # role name or agent type
    deliverables: list[str] = field(default_factory=list)
    acceptance_criteria: list[str] = field(default_factory=list)
    depends_on: list[str] = field(default_factory=list)
    status: WorkstreamStatus = WorkstreamStatus.PENDING
    commit_sha: str = ""
    test_count: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_markdown_row(self) -> str:
        status_icon = {
            "pending": "⏳",
            "in_progress": "🔄",
            "done": "✅",
            "blocked": "🔴",
            "failed": "❌",
        }
        icon = status_icon.get(self.status.value, "?")
        return f"| {self.id} | {self.title} | {self.assignee} | {icon} {self.status.value} | {self.test_count} |"


@dataclass
class PhasePlan:
    """A complete phase execution plan — the single source of truth for one cycle."""

    phase_number: int
    title: str
    milestones: list[str]
    purpose: str
    workstreams: list[WorkstreamSpec] = field(default_factory=list)
    gate_criteria: GateCriteria = field(default_factory=GateCriteria)
    status: PhaseStatus = PhaseStatus.DRAFT
    baseline_tests: int = 0
    final_tests: int = 0
    created_at: float = field(default_factory=time.time)
    completed_at: float | None = None
    principles_extracted: list[str] = field(default_factory=list)
    retrospective: str = ""

    def parallel_workstreams(self) -> list[WorkstreamSpec]:
        """Return workstreams with no unfulfilled dependencies."""
        done_ids = {ws.id for ws in self.workstreams if ws.status == WorkstreamStatus.DONE}
        return [
            ws
            for ws in self.workstreams
            if ws.status == WorkstreamStatus.PENDING
            and all(dep in done_ids for dep in ws.depends_on)
        ]

    def is_gate_ready(self) -> bool:
        return all(ws.status == WorkstreamStatus.DONE for ws in self.workstreams)

    def test_delta(self) -> int:
        return self.final_tests - self.baseline_tests

    def to_markdown(self) -> str:
        lines = [
            f"# Phase {self.phase_number}: {self.title}",
            f"> Milestones: {', '.join(self.milestones)}",
            f"> Status: {self.status.value}",
            f"> Baseline tests: {self.baseline_tests} | Final: {self.final_tests} (+{self.test_delta()})",
            "",
            "## Workstreams",
            "| ID | Title | Assignee | Status | Tests |",
            "|----|-------|----------|--------|-------|",
        ]
        for ws in self.workstreams:
            lines.append(ws.to_markdown_row())
        lines += [
            "",
            "## Gate Criteria",
            f"- Min tests passed: {self.gate_criteria.min_tests_passed}",
            f"- Max ruff errors: {self.gate_criteria.ruff_errors}",
            f"- Min test delta: {self.gate_criteria.min_test_delta}",
            "",
        ]
        if self.retrospective:
            lines += ["## Retrospective", self.retrospective, ""]
        if self.principles_extracted:
            lines += [
                "## Principles Extracted",
                *[f"- {p}" for p in self.principles_extracted],
            ]
        return "\n".join(lines)

    def save(self, base_dir: str | Path = "docs/exec-plans/active") -> Path:
        path = (
            Path(base_dir)
            / f"Phase-{self.phase_number}-{self.title.replace(' ', '-')}.md"
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_markdown(), encoding="utf-8")
        return path
