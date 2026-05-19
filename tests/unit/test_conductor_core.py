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
# Test Conductor Core ≡ Test
# 内涵 ≝ {Test, Conductor, Core}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestConductorCore)}
# 功能 ⊢ {Test_Conductor, Conductor_Core, Core_Init}
# =============================================================================

"""Tests for conductor core orchestration engine.

Covers: Committee, CommitteeRole, CommitteeFactory, PhasePlan,
        WorkstreamSpec, GateCriteria, CycleRunner, GateReviewResult.
"""


from pathlib import Path

import pytest

from organs.D_Governance.organs.committee import (
    Committee,
    CommitteeFactory,
    CommitteeRole,
    DecisionAuthority,
    make_execution_committee,
    make_product_committee,
)
from organs.D_Governance.organs.cycle_runner import CycleRunner, GateReviewResult, get_cycle_runner
from organs.D_Governance.organs.phase_manager import (
    GateCriteria,
    PhasePlan,
    PhaseStatus,
    WorkstreamSpec,
    WorkstreamStatus,
)

# ─────────────────────────────────────────────
# TestCommitteeRole
# ─────────────────────────────────────────────


class TestCommitteeRole:
    def test_to_dict(self) -> None:
        role = CommitteeRole(
            name="@CTO",
            archetype="CTO",
            responsibilities=["Architecture"],
            decision_domains=["tech_stack"],
            authority=DecisionAuthority.UNILATERAL,
            outputs_per_phase=["ADR updates"],
        )
        d = role.to_dict()
        assert d["name"] == "@CTO"
        assert d["archetype"] == "CTO"
        assert d["authority"] == "unilateral"
        assert d["responsibilities"] == ["Architecture"]
        assert d["decision_domains"] == ["tech_stack"]
        assert d["outputs_per_phase"] == ["ADR updates"]

    def test_decision_authority_enum(self) -> None:
        assert DecisionAuthority.UNILATERAL.value == "unilateral"
        assert DecisionAuthority.CONSENSUS.value == "consensus"
        assert DecisionAuthority.MAJORITY.value == "majority"
        assert DecisionAuthority.ADVISORY.value == "advisory"

    def test_default_authority_is_advisory(self) -> None:
        role = CommitteeRole(name="@X", archetype="Misc")
        assert role.authority == DecisionAuthority.ADVISORY

    def test_agent_prompt_hint_stored(self) -> None:
        role = CommitteeRole(name="@QA", archetype="QA", agent_prompt_hint="You are QA.")
        assert "QA" in role.agent_prompt_hint


# ─────────────────────────────────────────────
# TestCommittee
# ─────────────────────────────────────────────


class TestCommittee:
    def _make(self) -> Committee:
        return Committee(
            name="Test Committee",
            purpose="Testing purposes",
            roles=[
                CommitteeRole(
                    name="@Alpha",
                    archetype="CTO",
                    authority=DecisionAuthority.UNILATERAL,
                ),
                CommitteeRole(
                    name="@Beta",
                    archetype="QA",
                    authority=DecisionAuthority.ADVISORY,
                ),
                CommitteeRole(
                    name="@Gamma",
                    archetype="CTO",
                    authority=DecisionAuthority.CONSENSUS,
                ),
            ],
        )

    def test_get_role_by_name(self) -> None:
        c = self._make()
        role = c.get_role("@Alpha")
        assert role is not None
        assert role.name == "@Alpha"

    def test_get_role_missing_returns_none(self) -> None:
        c = self._make()
        assert c.get_role("@Missing") is None

    def test_get_by_archetype(self) -> None:
        c = self._make()
        ctos = c.get_by_archetype("CTO")
        assert len(ctos) == 2
        assert all(r.archetype == "CTO" for r in ctos)

    def test_get_by_archetype_empty_when_missing(self) -> None:
        c = self._make()
        assert c.get_by_archetype("NonExistent") == []

    def test_decision_makers_excludes_advisory(self) -> None:
        c = self._make()
        dm = c.decision_makers()
        names = [r.name for r in dm]
        assert "@Beta" not in names  # advisory
        assert "@Alpha" in names
        assert "@Gamma" in names

    def test_role_names(self) -> None:
        c = self._make()
        assert c.role_names() == ["@Alpha", "@Beta", "@Gamma"]

    def test_to_markdown(self) -> None:
        c = self._make()
        md = c.to_markdown()
        assert "# Test Committee" in md
        assert "@Alpha" in md
        assert "unilateral" in md
        assert "advisory" in md


