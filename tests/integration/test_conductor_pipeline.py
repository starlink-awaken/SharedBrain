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
# Test Conductor Pipeline ≡ Test
# 内涵 ≝ {Test, Conductor, Pipeline}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestConductorPipeline)}
# 功能 ⊢ {Test_Conductor, Conductor_Pipeline, Pipeline_Init}
# =============================================================================

"""Integration tests for the full conductor pipeline.

Tests the composition of: Committee + Strategy + PhasePlan + CycleRunner + ThinkingPaths + Protocols
"""


from organs.D_Governance.organs.collab_protocol import (
    PhaseGateReview as GateReviewProtocol,
)
from organs.D_Governance.organs.collab_protocol import (
    PhaseHandoffProtocol,
    PrincipleExtractionProtocol,
    WorkstreamHandshakeProtocol,
)
from organs.D_Governance.organs.collab_protocol import (
    PhaseRetrospective as RetrospectiveProtocol,
)
from organs.D_Governance.organs.committee import CommitteeFactory, DecisionAuthority
from organs.D_Governance.organs.cycle_runner import CycleRunner
from organs.D_Governance.organs.execution_strategy import (
    StrategyContext,
    StrategyMode,
    StrategySelector,
    WaterfallStrategy,
)
from organs.D_Governance.organs.phase_manager import (
    GateCriteria,
    PhasePlan,
    WorkstreamSpec,
    WorkstreamStatus,
)
from organs.D_Governance.organs.thinking_paths import ThinkingPathLibrary

HAS_CONDUCTOR = True
HAS_WATERFALL = True
HAS_THINKING = True
HAS_PROTOCOL = True

import pytest

# ─────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────


@pytest.fixture()
def sample_phase_plan():
    plan = PhasePlan(
        phase_number=99,
        title="Integration Test Phase",
        milestones=["M-TEST"],
        purpose="Integration testing",
        gate_criteria=GateCriteria(
            min_tests_passed=1, max_tests_failed=0, ruff_errors=0, min_test_delta=0
        ),
        baseline_tests=1000,
    )
    for ws_id, title in [("WS-T1", "Task One"), ("WS-T2", "Task Two")]:
        plan.workstreams.append(WorkstreamSpec(id=ws_id, title=title, description=f"Do {title}"))
    return plan


# ─────────────────────────────────────────
# Committee + Strategy Integration
# ─────────────────────────────────────────


@pytest.mark.skipif(not HAS_CONDUCTOR, reason="conductor not available")
class TestCommitteeStrategyIntegration:
    def test_full_committee_with_strategy_context(self):
        committee = CommitteeFactory.full_committee()
        ctx = StrategyContext(
            phase_number=1,
            title="Test",
            workstreams=[{"id": "WS-A"}, {"id": "WS-B"}],
            committee_roles=committee.role_names(),
        )
        strategy = StrategySelector.recommend(ctx)
        assert strategy is not None

    def test_execution_committee_roles_available_in_context(self):
        ec = CommitteeFactory.from_template("execution")
        role_names = ec.role_names()
        assert len(role_names) >= 2

    def test_product_committee_has_cpo_role(self):
        pc = CommitteeFactory.from_template("product")
        archetypes = [r.archetype for r in pc.roles]
        assert "CPO" in archetypes

    def test_strategy_selector_covers_all_modes(self):
        modes = StrategySelector.all_modes()
        assert len(modes) >= 4

    def test_decision_authority_values_present(self):
        assert DecisionAuthority.UNILATERAL in DecisionAuthority.__members__.values()
        assert DecisionAuthority.CONSENSUS in DecisionAuthority.__members__.values()

    def test_strategy_mode_parallel_workstream(self):
        assert StrategyMode.PARALLEL_WORKSTREAM in StrategyMode.__members__.values()

    def test_full_committee_has_required_archetypes(self):
        committee = CommitteeFactory.full_committee()
        archetypes = {r.archetype for r in committee.roles}
        # full committee should span at minimum CTO + CPO
        assert "CTO" in archetypes or "CPO" in archetypes

    def test_strategy_selector_recommend_returns_strategy_with_plan(self):
        ctx = StrategyContext(
            phase_number=2,
            title="Parallel Test",
            workstreams=[{"id": f"WS-{i}"} for i in range(4)],
            committee_roles=["@CTO", "@CPO"],
        )
        strategy = StrategySelector.recommend(ctx)
        units = strategy.plan(ctx)
        assert len(units) == 4


