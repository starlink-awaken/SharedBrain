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
# Test P7 Strategies ≡ Test
# 内涵 ≝ {Test, P7, Strategies}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestP7Strategies)}
# 功能 ⊢ {Test_P7, P7_Strategies, Strategies_Init}
# =============================================================================

"""Tests for Workstream C: Execution Strategy Library + Thinking Path Library.

≥ 20 tests covering nucleus/governance/execution_strategy.py
and nucleus/governance/thinking_paths.py.
"""


from organs.D_Governance.organs.execution_strategy import (
    STRATEGY_TYPE_TO_MODE,
    ExecutionStrategyLibrary,
    OrgForm,
    StrategyMode,
    StrategyType,
)
from organs.D_Governance.organs.thinking_paths import (
    ThinkingMode,
    ThinkingPathLibrary,
)

# ---------------------------------------------------------------------------
# TestExecutionStrategy
# ---------------------------------------------------------------------------


class TestExecutionStrategy:
    def test_parallel_workstream_is_parallel(self):
        """ParallelWorkstream has max_parallel > 1 → is_parallel() == True."""
        s = ExecutionStrategyLibrary.parallel_workstream()
        assert s.is_parallel() is True

    def test_agile_sprint_default_sprint_days(self):
        """Default agile_sprint uses sprint_duration_days == 7."""
        s = ExecutionStrategyLibrary.agile_sprint()
        assert s.config.sprint_duration_days == 7

    def test_agile_sprint_custom_sprint_days(self):
        """agile_sprint(14) respects the supplied duration."""
        s = ExecutionStrategyLibrary.agile_sprint(sprint_days=14)
        assert s.config.sprint_duration_days == 14
        assert "14d" in s.name

    def test_kanban_wip_limit(self):
        """Kanban strategy sets wip_limit == 3."""
        s = ExecutionStrategyLibrary.kanban()
        assert s.config.wip_limit == 3

    def test_kanban_no_gate_review(self):
        """Kanban does not require gate review (continuous flow)."""
        s = ExecutionStrategyLibrary.kanban()
        assert s.config.gate_review_required is False

    def test_waterfall_max_parallel_1(self):
        """Waterfall is strictly sequential → max_parallel == 1."""
        s = ExecutionStrategyLibrary.waterfall()
        assert s.config.max_parallel == 1

    def test_waterfall_is_not_parallel(self):
        """Waterfall has max_parallel == 1 → is_parallel() == False."""
        s = ExecutionStrategyLibrary.waterfall()
        assert s.is_parallel() is False

    def test_waterfall_org_form_hierarchical(self):
        """Waterfall uses HIERARCHICAL org form."""
        s = ExecutionStrategyLibrary.waterfall()
        assert s.config.org_form == OrgForm.HIERARCHICAL

    def test_swarm_max_parallel_high(self):
        """Swarm concentrates resources → max_parallel == 8."""
        s = ExecutionStrategyLibrary.swarm()
        assert s.config.max_parallel == 8

    def test_swarm_target_metadata(self):
        """Swarm stores optional target in metadata."""
        s = ExecutionStrategyLibrary.swarm(target="prod-outage-2024")
        assert s.metadata["target"] == "prod-outage-2024"

    def test_all_strategies_count(self):
        """Library returns exactly 6 strategies."""
        strategies = ExecutionStrategyLibrary.all_strategies()
        assert len(strategies) == 6

    def test_all_strategies_unique_types(self):
        """Each strategy has a distinct StrategyType."""
        types = [s.strategy_type for s in ExecutionStrategyLibrary.all_strategies()]
        assert len(set(types)) == len(types)

    def test_recommend_blocker_returns_swarm(self):
        s = ExecutionStrategyLibrary.recommend({"critical_blocker": True})
        assert s.strategy_type == StrategyType.SWARM

    def test_recommend_compliance_returns_waterfall(self):
        s = ExecutionStrategyLibrary.recommend({"compliance_required": True})
        assert s.strategy_type == StrategyType.WATERFALL

    def test_recommend_maintenance_returns_kanban(self):
        s = ExecutionStrategyLibrary.recommend({"maintenance_mode": True})
        assert s.strategy_type == StrategyType.KANBAN

    def test_recommend_uncertain_returns_agile(self):
        s = ExecutionStrategyLibrary.recommend({"uncertain_requirements": True})
        assert s.strategy_type == StrategyType.AGILE_SPRINT

    def test_recommend_long_project_returns_adaptive(self):
        s = ExecutionStrategyLibrary.recommend({"long_project": True})
        assert s.strategy_type == StrategyType.ADAPTIVE

    def test_recommend_default_returns_parallel(self):
        """No constraints → default parallel workstream."""
        s = ExecutionStrategyLibrary.recommend({})
        assert s.strategy_type == StrategyType.PARALLEL_WORKSTREAM

    def test_recommend_blocker_takes_priority_over_compliance(self):
        """critical_blocker beats compliance_required in priority order."""
        s = ExecutionStrategyLibrary.recommend(
            {"critical_blocker": True, "compliance_required": True}
        )
        assert s.strategy_type == StrategyType.SWARM

    def test_from_name_parallel(self):
        s = ExecutionStrategyLibrary.from_name("parallel_workstream")
        assert s is not None
        assert s.strategy_type == StrategyType.PARALLEL_WORKSTREAM

    def test_from_name_unknown_returns_none(self):
        assert ExecutionStrategyLibrary.from_name("nonexistent_strategy") is None

    def test_from_name_all_known_names(self):
        """Every documented name resolves to a non-None strategy."""
        names = ["parallel_workstream", "agile_sprint", "kanban", "waterfall", "swarm", "adaptive"]
        for name in names:
            result = ExecutionStrategyLibrary.from_name(name)
            assert result is not None, f"from_name('{name}') returned None"

    def test_selector_mode_for_direct_mappings(self):
        assert (
            ExecutionStrategyLibrary.parallel_workstream().selector_mode()
            == StrategyMode.PARALLEL_WORKSTREAM
        )
        assert ExecutionStrategyLibrary.agile_sprint().selector_mode() == StrategyMode.AGILE_SPRINT
        assert ExecutionStrategyLibrary.waterfall().selector_mode() == StrategyMode.WATERFALL
        assert ExecutionStrategyLibrary.swarm().selector_mode() == StrategyMode.SWARM

    def test_selector_mode_for_library_only_strategies(self):
        assert ExecutionStrategyLibrary.kanban().selector_mode() is None
        assert ExecutionStrategyLibrary.adaptive().selector_mode() is None

    def test_public_selector_mapping_matches_direct_strategy_types(self):
        assert STRATEGY_TYPE_TO_MODE == {
            StrategyType.PARALLEL_WORKSTREAM: StrategyMode.PARALLEL_WORKSTREAM,
            StrategyType.AGILE_SPRINT: StrategyMode.AGILE_SPRINT,
            StrategyType.WATERFALL: StrategyMode.WATERFALL,
            StrategyType.SWARM: StrategyMode.SWARM,
        }

    def test_strategy_summary_contains_name(self):
        s = ExecutionStrategyLibrary.parallel_workstream()
        summary = s.summary()
        assert "Parallel Workstream" in summary

    def test_strategy_summary_contains_org(self):
        s = ExecutionStrategyLibrary.waterfall()
        assert "hierarchical" in s.summary()

    def test_adaptive_phases(self):
        """Adaptive strategy includes a reassess phase."""
        s = ExecutionStrategyLibrary.adaptive()
        assert "reassess" in s.phases

    def test_strategy_type_enum_values(self):
        """StrategyType members have correct string values."""
        assert StrategyType.PARALLEL_WORKSTREAM == "parallel_workstream"
        assert StrategyType.SWARM == "swarm"


