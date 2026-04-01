# ---
# domain: D-Governance
# layer: test
# status: active
# ---
"""Tests for CompetencyTracker — skill assessment and gap analysis."""
from __future__ import annotations

import importlib.util
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location("tests_unit_organs_bootstrap", bootstrap_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

try:
    from organs.D_Governance.organs.competency_tracker import (
        CompetencyLevel,
        CompetencyRecord,  # noqa: F401
        CompetencyTracker,
    )

    _HAS_MODULE = True
except ImportError:
    _HAS_MODULE = False

pytestmark = pytest.mark.skipif(not _HAS_MODULE, reason="competency_tracker not importable")


@pytest.fixture
def tracker() -> CompetencyTracker:
    return CompetencyTracker()


class TestAssess:
    def test_initial_assessment(self, tracker: CompetencyTracker) -> None:
        tracker.assess("agent-1", "python", CompetencyLevel.ADVANCED, ["pr-review"])
        rec = tracker.get_competency("agent-1", "python")
        assert rec is not None
        assert rec.level == CompetencyLevel.ADVANCED
        assert "pr-review" in rec.evidence

    def test_update_level(self, tracker: CompetencyTracker) -> None:
        tracker.assess("agent-1", "python", CompetencyLevel.BEGINNER)
        tracker.assess("agent-1", "python", CompetencyLevel.EXPERT, ["cert"])
        rec = tracker.get_competency("agent-1", "python")
        assert rec is not None
        assert rec.level == CompetencyLevel.EXPERT
        assert "cert" in rec.evidence

    def test_assess_no_evidence(self, tracker: CompetencyTracker) -> None:
        tracker.assess("agent-1", "go", CompetencyLevel.NOVICE)
        rec = tracker.get_competency("agent-1", "go")
        assert rec is not None
        assert rec.evidence == []


class TestGetCompetency:
    def test_returns_none_for_unknown(self, tracker: CompetencyTracker) -> None:
        assert tracker.get_competency("x", "y") is None


class TestGetProfile:
    def test_returns_all_skills(self, tracker: CompetencyTracker) -> None:
        tracker.assess("agent-1", "python", CompetencyLevel.ADVANCED)
        tracker.assess("agent-1", "rust", CompetencyLevel.BEGINNER)
        profile = tracker.get_profile("agent-1")
        assert len(profile) == 2
        skills = {r.skill for r in profile}
        assert skills == {"python", "rust"}

    def test_empty_profile(self, tracker: CompetencyTracker) -> None:
        assert tracker.get_profile("nobody") == []


class TestFindExperts:
    def test_finds_advanced_and_expert(self, tracker: CompetencyTracker) -> None:
        tracker.assess("a1", "python", CompetencyLevel.EXPERT)
        tracker.assess("a2", "python", CompetencyLevel.ADVANCED)
        tracker.assess("a3", "python", CompetencyLevel.BEGINNER)
        experts = tracker.find_experts("python")
        assert sorted(experts) == ["a1", "a2"]

    def test_custom_min_level(self, tracker: CompetencyTracker) -> None:
        tracker.assess("a1", "python", CompetencyLevel.INTERMEDIATE)
        experts = tracker.find_experts("python", min_level=CompetencyLevel.INTERMEDIATE)
        assert experts == ["a1"]


class TestSkillGap:
    def test_identifies_gaps(self, tracker: CompetencyTracker) -> None:
        tracker.assess("a1", "python", CompetencyLevel.BEGINNER)
        required = {
            "python": CompetencyLevel.ADVANCED,
            "rust": CompetencyLevel.INTERMEDIATE,
        }
        gaps = tracker.get_skill_gap("a1", required)
        assert "python" in gaps
        assert "rust" in gaps
        assert gaps["python"] == (CompetencyLevel.BEGINNER, CompetencyLevel.ADVANCED)
        assert gaps["rust"][0] is None

    def test_no_gaps_when_met(self, tracker: CompetencyTracker) -> None:
        tracker.assess("a1", "python", CompetencyLevel.EXPERT)
        gaps = tracker.get_skill_gap("a1", {"python": CompetencyLevel.ADVANCED})
        assert gaps == {}


class TestSuggestTraining:
    def test_suggests_low_skills(self, tracker: CompetencyTracker) -> None:
        tracker.assess("a1", "python", CompetencyLevel.NOVICE)
        tracker.assess("a1", "go", CompetencyLevel.BEGINNER)
        tracker.assess("a1", "rust", CompetencyLevel.ADVANCED)
        suggestions = tracker.suggest_training("a1")
        assert sorted(suggestions) == ["go", "python"]


class TestTeamCoverage:
    def test_coverage_report(self, tracker: CompetencyTracker) -> None:
        tracker.assess("a1", "python", CompetencyLevel.EXPERT)
        tracker.assess("a2", "rust", CompetencyLevel.BEGINNER)
        coverage = tracker.get_team_coverage(["python", "rust", "go"])
        assert coverage["python"]["covered"] is True
        assert coverage["rust"]["covered"] is False  # BEGINNER < ADVANCED
        assert coverage["go"]["covered"] is False


class TestCompetencyLevel:
    def test_ordering(self) -> None:
        assert CompetencyLevel.NOVICE < CompetencyLevel.EXPERT
        assert CompetencyLevel.INTERMEDIATE < CompetencyLevel.ADVANCED

    def test_values(self) -> None:
        assert CompetencyLevel.NOVICE == 1
        assert CompetencyLevel.EXPERT == 5