# ─────────────────────────────────────────
# PhasePlan + WorkstreamSpec Integration
# ─────────────────────────────────────────


@pytest.mark.skipif(not HAS_CONDUCTOR, reason="conductor not available")
class TestPhasePlanIntegration:
    def test_full_lifecycle(self, sample_phase_plan):
        plan = sample_phase_plan
        # Initially all pending — both should be parallel (no deps)
        parallel = plan.parallel_workstreams()
        assert len(parallel) == 2

        # Mark first done
        plan.workstreams[0].status = WorkstreamStatus.DONE
        # Second should still be parallel (no deps)
        parallel2 = plan.parallel_workstreams()
        assert len(parallel2) == 1

        # Mark second done
        plan.workstreams[1].status = WorkstreamStatus.DONE
        assert plan.is_gate_ready()

    def test_phase_plan_markdown_contains_all_workstreams(self, sample_phase_plan):
        md = sample_phase_plan.to_markdown()
        assert "WS-T1" in md
        assert "WS-T2" in md
        assert "Integration Test Phase" in md

    def test_phase_plan_save_and_load(self, tmp_path, sample_phase_plan):
        path = sample_phase_plan.save(base_dir=tmp_path)
        assert path.exists()
        content = path.read_text()
        assert "WS-T1" in content

    def test_gate_criteria_default_values(self):
        criteria = GateCriteria()
        assert criteria.min_tests_passed >= 0
        assert criteria.max_tests_failed >= 0

    def test_workstream_spec_default_status_pending(self):
        ws = WorkstreamSpec(id="WS-NEW", title="New", description="desc")
        assert ws.status == WorkstreamStatus.PENDING

    def test_phase_plan_not_gate_ready_with_pending_workstreams(self, sample_phase_plan):
        assert not sample_phase_plan.is_gate_ready()

    def test_phase_plan_gate_ready_after_all_done(self, sample_phase_plan):
        for ws in sample_phase_plan.workstreams:
            ws.status = WorkstreamStatus.DONE
        assert sample_phase_plan.is_gate_ready()

    @pytest.mark.skipif(not HAS_WATERFALL, reason="WaterfallStrategy not available")
    def test_waterfall_strategy_respects_deps(self):
        ws_list = [
            {"id": "A", "depends_on": []},
            {"id": "B", "depends_on": ["A"]},
            {"id": "C", "depends_on": ["B"]},
        ]
        ctx = StrategyContext(phase_number=1, title="t", workstreams=ws_list, committee_roles=[])
        s = WaterfallStrategy()
        units = s.plan(ctx)
        stages = [u["stage"] for u in units]
        assert stages == sorted(stages), "Waterfall stages should be non-decreasing"

    @pytest.mark.skipif(not HAS_WATERFALL, reason="WaterfallStrategy not available")
    def test_waterfall_strategy_independent_items_same_stage(self):
        ws_list = [{"id": "X", "depends_on": []}, {"id": "Y", "depends_on": []}]
        ctx = StrategyContext(phase_number=1, title="t", workstreams=ws_list, committee_roles=[])
        units = WaterfallStrategy().plan(ctx)
        stages = [u["stage"] for u in units]
        assert stages[0] == stages[1], "Independent items should share stage 0"


# ─────────────────────────────────────────
# CycleRunner Integration
# ─────────────────────────────────────────


