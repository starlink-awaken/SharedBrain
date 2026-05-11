"""Tests for nucleus/workflow — WorkflowEngine + PhaseManager (≥20 tests)."""

from __future__ import annotations

import time

from organs.D_Governance.organs.phase_manager import (
    Milestone,
    PhaseManager,
    PhaseStatus,
    ProjectPhase,
)
from organs.D_Governance.organs.workflow_engine import (
    GateReview,
    PhaseContext,
    Retrospective,
    WorkflowEngine,
    WorkflowPhase,
    WorkflowStatus,
    WorkstreamSpec,
)

# ---------------------------------------------------------------------------
# TestWorkstreamSpec
# ---------------------------------------------------------------------------


class TestWorkstreamSpec:
    def test_initial_status_is_pending(self) -> None:
        ws = WorkstreamSpec(ws_id="ws-1", title="Auth")
        assert ws.status == WorkflowStatus.PENDING

    def test_start_sets_status(self) -> None:
        ws = WorkstreamSpec(ws_id="ws-1", title="Auth")
        ws.start()
        assert ws.status == WorkflowStatus.IN_PROGRESS

    def test_start_records_started_at(self) -> None:
        before = time.time()
        ws = WorkstreamSpec(ws_id="ws-1", title="Auth")
        ws.start()
        assert ws.started_at is not None
        assert ws.started_at >= before

    def test_complete_sets_done_status(self) -> None:
        ws = WorkstreamSpec(ws_id="ws-1", title="Auth")
        ws.start()
        ws.complete(commit="abc123", tests_added=5)
        assert ws.status == WorkflowStatus.DONE

    def test_complete_records_commit(self) -> None:
        ws = WorkstreamSpec(ws_id="ws-1", title="Auth")
        ws.start()
        ws.complete(commit="deadbeef", tests_added=3)
        assert ws.commit == "deadbeef"

    def test_complete_records_tests_added(self) -> None:
        ws = WorkstreamSpec(ws_id="ws-1", title="Auth")
        ws.start()
        ws.complete(tests_added=12)
        assert ws.tests_added == 12

    def test_duration_none_before_complete(self) -> None:
        ws = WorkstreamSpec(ws_id="ws-1", title="Auth")
        ws.start()
        assert ws.duration_s is None

    def test_duration_none_before_start(self) -> None:
        ws = WorkstreamSpec(ws_id="ws-1", title="Auth")
        assert ws.duration_s is None

    def test_duration_calculated(self) -> None:
        ws = WorkstreamSpec(ws_id="ws-1", title="Auth")
        ws.started_at = time.time() - 2.0
        ws.completed_at = time.time()
        assert ws.duration_s is not None
        assert ws.duration_s >= 1.9  # allow slight float variance


# ---------------------------------------------------------------------------
# TestGateReview
# ---------------------------------------------------------------------------


class TestGateReview:
    def test_tests_added_calculation(self) -> None:
        gate = GateReview(phase_name="verify", test_count=100, test_baseline=80)
        assert gate.tests_added == 20

    def test_tests_added_zero_when_equal(self) -> None:
        gate = GateReview(phase_name="verify", test_count=50, test_baseline=50)
        assert gate.tests_added == 0

    def test_check_gate_passes(self) -> None:
        gate = GateReview(phase_name="verify", test_count=100, test_baseline=80, ruff_errors=0)
        result = gate.check_gate(min_tests_added=10, max_ruff_errors=0)
        assert result is True
        assert gate.passed is True

    def test_check_gate_fails_ruff(self) -> None:
        gate = GateReview(phase_name="verify", test_count=100, test_baseline=80, ruff_errors=3)
        result = gate.check_gate(min_tests_added=10, max_ruff_errors=0)
        assert result is False
        assert gate.passed is False

    def test_check_gate_fails_tests(self) -> None:
        gate = GateReview(phase_name="verify", test_count=82, test_baseline=80, ruff_errors=0)
        result = gate.check_gate(min_tests_added=10, max_ruff_errors=0)
        assert result is False
        assert gate.passed is False

    def test_check_gate_default_thresholds_always_passes_zero_ruff(self) -> None:
        gate = GateReview(phase_name="verify", test_count=5, test_baseline=5, ruff_errors=0)
        result = gate.check_gate()  # min_tests_added=0, max_ruff_errors=0
        assert result is True


# ---------------------------------------------------------------------------
# TestWorkflowEngine
# ---------------------------------------------------------------------------