# ---------------------------------------------------------------------------
# TestThinkingPath
# ---------------------------------------------------------------------------


class TestThinkingPath:
    def test_first_principles_has_5_steps(self):
        path = ThinkingPathLibrary.first_principles()
        assert len(path.steps) == 5

    def test_council_has_6_perspectives(self):
        path = ThinkingPathLibrary.council()
        assert len(path.steps) == 6

    def test_council_perspectives_non_empty(self):
        """All Council steps carry a perspective label."""
        path = ThinkingPathLibrary.council()
        for step in path.steps:
            assert step.perspective, f"Step {step.step_id} missing perspective"

    def test_red_team_best_for_security(self):
        path = ThinkingPathLibrary.red_team()
        assert any("安全" in item or "security" in item.lower() for item in path.best_for)

    def test_all_paths_count(self):
        """Library returns exactly 7 thinking paths."""
        paths = ThinkingPathLibrary.all_paths()
        assert len(paths) == 7

    def test_all_paths_unique_modes(self):
        """Each path has a distinct ThinkingMode."""
        modes = [p.mode for p in ThinkingPathLibrary.all_paths()]
        assert len(set(modes)) == len(modes)

    def test_recommend_architecture_returns_council(self):
        path = ThinkingPathLibrary.recommend("architecture")
        assert path.mode == ThinkingMode.COUNCIL

    def test_recommend_root_cause_returns_socratic(self):
        path = ThinkingPathLibrary.recommend("root_cause")
        assert path.mode == ThinkingMode.SOCRATIC

    def test_recommend_security_returns_red_team(self):
        path = ThinkingPathLibrary.recommend("security")
        assert path.mode == ThinkingMode.RED_TEAM

    def test_recommend_innovation_returns_first_principles(self):
        path = ThinkingPathLibrary.recommend("innovation")
        assert path.mode == ThinkingMode.FIRST_PRINCIPLES

    def test_recommend_consensus_returns_delphi(self):
        path = ThinkingPathLibrary.recommend("consensus")
        assert path.mode == ThinkingMode.DELPHI

    def test_recommend_summary_returns_synthesis(self):
        path = ThinkingPathLibrary.recommend("summary")
        assert path.mode == ThinkingMode.SYNTHESIS

    def test_recommend_complex_system_returns_systems_thinking(self):
        path = ThinkingPathLibrary.recommend("complex_system")
        assert path.mode == ThinkingMode.SYSTEMS_THINKING

    def test_recommend_unknown_defaults_to_council(self):
        """Unknown problem type falls back to council."""
        path = ThinkingPathLibrary.recommend("mystery_problem")
        assert path.mode == ThinkingMode.COUNCIL

    def test_from_mode_known(self):
        path = ThinkingPathLibrary.from_mode("first_principles")
        assert path is not None
        assert path.mode == ThinkingMode.FIRST_PRINCIPLES

    def test_from_mode_unknown_returns_none(self):
        assert ThinkingPathLibrary.from_mode("quantum_intuition") is None

    def test_from_mode_all_known_modes(self):
        modes = [
            "first_principles",
            "council",
            "red_team",
            "socratic",
            "delphi",
            "synthesis",
            "systems_thinking",
        ]
        for mode in modes:
            result = ThinkingPathLibrary.from_mode(mode)
            assert result is not None, f"from_mode('{mode}') returned None"

    def test_get_step_found(self):
        path = ThinkingPathLibrary.first_principles()
        step = path.get_step("fp-1")
        assert step is not None
        assert step.step_id == "fp-1"

    def test_get_step_not_found(self):
        path = ThinkingPathLibrary.first_principles()
        assert path.get_step("fp-99") is None

    def test_path_summary_contains_steps_count(self):
        path = ThinkingPathLibrary.council()
        assert "6" in path.summary()

    def test_path_summary_contains_name(self):
        path = ThinkingPathLibrary.red_team()
        assert "Red Team" in path.summary()

    def test_delphi_output_formats(self):
        """Delphi steps use list and decision output_format as specified."""
        path = ThinkingPathLibrary.delphi()
        d1 = path.get_step("d-1")
        d6 = path.get_step("d-6")
        assert d1 is not None and d1.output_format == "list"
        assert d6 is not None and d6.output_format == "decision"

    def test_first_principles_duration(self):
        """First Principles takes longer than default (>30 min)."""
        path = ThinkingPathLibrary.first_principles()
        assert path.typical_duration_min > 30

    def test_systems_thinking_step_count(self):
        path = ThinkingPathLibrary.systems_thinking()
        assert len(path.steps) == 6

    def test_thinking_mode_enum_values(self):
        assert ThinkingMode.FIRST_PRINCIPLES == "first_principles"
        assert ThinkingMode.RED_TEAM == "red_team"
