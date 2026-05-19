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
# Test M10 Governance Workflow ≡ Test
# 内涵 ≝ {Test, M10, Governance, Workflow}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10GovernanceWorkflow)}
# 功能 ⊢ {Test_M10, M10_Governance, Governance_Init}
# =============================================================================

"""Unit tests for D-Governance WorkflowEngine and PhaseManager.

Covers WorkflowEngine phases, GateReview, Retrospective, PhaseManager lifecycle.
"""


from organs.D_Governance.organs.phase_manager import (
    PhaseManager,
    ProjectPhase,
)
from organs.D_Governance.organs.workflow_engine import (
    GateReview,
    WorkflowEngine,
    WorkflowPhase,
)

# ── WorkflowEngine ───────────────────────────────────────────────


class TestWorkflowEngine:
    def test_init(self) -> None:
        eng = WorkflowEngine("Test Workflow")
        assert eng.name == "Test Workflow"
        assert eng.workflow_id

    def test_phase_context_manager(self) -> None:
        eng = WorkflowEngine("WF")
        with eng.phase(WorkflowPhase.OBSERVE) as ctx:
            ctx.record("key", "value")
        assert eng.get_phase(WorkflowPhase.OBSERVE) is not None

    def test_phase_records_data(self) -> None:
        eng = WorkflowEngine("WF")
        with eng.phase(WorkflowPhase.THINK) as ctx:
            ctx.record("insight", "scale matters")
        phase = eng.get_phase(WorkflowPhase.THINK)
        assert phase.data["insight"] == "scale matters"

    def test_phase_adds_workstream(self) -> None:
        eng = WorkflowEngine("WF")
        with eng.phase(WorkflowPhase.PLAN) as ctx:
            ctx.add_workstream("ws-1", "Auth Layer", owner="@Prime")
        assert eng.get_workstream("ws-1") is not None

    def test_completed_phases_list(self) -> None:
        eng = WorkflowEngine("WF")
        with eng.phase(WorkflowPhase.OBSERVE):
            pass
        with eng.phase(WorkflowPhase.PLAN):
            pass
        assert WorkflowPhase.OBSERVE in eng.completed_phases
        assert WorkflowPhase.PLAN in eng.completed_phases

    def test_get_summary(self) -> None:
        eng = WorkflowEngine("WF")
        summary = eng.get_summary()
        assert summary["name"] == "WF"
        assert "phases_completed" in summary

    def test_total_tests_added(self) -> None:
        eng = WorkflowEngine("WF")
        with eng.phase(WorkflowPhase.EXECUTE) as ctx:
            ws = ctx.add_workstream("ws-2", "Tests")
            ws.complete(tests_added=15)
        assert eng.total_tests_added == 15

    def test_format_report(self) -> None:
        eng = WorkflowEngine("WF")
        report = eng.format_report()
        assert "WF" in report


# ── GateReview ───────────────────────────────────────────────────


class TestGateReview:
    def test_check_gate_passes(self) -> None:
        gate = GateReview(phase_name="phase-7", test_count=50, test_baseline=30, ruff_errors=0)
        result = gate.check_gate(min_tests_added=10, max_ruff_errors=0)
        assert result is True
        assert gate.passed is True

    def test_check_gate_fails_insufficient_tests(self) -> None:
        gate = GateReview(phase_name="phase-7", test_count=30, test_baseline=30, ruff_errors=0)
        result = gate.check_gate(min_tests_added=5)
        assert result is False

    def test_tests_added_property(self) -> None:
        gate = GateReview(phase_name="phase-7", test_count=100, test_baseline=80)
        assert gate.tests_added == 20


# ── PhaseManager ─────────────────────────────────────────────────


class TestPhaseManager:
    def test_init(self) -> None:
        pm = PhaseManager("SharedBrain")
        assert pm.project_name == "SharedBrain"

    def test_add_and_get_phase(self) -> None:
        pm = PhaseManager("P")
        phase = ProjectPhase(phase_id="phase-1", name="Foundation")
        pm.add_phase(phase)
        assert (
            pm.get_phase("phase-1") is pm.phases[0]
            if hasattr(pm, "phases")
            else pm.get_phase("phase-1") is not None
        )

    def test_active_phase(self) -> None:
        pm = PhaseManager("P")
        phase = ProjectPhase(phase_id="phase-1", name="Foundation")
        phase.start(test_baseline=100)
        pm.add_phase(phase)
        active = pm.get_active_phase()
        assert active is not None
        assert active.phase_id == "phase-1"

    def test_no_active_phase_initially(self) -> None:
        pm = PhaseManager("P")
        phase = ProjectPhase(phase_id="phase-1", name="Foundation")
        pm.add_phase(phase)
        assert pm.get_active_phase() is None

    def test_done_phases(self) -> None:
        pm = PhaseManager("P")
        phase = ProjectPhase(phase_id="phase-1", name="Foundation")
        phase.start(100)
        phase.complete(test_final=120)
        pm.add_phase(phase)
        assert len(pm.get_done_phases()) == 1

    def test_build_from_history(self) -> None:
        pm = PhaseManager("B-OS")
        pm.build_from_history()
        done = pm.get_done_phases()
        assert len(done) == 6

    def test_total_tests_added(self) -> None:
        pm = PhaseManager("P")
        pm.build_from_history()
        assert pm.total_tests_added > 0