# ─────────────────────────────────────────────
# TestCommitteeFactory
# ─────────────────────────────────────────────


class TestCommitteeFactory:
    def test_from_template_product(self) -> None:
        c = CommitteeFactory.from_template("product")
        assert c.name == "Product Committee"
        assert len(c.roles) == 3
        assert c.get_role("@CPO") is not None
        assert c.get_role("@QA") is not None

    def test_from_template_execution(self) -> None:
        c = CommitteeFactory.from_template("execution")
        assert c.name == "Execution Committee"
        assert c.get_role("@CTO") is not None
        assert c.get_role("@Lead") is not None

    def test_from_template_advisory(self) -> None:
        c = CommitteeFactory.from_template("advisory", domain="security")
        assert "security" in c.name.lower()
        assert all(r.authority == DecisionAuthority.ADVISORY for r in c.roles)

    def test_from_template_unknown_raises(self) -> None:
        with pytest.raises(ValueError, match="Unknown template"):
            CommitteeFactory.from_template("does_not_exist")

    def test_register_template(self) -> None:
        def _make_custom() -> Committee:
            return Committee(name="Custom", purpose="Custom purpose", roles=[])

        CommitteeFactory.register_template("custom_test", _make_custom)
        try:
            c = CommitteeFactory.from_template("custom_test")
            assert c.name == "Custom"
        finally:
            # Clean up to avoid side effects on other tests
            CommitteeFactory.TEMPLATES.pop("custom_test", None)

    def test_full_committee_merges_roles(self) -> None:
        full = CommitteeFactory.full_committee()
        assert full.name == "Full Project Committee"
        names = full.role_names()
        # @QA appears in both product and execution — must appear only once
        assert names.count("@QA") == 1
        # All unique product roles are present
        assert "@CPO" in names
        assert "@CGO" in names
        # All unique execution roles are present
        assert "@CTO" in names
        assert "@Lead" in names

    def test_product_committee_cpo_authority(self) -> None:
        c = make_product_committee()
        cpo = c.get_role("@CPO")
        assert cpo is not None
        assert cpo.authority == DecisionAuthority.UNILATERAL

    def test_execution_committee_lead_archetype(self) -> None:
        c = make_execution_committee()
        lead = c.get_role("@Lead")
        assert lead is not None
        assert lead.archetype == "TechLead"


# ─────────────────────────────────────────────
# TestWorkstreamSpec
# ─────────────────────────────────────────────


class TestWorkstreamSpec:
    def test_to_markdown_row_pending(self) -> None:
        ws = WorkstreamSpec(id="WS-A", title="Auth Module", description="Build auth")
        row = ws.to_markdown_row()
        assert "WS-A" in row
        assert "Auth Module" in row
        assert "pending" in row
        assert "⏳" in row

    def test_to_markdown_row_done(self) -> None:
        ws = WorkstreamSpec(
            id="WS-B",
            title="API Layer",
            description="Build API",
            status=WorkstreamStatus.DONE,
            test_count=42,
        )
        row = ws.to_markdown_row()
        assert "✅" in row
        assert "42" in row

    def test_to_markdown_row_failed(self) -> None:
        ws = WorkstreamSpec(
            id="WS-C",
            title="DB Layer",
            description="Build DB",
            status=WorkstreamStatus.FAILED,
        )
        assert "❌" in ws.to_markdown_row()

    def test_default_status_is_pending(self) -> None:
        ws = WorkstreamSpec(id="WS-D", title="X", description="Y")
        assert ws.status == WorkstreamStatus.PENDING


# ─────────────────────────────────────────────
# TestGateCriteria
# ─────────────────────────────────────────────