@pytest.mark.skipif(not HAS_CONDUCTOR, reason="conductor not available")
class TestCycleRunnerIntegration:
    def test_create_and_run_cycle(self, tmp_path):
        runner = CycleRunner(base_dir=tmp_path)
        plan = runner.create_plan(
            phase=99,
            title="Test Cycle",
            milestones=["M-TEST"],
            gate_criteria=GateCriteria(min_tests_passed=0, min_test_delta=0),
        )
        ws = WorkstreamSpec(id="WS-X", title="Test WS", description="Test")
        runner.add_workstream(plan, ws)
        runner.mark_workstream_done(plan, "WS-X", commit_sha="abc123", test_count=5)
        assert plan.workstreams[0].status == WorkstreamStatus.DONE

    def test_extract_and_write_retro(self, tmp_path):
        runner = CycleRunner(base_dir=tmp_path)
        plan = runner.create_plan(phase=99, title="Test", milestones=["M"])
        runner.extract_principles(plan, ["Principle A", "Principle B"])
        runner.write_retrospective(plan, "Things went well.")
        assert "Principle A" in plan.principles_extracted
        assert "Things went well." in plan.retrospective

    def test_archive_creates_file(self, tmp_path):
        from organs.D_Governance.organs.cycle_runner import GateReviewResult

        runner = CycleRunner(base_dir=tmp_path)
        plan = runner.create_plan(phase=99, title="Archive Test", milestones=["M"])
        result = GateReviewResult(
            phase_number=99,
            passed=True,
            tests_passed=100,
            tests_failed=0,
            ruff_errors=0,
            test_delta=10,
        )
        path = runner.archive(plan, result)
        assert path.exists()
        assert "Archive Test" in path.read_text()

    def test_mark_unknown_workstream_raises(self, tmp_path):
        runner = CycleRunner(base_dir=tmp_path)
        plan = runner.create_plan(phase=99, title="T", milestones=["M"])
        with pytest.raises(KeyError):
            runner.mark_workstream_done(plan, "WS-NONEXISTENT")

    def test_get_plan_returns_correct_plan(self, tmp_path):
        runner = CycleRunner(base_dir=tmp_path)
        plan = runner.create_plan(phase=42, title="Find Me", milestones=["M"])
        assert runner.get_plan(42) is plan
        assert runner.get_plan(999) is None

    def test_multiple_workstreams_lifecycle(self, tmp_path):
        runner = CycleRunner(base_dir=tmp_path)
        plan = runner.create_plan(
            phase=99,
            title="Multi WS",
            milestones=["M"],
            gate_criteria=GateCriteria(min_tests_passed=0, min_test_delta=0),
        )
        for idx in range(3):
            runner.add_workstream(
                plan, WorkstreamSpec(id=f"WS-{idx}", title=f"WS {idx}", description="")
            )
            runner.mark_workstream_done(plan, f"WS-{idx}")
        assert plan.is_gate_ready()


# ─────────────────────────────────────────
# ThinkingPaths Integration
# ─────────────────────────────────────────


@pytest.mark.skipif(not HAS_THINKING, reason="thinking_paths not available")
class TestThinkingPathsIntegration:
    def test_library_has_7_paths(self):
        paths = ThinkingPathLibrary.all_paths()
        assert len(paths) == 7

    def test_all_paths_have_steps(self):
        for path in ThinkingPathLibrary.all_paths():
            assert len(path.steps) >= 3, f"{path.name} needs ≥3 steps"

    def test_render_produces_step_headings(self):
        path = ThinkingPathLibrary.get("First Principles")
        rendered = path.render_full_prompt("test context")
        assert "Step 1" in rendered or "step" in rendered.lower()

    def test_for_context_returns_relevant(self):
        results = ThinkingPathLibrary.for_context("architectural")
        assert len(results) >= 1

    def test_all_paths_have_names(self):
        for path in ThinkingPathLibrary.all_paths():
            assert path.name, "Each path must have a non-empty name"

    def test_all_paths_have_descriptions(self):
        for path in ThinkingPathLibrary.all_paths():
            assert path.description, f"{path.name} must have a description"

    def test_path_names_are_unique(self):
        paths = ThinkingPathLibrary.all_paths()
        names = [p.name for p in paths]
        assert len(names) == len(set(names)), "Path names must be unique"

    def test_get_nonexistent_path_raises(self):
        with pytest.raises(KeyError):
            ThinkingPathLibrary.get("Definitely Not A Real Path XYZ")


