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
# Test Project Lifecycle ≡ Test
# 内涵 ≝ {Test, Project, Lifecycle}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestProjectLifecycle)}
# 功能 ⊢ {Test_Project, Project_Lifecycle, Lifecycle_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import pytest

from organs.D_Execution.organs.engine.project_lifecycle import (
    Project,
    ProjectLifecycle,
    ProjectPhase,
)


@pytest.fixture
def lc() -> ProjectLifecycle:
    return ProjectLifecycle()


class TestCreateProject:
    def test_create_returns_project(self, lc: ProjectLifecycle) -> None:
        proj = lc.create_project("Alpha", owner="alice")
        assert isinstance(proj, Project)
        assert proj.name == "Alpha"
        assert proj.owner == "alice"
        assert proj.phase == ProjectPhase.INCEPTION

    def test_create_assigns_unique_ids(self, lc: ProjectLifecycle) -> None:
        p1 = lc.create_project("A")
        p2 = lc.create_project("B")
        assert p1.project_id != p2.project_id

    def test_create_sets_created_at(self, lc: ProjectLifecycle) -> None:
        proj = lc.create_project("X")
        assert proj.created_at > 0


class TestAdvancePhase:
    def test_advance_through_all_phases(self, lc: ProjectLifecycle) -> None:
        proj = lc.create_project("P")
        expected = [
            ProjectPhase.PLANNING,
            ProjectPhase.EXECUTION,
            ProjectPhase.MONITORING,
            ProjectPhase.CLOSURE,
            ProjectPhase.ARCHIVED,
        ]
        for phase in expected:
            result = lc.advance_phase(proj.project_id)
            assert result == phase

    def test_advance_past_archived_raises(self, lc: ProjectLifecycle) -> None:
        proj = lc.create_project("P")
        for _ in range(5):
            lc.advance_phase(proj.project_id)
        with pytest.raises(ValueError):
            lc.advance_phase(proj.project_id)


class TestMilestones:
    def test_add_and_complete_milestone(self, lc: ProjectLifecycle) -> None:
        proj = lc.create_project("M")
        lc.add_milestone(proj.project_id, "MVP")
        assert "MVP" in proj.milestones
        lc.complete_milestone(proj.project_id, "MVP")

    def test_complete_unknown_milestone_raises(self, lc: ProjectLifecycle) -> None:
        proj = lc.create_project("M")
        with pytest.raises(ValueError):
            lc.complete_milestone(proj.project_id, "ghost")

    def test_duplicate_milestone_not_added(self, lc: ProjectLifecycle) -> None:
        proj = lc.create_project("M")
        lc.add_milestone(proj.project_id, "MVP")
        lc.add_milestone(proj.project_id, "MVP")
        assert proj.milestones.count("MVP") == 1


class TestGetProject:
    def test_get_existing(self, lc: ProjectLifecycle) -> None:
        proj = lc.create_project("G")
        assert lc.get_project(proj.project_id) is proj

    def test_get_missing_returns_none(self, lc: ProjectLifecycle) -> None:
        assert lc.get_project("nope") is None


class TestListAndArchive:
    def test_list_all(self, lc: ProjectLifecycle) -> None:
        lc.create_project("A")
        lc.create_project("B")
        assert len(lc.list_projects()) == 2

    def test_list_by_phase(self, lc: ProjectLifecycle) -> None:
        p = lc.create_project("A")
        lc.create_project("B")
        lc.advance_phase(p.project_id)
        assert len(lc.list_projects(ProjectPhase.PLANNING)) == 1

    def test_archive(self, lc: ProjectLifecycle) -> None:
        proj = lc.create_project("A")
        lc.archive(proj.project_id)
        assert proj.phase == ProjectPhase.ARCHIVED


class TestProjectHealth:
    def test_health_no_milestones(self, lc: ProjectLifecycle) -> None:
        proj = lc.create_project("H")
        health = lc.get_project_health(proj.project_id)
        assert health["milestone_completion_pct"] == 0.0
        assert health["phase_progress_pct"] == 0.0

    def test_health_partial(self, lc: ProjectLifecycle) -> None:
        proj = lc.create_project("H")
        lc.add_milestone(proj.project_id, "A")
        lc.add_milestone(proj.project_id, "B")
        lc.complete_milestone(proj.project_id, "A")
        lc.advance_phase(proj.project_id)
        health = lc.get_project_health(proj.project_id)
        assert health["milestone_completion_pct"] == 50.0
        assert health["phase_progress_pct"] == 20.0

    def test_get_phase(self, lc: ProjectLifecycle) -> None:
        proj = lc.create_project("P")
        assert lc.get_phase(proj.project_id) == ProjectPhase.INCEPTION