class TestGateCriteria:
    def test_defaults(self) -> None:
        gc = GateCriteria()
        assert gc.min_tests_passed == 0
        assert gc.max_tests_failed == 0
        assert gc.ruff_errors == 0
        assert gc.min_test_delta == 0
        assert gc.required_files == []
        assert gc.custom_checks == []

    def test_custom_values(self) -> None:
        gc = GateCriteria(
            min_tests_passed=100,
            max_tests_failed=0,
            ruff_errors=0,
            min_test_delta=10,
            required_files=["conductor/committee.py"],
        )
        assert gc.min_tests_passed == 100
        assert gc.min_test_delta == 10
        assert len(gc.required_files) == 1


# ─────────────────────────────────────────────
# TestPhasePlan
# ─────────────────────────────────────────────


class TestPhasePlan:
    def _make_plan(self) -> PhasePlan:
        return PhasePlan(
            phase_number=7,
            title="Conductor Core",
            milestones=["M14"],
            purpose="Build the orchestration engine",
            baseline_tests=100,
        )

    def test_parallel_workstreams_no_deps(self) -> None:
        plan = self._make_plan()
        plan.workstreams = [
            WorkstreamSpec(id="WS-A", title="A", description=""),
            WorkstreamSpec(id="WS-B", title="B", description=""),
        ]
        ready = plan.parallel_workstreams()
        assert len(ready) == 2

    def test_parallel_workstreams_with_deps_blocked(self) -> None:
        plan = self._make_plan()
        plan.workstreams = [
            WorkstreamSpec(id="WS-A", title="A", description=""),
            WorkstreamSpec(id="WS-B", title="B", description="", depends_on=["WS-A"]),
        ]
        ready = plan.parallel_workstreams()
        # WS-B blocked on WS-A; only WS-A is ready
        assert len(ready) == 1
        assert ready[0].id == "WS-A"

    def test_parallel_workstreams_with_deps_satisfied(self) -> None:
        plan = self._make_plan()
        plan.workstreams = [
            WorkstreamSpec(id="WS-A", title="A", description="", status=WorkstreamStatus.DONE),
            WorkstreamSpec(id="WS-B", title="B", description="", depends_on=["WS-A"]),
        ]
        ready = plan.parallel_workstreams()
        assert len(ready) == 1
        assert ready[0].id == "WS-B"

    def test_is_gate_ready_when_all_done(self) -> None:
        plan = self._make_plan()
        plan.workstreams = [
            WorkstreamSpec(id="WS-A", title="A", description="", status=WorkstreamStatus.DONE),
            WorkstreamSpec(id="WS-B", title="B", description="", status=WorkstreamStatus.DONE),
        ]
        assert plan.is_gate_ready() is True

    def test_is_gate_ready_false_when_pending(self) -> None:
        plan = self._make_plan()
        plan.workstreams = [
            WorkstreamSpec(id="WS-A", title="A", description="", status=WorkstreamStatus.DONE),
            WorkstreamSpec(id="WS-B", title="B", description=""),  # still pending
        ]
        assert plan.is_gate_ready() is False

    def test_is_gate_ready_empty_workstreams(self) -> None:
        plan = self._make_plan()
        # vacuously true — no workstreams to block
        assert plan.is_gate_ready() is True

    def test_test_delta(self) -> None:
        plan = self._make_plan()
        plan.final_tests = 125
        assert plan.test_delta() == 25

    def test_to_markdown(self) -> None:
        plan = self._make_plan()
        plan.workstreams = [
            WorkstreamSpec(id="WS-A", title="Alpha", description=""),
        ]
        plan.retrospective = "Went well."
        plan.principles_extracted = ["Ship fast", "Test first"]
        md = plan.to_markdown()
        assert "# Phase 7: Conductor Core" in md
        assert "M14" in md
        assert "WS-A" in md
        assert "Went well." in md
        assert "Ship fast" in md

    def test_save_creates_file(self, tmp_path: Path) -> None:
        plan = self._make_plan()
        path = plan.save(base_dir=str(tmp_path))
        assert path.exists()
        content = path.read_text()
        assert "Phase 7" in content

    def test_status_defaults_to_draft(self) -> None:
        plan = self._make_plan()
        assert plan.status == PhaseStatus.DRAFT


