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
# Project Lifecycle ≡ Module
# 内涵 ≝ {Project, Lifecycle}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ProjectLifecycle)}
# 功能 ⊢ {Project_Lifecycle, Init_Project, Validate_Lifecycle}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:
        metadata_path = ""

        def __init__(self) -> None: pass

        def get_status(self) -> dict[str, str]: return {"status": "active"}

        def health_check(self) -> bool: return True


class ProjectPhase(Enum):
    INCEPTION = "inception"
    PLANNING = "planning"
    EXECUTION = "execution"
    MONITORING = "monitoring"
    CLOSURE = "closure"
    ARCHIVED = "archived"


_PHASE_ORDER = list(ProjectPhase)


@dataclass
class Project:
    project_id: str
    name: str
    phase: ProjectPhase = ProjectPhase.INCEPTION
    owner: str = ""
    created_at: float = 0.0
    milestones: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


class ProjectLifecycle(BaseMembrane):

    def __init__(self) -> None:
        super().__init__()
        self._projects: dict[str, Project] = {}
        self._completed_milestones: dict[str, set[str]] = {}

    def create_project(self, name: str, owner: str = "") -> Project:
        pid = uuid.uuid4().hex[:12]
        proj = Project(
            project_id=pid,
            name=name,
            owner=owner,
            created_at=time.time(),
        )
        self._projects[pid] = proj
        self._completed_milestones[pid] = set()
        return proj

    def advance_phase(self, project_id: str) -> ProjectPhase:
        proj = self._require(project_id)
        idx = _PHASE_ORDER.index(proj.phase)
        if idx >= len(_PHASE_ORDER) - 1:
            raise ValueError(f"Project {project_id} is already in final phase")
        proj.phase = _PHASE_ORDER[idx + 1]
        return proj.phase

    def add_milestone(self, project_id: str, milestone: str) -> None:
        proj = self._require(project_id)
        if milestone not in proj.milestones:
            proj.milestones.append(milestone)

    def complete_milestone(self, project_id: str, milestone: str) -> None:
        proj = self._require(project_id)
        if milestone not in proj.milestones:
            raise ValueError(f"Milestone '{milestone}' not found")
        self._completed_milestones[project_id].add(milestone)

    def get_project(self, project_id: str) -> Project | None:
        return self._projects.get(project_id)

    def get_phase(self, project_id: str) -> ProjectPhase:
        return self._require(project_id).phase

    def list_projects(self, phase: ProjectPhase | None = None) -> list[Project]:
        if phase is None:
            return list(self._projects.values())
        return [p for p in self._projects.values() if p.phase == phase]

    def archive(self, project_id: str) -> None:
        proj = self._require(project_id)
        proj.phase = ProjectPhase.ARCHIVED

    def get_project_health(self, project_id: str) -> dict:
        proj = self._require(project_id)
        total = len(proj.milestones)
        done = len(self._completed_milestones.get(project_id, set()))
        milestone_pct = (done / total * 100) if total else 0.0
        phase_idx = _PHASE_ORDER.index(proj.phase)
        phase_pct = phase_idx / (len(_PHASE_ORDER) - 1) * 100
        return {
            "project_id": project_id,
            "milestone_completion_pct": milestone_pct,
            "phase_progress_pct": phase_pct,
            "milestones_total": total,
            "milestones_done": done,
            "current_phase": proj.phase.value,
        }

    def _require(self, project_id: str) -> Project:
        proj = self._projects.get(project_id)
        if proj is None:
            raise KeyError(f"Project {project_id} not found")
        return proj