class TestWorkflowEngine:
    def test_phase_context_manager(self) -> None:
        engine = WorkflowEngine(name="Test")
        with engine.phase(WorkflowPhase.OBSERVE) as ctx:
            assert isinstance(ctx, PhaseContext)
            assert ctx.phase == WorkflowPhase.OBSERVE

    def test_current_phase_cleared_after_context(self) -> None:
        engine = WorkflowEngine(name="Test")
        with engine.phase(WorkflowPhase.OBSERVE):
            pass
        assert engine._current_phase is None

    def test_record_data_in_phase(self) -> None:
        engine = WorkflowEngine(name="Test")
        with engine.phase(WorkflowPhase.OBSERVE) as ctx:
            ctx.record("user_request", "add federation")
            ctx.record("constraints", ["stdlib only"])
        phase = engine.get_phase(WorkflowPhase.OBSERVE)
        assert phase is not None
        assert phase.data["user_request"] == "add federation"
        assert phase.data["constraints"] == ["stdlib only"]

    def test_add_workstream_in_phase(self) -> None:
        engine = WorkflowEngine(name="Test")
        with engine.phase(WorkflowPhase.PLAN) as ctx:
            ws = ctx.add_workstream("ws-a", "Node identity", owner="@Forge")
        assert ws.ws_id == "ws-a"
        assert ws.title == "Node identity"
        assert ws.owner == "@Forge"

    def test_get_all_workstreams(self) -> None:
        engine = WorkflowEngine(name="Test")
        with engine.phase(WorkflowPhase.PLAN) as ctx:
            ctx.add_workstream("ws-a", "Node identity")
            ctx.add_workstream("ws-b", "Federation router")
        with engine.phase(WorkflowPhase.EXECUTE) as ctx:
            ctx.add_workstream("ws-c", "Storage layer")
        assert len(engine.get_all_workstreams()) == 3

    def test_get_workstream_by_id(self) -> None:
        engine = WorkflowEngine(name="Test")
        with engine.phase(WorkflowPhase.PLAN) as ctx:
            ctx.add_workstream("ws-x", "Special")
        found = engine.get_workstream("ws-x")
        assert found is not None
        assert found.title == "Special"

    def test_get_workstream_returns_none_for_missing(self) -> None:
        engine = WorkflowEngine(name="Test")
        assert engine.get_workstream("no-such") is None

    def test_completed_phases_order(self) -> None:
        engine = WorkflowEngine(name="Test")
        with engine.phase(WorkflowPhase.THINK):
            pass
        with engine.phase(WorkflowPhase.OBSERVE):
            pass
        # Should follow PHASE_ORDER regardless of insertion order
        phases = engine.completed_phases
        assert phases.index(WorkflowPhase.OBSERVE) < phases.index(WorkflowPhase.THINK)

    def test_total_tests_added(self) -> None:
        engine = WorkflowEngine(name="Test")
        with engine.phase(WorkflowPhase.EXECUTE) as ctx:
            ws1 = ctx.add_workstream("ws-1", "A")
            ws2 = ctx.add_workstream("ws-2", "B")
        ws1.start()
        ws1.complete(tests_added=10)
        ws2.start()
        ws2.complete(tests_added=7)
        assert engine.total_tests_added == 17

    def test_get_summary_structure(self) -> None:
        engine = WorkflowEngine(name="MyWorkflow")
        with engine.phase(WorkflowPhase.OBSERVE):
            pass
        summary = engine.get_summary()
        assert summary["name"] == "MyWorkflow"
        assert "workflow_id" in summary
        assert "phases_completed" in summary
        assert "observe" in summary["phases_completed"]
        assert "duration_s" in summary

    def test_format_report_contains_name(self) -> None:
        engine = WorkflowEngine(name="Alpha")
        with engine.phase(WorkflowPhase.OBSERVE):
            pass
        report = engine.format_report()
        assert "Alpha" in report

    def test_format_report_includes_gate_status(self) -> None:
        engine = WorkflowEngine(name="Beta")
        gate = GateReview(phase_name="verify", test_count=50, test_baseline=30, ruff_errors=0)
        gate.check_gate(min_tests_added=5)
        engine.add_gate_review(gate)
        report = engine.format_report()
        assert "PASSED" in report
        assert "verify" in report

    def test_phase_tolerates_non_trace_context_objects(self) -> None:
        engine = WorkflowEngine(name="Gamma", trace_ctx=object())  # type: ignore[arg-type]
        with engine.phase(WorkflowPhase.OBSERVE) as ctx:
            ctx.record("safe", True)
        phase = engine.get_phase(WorkflowPhase.OBSERVE)
        assert phase is not None
        assert phase.data["safe"] is True

    def test_add_gate_review(self) -> None:
        engine = WorkflowEngine(name="Test")
        gate = GateReview(phase_name="verify")
        engine.add_gate_review(gate)
        assert engine.get_summary()["gate_reviews"] == 1

    def test_add_retrospective(self) -> None:
        engine = WorkflowEngine(name="Test")
        retro = Retrospective(
            phase_name="learn",
            what_went_well=["TDD worked well"],
            principles_extracted=["Test before code"],
        )
        engine.add_retrospective(retro)
        assert engine.get_summary()["retrospectives"] == 1

    def test_workflow_id_is_8_chars(self) -> None:
        engine = WorkflowEngine(name="Test")
        assert len(engine.workflow_id) == 8

    def test_multiple_gates_counted(self) -> None:
        engine = WorkflowEngine(name="Test")
        engine.add_gate_review(GateReview(phase_name="phase-1"))
        engine.add_gate_review(GateReview(phase_name="phase-2"))
        engine.add_gate_review(GateReview(phase_name="phase-3"))
        assert engine.get_summary()["gate_reviews"] == 3