# ─────────────────────────────────────────────
# TestCycleRunner
# ─────────────────────────────────────────────


class TestCycleRunner:
    def test_create_plan(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(phase=1, title="Bootstrap", milestones=["M1"])
        assert plan.phase_number == 1
        assert plan.title == "Bootstrap"
        assert plan.milestones == ["M1"]

    def test_add_workstream(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(phase=2, title="Core", milestones=["M2"])
        ws = WorkstreamSpec(id="WS-A", title="Auth", description="Build auth layer")
        plan = runner.add_workstream(plan, ws)
        assert len(plan.workstreams) == 1
        assert plan.workstreams[0].id == "WS-A"

    def test_mark_workstream_done(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(phase=3, title="API", milestones=["M3"])
        runner.add_workstream(plan, WorkstreamSpec(id="WS-A", title="API Layer", description=""))
        runner.mark_workstream_done(plan, "WS-A", commit_sha="abc123", test_count=55)
        ws = plan.workstreams[0]
        assert ws.status == WorkstreamStatus.DONE
        assert ws.commit_sha == "abc123"
        assert ws.test_count == 55

    def test_mark_unknown_workstream_raises(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(phase=4, title="DB", milestones=["M4"])
        with pytest.raises(KeyError, match="WS-Z"):
            runner.mark_workstream_done(plan, "WS-Z")

    def test_extract_principles(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(phase=5, title="Polish", milestones=["M5"])
        runner.extract_principles(plan, ["Principle A", "Principle B"])
        assert plan.principles_extracted == ["Principle A", "Principle B"]

    def test_write_retrospective(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(phase=6, title="Retro", milestones=["M6"])
        runner.write_retrospective(plan, "Phase went smoothly.")
        assert plan.retrospective == "Phase went smoothly."

    def test_get_plan_returns_created(self) -> None:
        runner = CycleRunner()
        plan = runner.create_plan(phase=99, title="Test Phase", milestones=[])
        assert runner.get_plan(99) is plan

    def test_get_plan_missing_returns_none(self) -> None:
        runner = CycleRunner()
        assert runner.get_plan(9999) is None

    def test_archive_creates_file(self, tmp_path: Path) -> None:
        runner = CycleRunner(base_dir=str(tmp_path))
        plan = runner.create_plan(phase=10, title="Archive Test", milestones=["M10"])
        gate = GateReviewResult(
            phase_number=10,
            passed=True,
            tests_passed=200,
            tests_failed=0,
            ruff_errors=0,
            test_delta=20,
        )
        path = runner.archive(plan, gate)
        assert path.exists()
        content = path.read_text()
        assert "PASSED" in content
        assert plan.status == PhaseStatus.ARCHIVED

    def test_gate_review_result_summary_passed(self) -> None:
        result = GateReviewResult(
            phase_number=7,
            passed=True,
            tests_passed=150,
            tests_failed=0,
            ruff_errors=0,
            test_delta=30,
        )
        summary = result.summary()
        assert "PASSED" in summary
        assert "150" in summary
        assert "+30" in summary

    def test_gate_review_result_summary_failed(self) -> None:
        result = GateReviewResult(
            phase_number=7,
            passed=False,
            tests_passed=80,
            tests_failed=5,
            ruff_errors=3,
            test_delta=-5,
        )
        summary = result.summary()
        assert "FAILED" in summary
        assert "5 failed" in summary

    def test_get_cycle_runner_singleton(self) -> None:
        import organs.D_Governance.organs.cycle_runner as _cr

        # Reset singleton to test fresh creation
        _cr._runner = None
        runner_a = get_cycle_runner()
        runner_b = get_cycle_runner()
        assert runner_a is runner_b
        # Cleanup
        _cr._runner = None

    def test_create_plan_with_gate_criteria(self) -> None:
        runner = CycleRunner()
        gc = GateCriteria(min_tests_passed=50, min_test_delta=5)
        plan = runner.create_plan(phase=20, title="Gated", milestones=["M20"], gate_criteria=gc)
        assert plan.gate_criteria.min_tests_passed == 50
        assert plan.gate_criteria.min_test_delta == 5
