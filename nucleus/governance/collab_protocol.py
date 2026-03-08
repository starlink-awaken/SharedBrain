"""Collaboration protocol standards for B-OS — RFC/ADR/Sprint/GateReview/Retro.

These are the machine-readable versions of the collaboration practices
used across B-OS Phases 1-6.
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# CollabProtocol ≡ Module
# 内涵 ≝ {GateReviewProtocol, RetrospectiveProtocol, ADRRecord,
#          CollabArtifact, CollabProtocolRegistry}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, CollabProtocol)}
# 功能 ⊢ {Gate_Review, Retrospective, ADR, Artifact_Registry}
# =============================================================================
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ProtocolType(str, Enum):
    RFC = "rfc"  # Request for Comments
    ADR = "adr"  # Architecture Decision Record
    SPRINT_REVIEW = "sprint_review"
    GATE_REVIEW = "gate_review"  # Phase gate: test count + ruff + quality
    RETROSPECTIVE = "retrospective"
    STANDUP = "standup"  # Daily/async standup
    INCIDENT = "incident"  # Incident review
    OKR = "okr"  # Objectives & Key Results


@dataclass
class CollabArtifact:
    """A formal collaboration artifact (RFC, ADR, retro doc, etc.)."""

    artifact_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    protocol_type: ProtocolType = ProtocolType.RFC
    title: str = ""
    author: str = ""
    status: str = "draft"  # draft | in_review | accepted | rejected | superseded
    created_at: float = field(default_factory=time.time)
    content: dict[str, Any] = field(default_factory=dict)

    def accept(self) -> None:
        self.status = "accepted"

    def reject(self, reason: str = "") -> None:
        self.status = "rejected"
        if reason:
            self.content["rejection_reason"] = reason


@dataclass
class GateReviewProtocol:
    """Standardized Gate Review checklist (B-OS Phase gate format)."""

    phase_name: str
    test_count: int = 0
    test_baseline: int = 0
    ruff_errors: int = 0
    new_commits: list[str] = field(default_factory=list)
    checklist: dict[str, bool] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    reviewer: str = "@Guardian"
    reviewed_at: float = field(default_factory=time.time)

    def _default_checklist(self) -> dict[str, bool]:
        return {
            "tests_increase": self.test_count > self.test_baseline,
            "ruff_clean": self.ruff_errors == 0,
            "no_new_failures": True,  # must be set by caller
            "commits_present": len(self.new_commits) > 0,
            "docs_updated": False,  # must be verified
        }

    def evaluate(self) -> bool:
        if not self.checklist:
            self.checklist = self._default_checklist()
        return all(self.checklist.values())

    @property
    def tests_delta(self) -> int:
        return self.test_count - self.test_baseline

    def format_report(self) -> str:
        passed = self.evaluate()
        status = "✅ GATE PASSED" if passed else "❌ GATE FAILED"
        lines = [
            f"=== Gate Review: {self.phase_name} ===",
            f"Status: {status}",
            f"Tests: {self.test_baseline} → {self.test_count} (+{self.tests_delta})",
            f"Ruff errors: {self.ruff_errors}",
            "",
            "Checklist:",
        ]
        for item, ok in self.checklist.items():
            icon = "✅" if ok else "❌"
            lines.append(f"  {icon} {item}")
        if self.notes:
            lines.append("\nNotes:")
            for note in self.notes:
                lines.append(f"  - {note}")
        return "\n".join(lines)


@dataclass
class RetrospectiveProtocol:
    """Standardized Retrospective (Phase retro format)."""

    phase_name: str
    author: str = "@Forge"
    what_went_well: list[str] = field(default_factory=list)
    what_to_improve: list[str] = field(default_factory=list)
    principles_extracted: list[str] = field(default_factory=list)
    tech_debt_opened: list[str] = field(default_factory=list)
    tech_debt_closed: list[str] = field(default_factory=list)
    action_items: list[dict[str, str]] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)

    def add_principle(self, principle_id: str, description: str) -> None:
        self.principles_extracted.append(f"{principle_id}: {description}")

    def add_action(self, description: str, owner: str, due: str = "") -> None:
        self.action_items.append({"description": description, "owner": owner, "due": due})

    def format_markdown(self) -> str:
        lines = [
            f"# {self.phase_name} — Retrospective",
            f"> Author: {self.author} | {time.strftime('%Y-%m-%d', time.gmtime(self.created_at))}",
            "",
            "## 进展良好 ✅",
        ]
        for item in self.what_went_well:
            lines.append(f"- {item}")
        lines += ["", "## 待改进 ⚠️"]
        for item in self.what_to_improve:
            lines.append(f"- {item}")
        if self.principles_extracted:
            lines += ["", "## 提炼原则 📚"]
            for p in self.principles_extracted:
                lines.append(f"- {p}")
        if self.tech_debt_closed:
            lines += ["", "## 技术债务关闭 ✅"]
            for td in self.tech_debt_closed:
                lines.append(f"- {td}")
        if self.tech_debt_opened:
            lines += ["", "## 技术债务新增 ⚠️"]
            for td in self.tech_debt_opened:
                lines.append(f"- {td}")
        if self.action_items:
            lines += ["", "## 行动项 →"]
            for ai in self.action_items:
                due_str = f" (due: {ai['due']})" if ai["due"] else ""
                lines.append(f"- [{ai['owner']}] {ai['description']}{due_str}")
        return "\n".join(lines)


@dataclass
class ADRRecord:
    """Architecture Decision Record."""

    adr_id: str  # e.g., "ADR-016"
    title: str
    status: str = "proposed"  # proposed | accepted | deprecated | superseded
    context: str = ""
    decision: str = ""
    consequences: list[str] = field(default_factory=list)
    alternatives: list[str] = field(default_factory=list)
    author: str = ""
    created_at: float = field(default_factory=time.time)

    def accept(self, rationale: str = "") -> None:
        self.status = "accepted"
        if rationale:
            self.consequences.append(f"Accepted: {rationale}")

    def format_markdown(self) -> str:
        return "\n".join(
            [
                f"# {self.adr_id}: {self.title}",
                f"Status: {self.status}",
                f"Author: {self.author}",
                "",
                "## Context",
                self.context,
                "",
                "## Decision",
                self.decision,
                "",
                "## Consequences",
                *[f"- {c}" for c in self.consequences],
            ]
        )


class CollabProtocolRegistry:
    """Registry for collaboration artifacts and templates."""

    def __init__(self) -> None:
        self._artifacts: list[CollabArtifact] = []
        self._adrs: list[ADRRecord] = []

    def create_gate_review(self, phase_name: str, **kwargs: Any) -> GateReviewProtocol:
        return GateReviewProtocol(phase_name=phase_name, **kwargs)

    def create_retrospective(self, phase_name: str, **kwargs: Any) -> RetrospectiveProtocol:
        return RetrospectiveProtocol(phase_name=phase_name, **kwargs)

    def create_adr(self, adr_id: str, title: str, **kwargs: Any) -> ADRRecord:
        adr = ADRRecord(adr_id=adr_id, title=title, **kwargs)
        self._adrs.append(adr)
        return adr

    def get_adr(self, adr_id: str) -> ADRRecord | None:
        return next((a for a in self._adrs if a.adr_id == adr_id), None)

    def list_adrs(self, status: str | None = None) -> list[ADRRecord]:
        if status:
            return [a for a in self._adrs if a.status == status]
        return list(self._adrs)

    def register_artifact(self, artifact: CollabArtifact) -> None:
        self._artifacts.append(artifact)