# ---------------------------------------------------------------------------
# TestPhaseManager
# ---------------------------------------------------------------------------


class TestPhaseManager:
    def test_add_and_get_phase(self) -> None:
        pm = PhaseManager("B-OS")
        p = ProjectPhase(phase_id="phase-1", name="Foundation")
        pm.add_phase(p)
        found = pm.get_phase("phase-1")
        assert found is not None
        assert found.name == "Foundation"

    def test_get_phase_returns_none_for_missing(self) -> None:
        pm = PhaseManager("B-OS")
        assert pm.get_phase("nope") is None

    def test_get_active_phase(self) -> None:
        pm = PhaseManager("B-OS")
        p1 = ProjectPhase(phase_id="phase-1", name="Foundation")
        p2 = ProjectPhase(phase_id="phase-2", name="Federation")
        pm.add_phase(p1)
        pm.add_phase(p2)
        p1.start()
        active = pm.get_active_phase()
        assert active is not None
        assert active.phase_id == "phase-1"

    def test_get_active_phase_none_when_all_pending(self) -> None:
        pm = PhaseManager("B-OS")
        pm.add_phase(ProjectPhase(phase_id="phase-1", name="Foundation"))
        assert pm.get_active_phase() is None

    def test_get_next_phase(self) -> None:
        pm = PhaseManager("B-OS")
        p1 = ProjectPhase(phase_id="phase-1", name="Foundation")
        p2 = ProjectPhase(phase_id="phase-2", name="Federation")
        pm.add_phase(p1)
        pm.add_phase(p2)
        p1.start()
        p1.complete()
        # phase-2 is still PENDING → next
        assert pm.get_next_phase() is p2

    def test_total_tests_added(self) -> None:
        pm = PhaseManager("B-OS")
        p1 = ProjectPhase(phase_id="phase-1", name="F1")
        p1.start(test_baseline=100)
        p1.complete(test_final=150)
        p2 = ProjectPhase(phase_id="phase-2", name="F2")
        p2.start(test_baseline=150)
        p2.complete(test_final=200)
        pm.add_phase(p1)
        pm.add_phase(p2)
        assert pm.total_tests_added == 100

    def test_build_from_history_6_phases(self) -> None:
        """Verify B-OS Phase 1-6 history is encoded correctly."""
        pm = PhaseManager("B-OS").build_from_history()
        assert len(pm.get_done_phases()) == 6

    def test_history_phase_ids(self) -> None:
        pm = PhaseManager("B-OS").build_from_history()
        ids = [p.phase_id for p in pm._phases]
        assert ids == ["phase-1", "phase-2", "phase-3", "phase-4", "phase-5", "phase-6"]

    def test_history_total_tests(self) -> None:
        pm = PhaseManager("B-OS").build_from_history()
        # 4667 - 0 = 4667 total tests tracked; each phase delta sums to that
        assert pm.total_tests_added > 400  # significant tests added

    def test_history_all_archived(self) -> None:
        pm = PhaseManager("B-OS").build_from_history()
        for p in pm._phases:
            assert p.status == PhaseStatus.ARCHIVED

    def test_history_delta_chains_correctly(self) -> None:
        """Each phase baseline = previous phase final count."""
        pm = PhaseManager("B-OS").build_from_history()
        phases = pm._phases
        # phase-1: baseline=0, final=4231 → tests_added=4231
        assert phases[0].test_baseline == 0
        assert phases[0].test_final == 4231
        # phase-2: baseline=4231
        assert phases[1].test_baseline == 4231
        assert phases[1].test_final == 4332

    def test_get_roadmap_structure(self) -> None:
        pm = PhaseManager("B-OS").build_from_history()
        roadmap = pm.get_roadmap()
        assert len(roadmap) == 6
        first = roadmap[0]
        assert "phase_id" in first
        assert "name" in first
        assert "status" in first
        assert "tests_added" in first

    def test_get_roadmap_status_archived(self) -> None:
        pm = PhaseManager("B-OS").build_from_history()
        for entry in pm.get_roadmap():
            assert entry["status"] == "archived"

    def test_milestone_complete(self) -> None:
        m = Milestone(milestone_id="M1", title="Core plumbing")
        m.complete()
        assert m.status == "done"
        assert m.completed_at is not None

    def test_project_phase_gate_review_transition(self) -> None:
        p = ProjectPhase(phase_id="phase-1", name="Foundation")
        p.start()
        p.enter_gate_review()
        assert p.status == PhaseStatus.IN_GATE_REVIEW

    def test_project_phase_tests_added_non_negative(self) -> None:
        """tests_added never goes negative even if final < baseline."""
        p = ProjectPhase(phase_id="phase-x", name="Weird")
        p.test_baseline = 100
        p.test_final = 50
        assert p.tests_added == 0
