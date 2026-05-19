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
# Test M10 Governance Cycle ≡ Test
# 内涵 ≝ {Test, M10, Governance, Cycle}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10GovernanceCycle)}
# 功能 ⊢ {Test_M10, M10_Governance, Governance_Init}
# =============================================================================

"""Unit tests for D-Governance CycleRunner.

Covers plan creation, workstream management, gate review, archiving.
"""


from pathlib import Path

import pytest

from organs.D_Governance.organs.cycle_runner import (
    CycleRunner,
    GateReviewResult,
    get_cycle_runner,
)
from organs.D_Governance.organs.phase_manager import (
    WorkstreamSpec,
    WorkstreamStatus,
)


class TestCycleRunnerInit:
    def test_default_init(self) -> None:
        runner = CycleRunner()
        assert runner.base_dir == Path(".")

    def test_custom_base_dir(self, tmp_path: Path) -> None:
        runner = CycleRunner(base_dir=tmp_path)
        assert runner.base_dir == tmp_path

    def test_custom_test_command(self) -> None:
        runner = CycleRunner(test_command=["pytest", "-x"])
        assert runner.test_command == ["pytest", "-x"]


class TestCycleRunnerPlan:
    def test_create_plan_returns_phase_plan(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(
            phase=7,
            title="D-Governance Coverage",
            milestones=["M14", "M15"],
        )
        assert plan.phase_number == 7
        assert plan.title == "D-Governance Coverage"

    def test_create_plan_stored(self) -> None:
        runner = CycleRunner()
        runner.create_plan(phase=8, title="Test Plan", milestones=["M16"])
        assert runner.get_plan(8) is not None

    def test_get_plan_nonexistent_returns_none(self) -> None:
        runner = CycleRunner()
        assert runner.get_plan(999) is None

    def test_add_workstream(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(phase=7, title="WS Test", milestones=["M14"])
        ws = WorkstreamSpec(id="ws-gov-1", title="Governance tests", description="Add tests")
        runner.add_workstream(plan, ws)
        assert len(plan.workstreams) == 1

    def test_mark_workstream_done(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(phase=7, title="WS Test", milestones=["M14"])
        ws = WorkstreamSpec(id="ws-gov-1", title="Governance tests", description="Add tests")
        runner.add_workstream(plan, ws)
        runner.mark_workstream_done(plan, "ws-gov-1", commit_sha="abc123", test_count=25)
        updated = next(w for w in plan.workstreams if w.id == "ws-gov-1")
        assert updated.status == WorkstreamStatus.DONE
        assert updated.test_count == 25

    def test_mark_nonexistent_workstream_raises(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(phase=7, title="Test", milestones=[])
        with pytest.raises(KeyError):
            runner.mark_workstream_done(plan, "nonexistent")

    def test_extract_principles(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(phase=7, title="T", milestones=[])
        runner.extract_principles(plan, ["Always write tests first"])
        assert len(plan.principles_extracted) == 1

    def test_write_retrospective(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(phase=7, title="T", milestones=[])
        runner.write_retrospective(plan, "Phase went well.")
        assert plan.retrospective == "Phase went well."


class TestGateReviewResult:
    def test_summary_passed(self) -> None:
        result = GateReviewResult(
            phase_number=7,
            passed=True,
            tests_passed=100,
            tests_failed=0,
            ruff_errors=0,
            test_delta=25,
        )
        summary = result.summary()
        assert "PASSED" in summary
        assert "7" in summary

    def test_summary_failed(self) -> None:
        result = GateReviewResult(
            phase_number=7,
            passed=False,
            tests_passed=50,
            tests_failed=3,
            ruff_errors=5,
            test_delta=-2,
        )
        assert "FAILED" in result.summary()


class TestGetCycleRunner:
    def test_singleton_behavior(self) -> None:
        r1 = get_cycle_runner()
        r2 = get_cycle_runner()
        assert r1 is r2
