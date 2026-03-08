"""Phase lifecycle manager — tracks milestones and gates across project phases."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class PhaseStatus(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    IN_GATE_REVIEW = "in_gate_review"
    DONE = "done"
    ARCHIVED = "archived"


@dataclass
class Milestone:
    milestone_id: str  # e.g., "M1", "M4"
    title: str
    description: str = ""
    depends_on: list[str] = field(default_factory=list)  # milestone_ids
    acceptance_criteria: list[str] = field(default_factory=list)
    status: str = "pending"
    completed_at: float | None = None

    def complete(self) -> None:
        self.status = "done"
        self.completed_at = time.time()


@dataclass
class ProjectPhase:
    phase_id: str  # e.g., "phase-1", "phase-4"
    name: str
    milestones: list[Milestone] = field(default_factory=list)
    workstream_ids: list[str] = field(default_factory=list)
    status: PhaseStatus = PhaseStatus.PENDING
    test_baseline: int = 0
    test_final: int = 0
    started_at: float | None = None
    completed_at: float | None = None
    commit: str = ""

    def start(self, test_baseline: int = 0) -> None:
        self.status = PhaseStatus.ACTIVE
        self.started_at = time.time()
        self.test_baseline = test_baseline

    def enter_gate_review(self) -> None:
        self.status = PhaseStatus.IN_GATE_REVIEW

    def complete(self, test_final: int = 0, commit: str = "") -> None:
        self.status = PhaseStatus.DONE
        self.completed_at = time.time()
        self.test_final = test_final
        self.commit = commit

    def archive(self) -> None:
        self.status = PhaseStatus.ARCHIVED

    @property
    def tests_added(self) -> int:
        return max(0, self.test_final - self.test_baseline)

    @property
    def duration_s(self) -> float | None:
        if self.started_at and self.completed_at:
            return round(self.completed_at - self.started_at, 2)
        return None


class PhaseManager:
    """Manages the lifecycle of project phases across a full project."""

    def __init__(self, project_name: str) -> None:
        self.project_name = project_name
        self._phases: list[ProjectPhase] = []

    def add_phase(self, phase: ProjectPhase) -> None:
        self._phases.append(phase)

    def get_phase(self, phase_id: str) -> ProjectPhase | None:
        return next((p for p in self._phases if p.phase_id == phase_id), None)

    def get_active_phase(self) -> ProjectPhase | None:
        return next((p for p in self._phases if p.status == PhaseStatus.ACTIVE), None)

    def get_done_phases(self) -> list[ProjectPhase]:
        return [
            p
            for p in self._phases
            if p.status in (PhaseStatus.DONE, PhaseStatus.ARCHIVED)
        ]

    def get_next_phase(self) -> ProjectPhase | None:
        return next(
            (p for p in self._phases if p.status == PhaseStatus.PENDING), None
        )

    @property
    def total_tests_added(self) -> int:
        return sum(p.tests_added for p in self._phases)

    def build_from_history(self) -> PhaseManager:
        """Pre-populate with the actual B-OS Phase 1-6 history."""
        history = [
            ("phase-1", "Foundation (M1+M2+M3)", 4231),
            ("phase-2", "Federation (M4+M5)", 4332),
            ("phase-3", "Integration (M6+M7+M8)", 4395),
            ("phase-4", "Autonomy (M9+M10+M11)", 4506),
            ("phase-5", "Hardening (M12)", 4619),
            ("phase-6", "Completion (M13)", 4667),
        ]
        prev_count = 0
        for phase_id, name, final_count in history:
            p = ProjectPhase(phase_id=phase_id, name=name)
            p.start(test_baseline=prev_count)
            p.complete(test_final=final_count)
            p.archive()
            self.add_phase(p)
            prev_count = final_count
        return self

    def get_roadmap(self) -> list[dict[str, Any]]:
        return [
            {
                "phase_id": p.phase_id,
                "name": p.name,
                "status": p.status.value,
                "tests_added": p.tests_added,
                "duration_s": p.duration_s,
                "commit": p.commit,
            }
            for p in self._phases
        ]
