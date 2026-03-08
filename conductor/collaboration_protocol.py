"""Collaboration Protocols for B-OS committee-driven development.

Encodes the standardized patterns we use across phases:
- PhaseHandoffProtocol: formalized state transfer between phases
- GateReviewProtocol: checklist + criteria for phase exit
- RetrospectiveProtocol: structured 4-section retro template
- WorkstreamHandshakeProtocol: agent ↔ coordinator contract
- PrincipleExtractionProtocol: retro → AGENTS.md pipeline
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class ProtocolStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    PASSED = "passed"
    FAILED = "failed"
    WAIVED = "waived"


@dataclass
class ChecklistItem:
    description: str
    required: bool = True
    passed: bool | None = None  # None = not yet checked
    notes: str = ""

    def check(self, result: bool, notes: str = "") -> None:
        self.passed = result
        self.notes = notes

    def status_icon(self) -> str:
        if self.passed is None:
            return "⬜"
        return "✅" if self.passed else ("❌" if self.required else "⚠️")


@dataclass
class PhaseHandoffProtocol:
    """Formalized state package passed from one phase to the next."""

    from_phase: int
    to_phase: int
    handoff_items: list[str] = field(default_factory=list)   # deliverables confirmed
    open_risks: list[str] = field(default_factory=list)      # known risks for next phase
    test_baseline: int = 0                                    # test count at handoff
    commit_sha: str = ""
    accepted: bool = False
    accepted_by: str = ""
    timestamp: float = field(default_factory=time.time)

    def accept(self, role: str) -> None:
        self.accepted = True
        self.accepted_by = role
        self.timestamp = time.time()

    def to_markdown(self) -> str:
        status = "✅ ACCEPTED" if self.accepted else "⏳ PENDING"
        lines = [
            f"# Phase {self.from_phase} → Phase {self.to_phase} Handoff {status}",
            f"Commit: `{self.commit_sha or 'pending'}`",
            f"Test baseline: {self.test_baseline}",
            "",
            "## Confirmed Deliverables",
            *[f"- ✅ {item}" for item in self.handoff_items],
            "",
            "## Open Risks for Next Phase",
            *[f"- ⚠️ {risk}" for risk in self.open_risks],
        ]
        if self.accepted:
            lines += ["", f"**Accepted by:** {self.accepted_by}"]
        return "\n".join(lines)


@dataclass
class GateReviewProtocol:
    """Checklist-based phase gate review."""

    phase_number: int
    checklist: list[ChecklistItem] = field(default_factory=list)
    status: ProtocolStatus = ProtocolStatus.PENDING
    reviewer: str = ""
    reviewed_at: float | None = None

    @classmethod
    def standard(cls, phase_number: int) -> GateReviewProtocol:
        return cls(
            phase_number=phase_number,
            checklist=[
                ChecklistItem("All workstreams status = DONE", required=True),
                ChecklistItem("Test suite: 0 failures", required=True),
                ChecklistItem("Ruff: 0 errors", required=True),
                ChecklistItem("New tests added (delta > 0)", required=True),
                ChecklistItem("Deliverable files created/modified", required=True),
                ChecklistItem("No secrets committed", required=True),
                ChecklistItem("Retrospective written", required=False),
                ChecklistItem("Principles extracted to AGENTS.md", required=False),
            ],
        )

    def run_checks(self, results: dict[str, bool]) -> None:
        for item in self.checklist:
            key = item.description
            if key in results:
                item.check(results[key])

    def is_passing(self) -> bool:
        return all(
            item.passed is True
            for item in self.checklist
            if item.required and item.passed is not None
        )

    def unchecked_required(self) -> list[ChecklistItem]:
        return [i for i in self.checklist if i.required and i.passed is None]

    def to_markdown(self) -> str:
        lines = [f"# Gate Review — Phase {self.phase_number}", ""]
        for item in self.checklist:
            req_label = "[required]" if item.required else "[optional]"
            lines.append(f"{item.status_icon()} {req_label} {item.description}")
            if item.notes:
                lines.append(f"   → {item.notes}")
        lines += [
            "",
            f"**Status:** {'✅ PASSED' if self.is_passing() else '❌ NOT PASSED'}",
        ]
        if self.reviewer:
            lines.append(f"**Reviewer:** {self.reviewer}")
        return "\n".join(lines)


@dataclass
class RetrospectiveProtocol:
    """Structured 4-section retrospective (What Went Well / Poorly / Surprising / Principles)."""

    phase_number: int
    went_well: list[str] = field(default_factory=list)
    went_poorly: list[str] = field(default_factory=list)
    surprising: list[str] = field(default_factory=list)
    principles: list[str] = field(default_factory=list)
    facilitator: str = ""
    timestamp: float = field(default_factory=time.time)

    def is_complete(self) -> bool:
        return bool(self.went_well and self.went_poorly and self.principles)

    def to_markdown(self) -> str:
        lines = [
            f"# Phase {self.phase_number} Retrospective",
            f"_Facilitated by: {self.facilitator or 'unknown'}_",
            "",
            "## ✅ What Went Well",
            *[f"- {item}" for item in self.went_well],
            "",
            "## ❌ What Went Poorly",
            *[f"- {item}" for item in self.went_poorly],
            "",
            "## 🤔 What Was Surprising",
            *[f"- {item}" for item in self.surprising],
            "",
            "## 📖 Principles Extracted",
            *[f"- {p}" for p in self.principles],
        ]
        return "\n".join(lines)

    def save(self, base_dir: str | Path = "docs/exec-plans/retros") -> Path:
        path = Path(base_dir) / f"Phase-{self.phase_number}-retro.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_markdown(), encoding="utf-8")
        return path


@dataclass
class WorkstreamHandshakeProtocol:
    """Agent ↔ coordinator contract for workstream execution."""

    ws_id: str
    title: str
    assignee: str
    deliverables: list[str] = field(default_factory=list)
    acceptance_criteria: list[str] = field(default_factory=list)
    sla_seconds: int = 3600
    started_at: float | None = None
    completed_at: float | None = None
    result_sha: str = ""

    def start(self) -> None:
        self.started_at = time.time()

    def complete(self, result_sha: str = "") -> None:
        self.completed_at = time.time()
        self.result_sha = result_sha

    def elapsed_s(self) -> float | None:
        if self.started_at and self.completed_at:
            return self.completed_at - self.started_at
        return None

    def within_sla(self) -> bool:
        e = self.elapsed_s()
        return e is not None and e <= self.sla_seconds

    def to_brief(self) -> str:
        elapsed = self.elapsed_s()
        e_str = f"{elapsed:.0f}s" if elapsed else "running"
        return f"[{self.ws_id}] {self.title} → {self.assignee} ({e_str})"


@dataclass
class PrincipleExtractionProtocol:
    """Pipeline: retrospective principles → AGENTS.md update."""

    source_retro: RetrospectiveProtocol
    target_file: str = "AGENTS.md"
    section_header: str = "## Extracted Principles"
    principles_added: list[str] = field(default_factory=list)
    applied: bool = False

    def apply(self, base_dir: str | Path = ".") -> Path:
        """Append new principles to the target file."""
        path = Path(base_dir) / self.target_file
        if not path.exists():
            path.write_text(
                f"# Agent Guidelines\n\n{self.section_header}\n",
                encoding="utf-8",
            )

        content = path.read_text(encoding="utf-8")
        new_principles = [p for p in self.source_retro.principles if p not in content]

        if not new_principles:
            self.applied = True
            return path

        addition = f"\n### Phase {self.source_retro.phase_number} Principles\n"
        addition += "\n".join(f"- {p}" for p in new_principles) + "\n"

        if self.section_header in content:
            content = content.replace(self.section_header, self.section_header + addition)
        else:
            content += f"\n{self.section_header}{addition}"

        path.write_text(content, encoding="utf-8")
        self.principles_added = new_principles
        self.applied = True
        return path