# ─────────────────────────────────────────
# Collaboration Protocols Integration
# ─────────────────────────────────────────


@pytest.mark.skipif(not HAS_PROTOCOL, reason="collaboration_protocol not available")
class TestCollaborationProtocolsIntegration:
    def test_gate_review_full_lifecycle(self):
        gate = GateReviewProtocol.standard(phase_number=99)
        results = {item.description: True for item in gate.checklist if item.required}
        gate.run_checks(results)
        assert gate.is_passing()

    def test_gate_review_fails_when_required_item_false(self):
        gate = GateReviewProtocol.standard(phase_number=99)
        results = {item.description: False for item in gate.checklist if item.required}
        gate.run_checks(results)
        assert not gate.is_passing()

    def test_gate_review_to_markdown_contains_phase(self):
        gate = GateReviewProtocol.standard(phase_number=42)
        md = gate.to_markdown()
        assert "42" in md

    def test_retro_to_principles_pipeline(self, tmp_path):
        retro = RetrospectiveProtocol(
            phase_number=99,
            went_well=["Tests passed"],
            went_poorly=["Coverage low"],
            surprising=["Speed"],
            principles=["Always write tests first", "Gate review is mandatory"],
        )
        protocol = PrincipleExtractionProtocol(source_retro=retro, target_file="TEST_AGENTS.md")
        path = protocol.apply(base_dir=tmp_path)
        content = path.read_text()
        assert "Always write tests first" in content
        assert "Gate review is mandatory" in content

    def test_phase_handoff_accept(self):
        handoff = PhaseHandoffProtocol(
            from_phase=6,
            to_phase=7,
            handoff_items=["CycleRunner", "CommitteeFactory"],
            open_risks=["Tests may be flaky"],
            test_baseline=3787,
        )
        handoff.accept("@CTO")
        assert handoff.accepted
        assert "6" in handoff.to_markdown()

    def test_phase_handoff_not_accepted_by_default(self):
        handoff = PhaseHandoffProtocol(from_phase=1, to_phase=2)
        assert not handoff.accepted

    def test_workstream_handshake_sla(self):
        hs = WorkstreamHandshakeProtocol(
            ws_id="WS-T",
            title="Test",
            assignee="@Lead",
            sla_seconds=60,
        )
        hs.start()
        hs.complete("sha123")
        assert hs.elapsed_s() is not None
        assert hs.elapsed_s() < 60  # should complete within 60s

    def test_workstream_handshake_elapsed_none_before_complete(self):
        hs = WorkstreamHandshakeProtocol(
            ws_id="WS-INCOMPLETE", title="T", assignee="@Dev", sla_seconds=3600
        )
        hs.start()
        # not yet completed
        assert hs.elapsed_s() is None

    def test_retro_save(self, tmp_path):
        retro = RetrospectiveProtocol(
            phase_number=99,
            went_well=["A"],
            went_poorly=["B"],
            surprising=["C"],
            principles=["P1"],
        )
        path = retro.save(base_dir=tmp_path)
        assert path.exists()
        assert "Phase 99" in path.read_text()

    def test_retro_to_markdown_has_all_sections(self):
        retro = RetrospectiveProtocol(
            phase_number=7,
            went_well=["Fast delivery"],
            went_poorly=["Flaky tests"],
            surprising=["No incidents"],
            principles=["Gate review works"],
        )
        md = retro.to_markdown()
        assert "Fast delivery" in md
        assert "Flaky tests" in md
        assert "No incidents" in md
        assert "Gate review works" in md

    def test_principle_extraction_idempotent(self, tmp_path):
        retro = RetrospectiveProtocol(
            phase_number=1, went_well=[], went_poorly=[], surprising=[], principles=["P1"]
        )
        proto = PrincipleExtractionProtocol(source_retro=retro, target_file="OUT.md")
        path1 = proto.apply(base_dir=tmp_path)
        # Apply again — P1 should not be duplicated
        proto2 = PrincipleExtractionProtocol(source_retro=retro, target_file="OUT.md")
        proto2.apply(base_dir=tmp_path)
        content = path1.read_text()
        assert content.count("P1") == 1


