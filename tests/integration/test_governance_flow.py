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
# Test Governance Flow ≡ Test
# 内涵 ≝ {Test, Governance, Flow}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceFlow)}
# 功能 ⊢ {Test_Governance, Governance_Flow, Flow_Init}
# =============================================================================

"""Integration test: end-to-end governance flow.

Creates committee → deliberates item → records decision → ADR lifecycle.
"""


from organs.D_Governance.organs.collab_protocol import CollabProtocolRegistry
from organs.D_Governance.organs.committee import Committee, CommitteeFactory
from organs.D_Governance.organs.cycle_runner import CycleRunner
from organs.D_Governance.organs.phase_manager import GateCriteria, WorkstreamSpec
from organs.D_Governance.organs.workflow_engine import WorkflowEngine, WorkflowPhase


class TestGovernanceE2EFlow:
    """Full governance pipeline: committee → deliberate → record ADR."""

    def test_create_committee_deliberate_record_decision(self) -> None:
        """Committee deliberates a question and records a decision."""
        committee = Committee.create_standard("SharedBrain Phase 7")
        assert len(committee.roles) == 5

        result = committee.deliberate(
            "Should we adopt event-sourcing for audit trails?",
            context="Current audit trail is log-based; lacks queryability.",
            options=["event_sourcing", "append_only_table", "status_quo"],
        )
        assert result.item.question is not None
        assert len(result.item.options) == 3

        committee.record_decision(
            result,
            decision="event_sourcing",
            rationale="Enables replay, queryability, and audit compliance.",
        )
        log = committee.get_decision_log()
        assert len(log) == 1
        assert log[0]["decision"] == "event_sourcing"

    def test_adr_lifecycle(self) -> None:
        """ADR is created, accepted, and retrievable by ID."""
        reg = CollabProtocolRegistry()
        adr = reg.create_adr(
            "ADR-007",
            "Adopt event sourcing for audit trails",
        )
        assert reg.get_adr("ADR-007") is adr
        assert adr.status == "proposed"

        adr.accept(rationale="Enables compliance audit replay")
        assert adr.status == "accepted"

        accepted = reg.list_adrs(status="accepted")
        assert len(accepted) == 1

    def test_workflow_engine_observe_plan(self) -> None:
        """WorkflowEngine records observe + plan phases with workstream."""
        engine = WorkflowEngine("Phase 7 — D-Governance Tests")

        with engine.phase(WorkflowPhase.OBSERVE) as ctx:
            ctx.record("problem", "D-Governance has 0 tests")
            ctx.record("baseline", 5164)

        with engine.phase(WorkflowPhase.PLAN) as ctx:
            ws = ctx.add_workstream("ws-gov", "Add governance tests", owner="@Forge")
            ws.complete(tests_added=25)

        summary = engine.get_summary()
        assert summary["total_tests_added"] == 25
        assert len(summary["phases_completed"]) == 2

    def test_cycle_runner_plan_and_workstream(self) -> None:
        """CycleRunner creates plan, adds workstream, marks done."""
        runner = CycleRunner()
        plan = runner.create_plan(
            phase=7,
            title="D-Governance Coverage",
            milestones=["M14"],
            gate_criteria=GateCriteria(
                min_tests_passed=5000,
                min_test_delta=20,
            ),
        )
        ws = WorkstreamSpec(
            id="ws-gov-1",
            title="Governance committee tests",
            description="Test CommitteeFactory and deliberation",
        )
        runner.add_workstream(plan, ws)
        runner.mark_workstream_done(plan, "ws-gov-1", commit_sha="abc123", test_count=30)

        updated = next(w for w in plan.workstreams if w.id == "ws-gov-1")
        assert updated.test_count == 30

    def test_committee_factory_for_architecture_domain(self) -> None:
        """CommitteeFactory produces domain-specific committee."""
        committee = CommitteeFactory.for_domain("architecture", goal="Design federation layer")
        assert committee is not None
        assert len(committee.roles) > 0