# ─────────────────────────────────────────
# Full Pipeline: Committee → Strategy → Plan → Gate → Retro
# ─────────────────────────────────────────


@pytest.mark.skipif(
    not (HAS_CONDUCTOR and HAS_THINKING and HAS_PROTOCOL),
    reason="full pipeline modules not available",
)
class TestFullPipeline:
    def test_full_cycle_orchestration(self, tmp_path):
        """End-to-end: form committee → select strategy → build plan → retro → principles."""
        # 1. Form committee
        committee = CommitteeFactory.from_template("execution")
        assert len(committee.roles) >= 2

        # 2. Select strategy
        ctx = StrategyContext(
            phase_number=8,
            title="Full Pipeline Test",
            workstreams=[{"id": "WS-1"}, {"id": "WS-2"}, {"id": "WS-3"}],
            committee_roles=committee.role_names(),
        )
        strategy = StrategySelector.recommend(ctx)
        units = strategy.plan(ctx)
        assert len(units) == 3

        # 3. Build phase plan
        runner = CycleRunner(base_dir=tmp_path)
        plan = runner.create_plan(
            phase=8,
            title="Full Pipeline Test",
            milestones=["M-FP"],
            gate_criteria=GateCriteria(min_tests_passed=0, min_test_delta=0),
        )
        for u in units:
            runner.add_workstream(plan, WorkstreamSpec(id=u["id"], title=u["id"], description=""))
            runner.mark_workstream_done(plan, u["id"])
        assert plan.is_gate_ready()

        # 4. Retro + principles
        runner.extract_principles(
            plan,
            ["Parallel execution scales well", "Gate review catches regressions"],
        )
        runner.write_retrospective(plan, "Phase ran smoothly.")
        assert len(plan.principles_extracted) == 2

        # 5. Archive
        from organs.D_Governance.organs.cycle_runner import GateReviewResult

        result = GateReviewResult(
            phase_number=8,
            passed=True,
            tests_passed=200,
            tests_failed=0,
            ruff_errors=0,
            test_delta=20,
        )
        path = runner.archive(plan, result)
        assert path.exists()

    def test_gate_review_and_handoff_chain(self, tmp_path):
        """Gate review passes → handoff created → accepted → principles written."""
        # Gate review
        gate = GateReviewProtocol.standard(phase_number=8)
        results = {item.description: True for item in gate.checklist if item.required}
        gate.run_checks(results)
        assert gate.is_passing()

        # Handoff
        handoff = PhaseHandoffProtocol(
            from_phase=8,
            to_phase=9,
            handoff_items=["conductor/committee.py", "conductor/cycle_runner.py"],
            open_risks=["Integration coverage could expand"],
            test_baseline=200,
        )
        handoff.accept("@CTO")
        assert handoff.accepted

        # Retrospective + principles
        retro = RetrospectiveProtocol(
            phase_number=8,
            went_well=["All tests passed"],
            went_poorly=["Some flakiness"],
            surprising=["Performance improved"],
            principles=["Handoff protocol formalises phase transitions"],
        )
        proto = PrincipleExtractionProtocol(source_retro=retro, target_file="AGENTS.md")
        principles_path = proto.apply(base_dir=tmp_path)
        assert "Handoff protocol formalises phase transitions" in principles_path.read_text()

    def test_thinking_path_integrated_into_committee_decision(self):
        """Committee selects a thinking path appropriate to an architectural decision."""
        paths = ThinkingPathLibrary.for_context("architectural")
        # Should find at least one path relevant to architecture
        assert len(paths) >= 1
        path = paths[0]
        # The path should be renderable
        rendered = path.render_full_prompt("Should we refactor the conductor pipeline?")
        assert len(rendered) > 50
