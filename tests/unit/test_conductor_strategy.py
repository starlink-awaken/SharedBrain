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
# Test Conductor Strategy ≡ Test
# 内涵 ≝ {Test, Conductor, Strategy}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestConductorStrategy)}
# 功能 ⊢ {Test_Conductor, Conductor_Strategy, Strategy_Init}
# =============================================================================

"""Unit tests for conductor/execution_strategy.py (WS-β)."""


from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from pathlib import Path

import pytest

from organs.D_Governance.organs.execution_strategy import (
    AgileSprintStrategy,
    DebateCouncilStrategy,
    ExecutionStrategy,
    HarnessEvaluationStrategy,
    ParallelWorkstreamStrategy,
    StrategyContext,
    StrategyMode,
    StrategyResult,
    StrategySelector,
    SwarmStrategy,
    WaterfallStrategy,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _ctx(
    workstreams: list[dict] | None = None,
    committee_roles: list[str] | None = None,
    constraints: dict | None = None,
) -> StrategyContext:
    return StrategyContext(
        phase_number=1,
        title="Test Phase",
        workstreams=workstreams or [],
        committee_roles=committee_roles or ["arch", "eng", "qa"],
        constraints=constraints or {},
    )


WS_NO_DEPS = [
    {"id": "ws-a", "name": "Alpha"},
    {"id": "ws-b", "name": "Beta"},
    {"id": "ws-c", "name": "Gamma"},
]

WS_WITH_DEPS = [
    {"id": "ws-a", "name": "Alpha", "depends_on": []},
    {"id": "ws-b", "name": "Beta", "depends_on": ["ws-a"]},
    {"id": "ws-c", "name": "Gamma", "depends_on": ["ws-b"]},
]


# ---------------------------------------------------------------------------
# TestStrategyMode
# ---------------------------------------------------------------------------


class TestStrategyMode:
    def test_all_modes_unique(self) -> None:
        values = [m.value for m in StrategyMode]
        assert len(values) == len(set(values)), "StrategyMode values must be unique"

    def test_all_six_modes_defined(self) -> None:
        expected = {
            "parallel_workstream",
            "waterfall",
            "agile_sprint",
            "swarm",
            "debate_council",
            "harness_eval",
        }
        assert {m.value for m in StrategyMode} == expected

    def test_mode_is_str_enum(self) -> None:
        assert isinstance(StrategyMode.PARALLEL_WORKSTREAM, str)


# ---------------------------------------------------------------------------
# TestParallelWorkstreamStrategy
# ---------------------------------------------------------------------------


class TestParallelWorkstreamStrategy:
    def test_plan_returns_all_workstreams(self) -> None:
        s = ParallelWorkstreamStrategy()
        ctx = _ctx(workstreams=WS_NO_DEPS)
        units = s.plan(ctx)
        assert len(units) == 3

    def test_plan_adds_batch_key(self) -> None:
        s = ParallelWorkstreamStrategy(max_parallel=2)
        ctx = _ctx(workstreams=WS_NO_DEPS)
        units = s.plan(ctx)
        batches = {u["batch"] for u in units}
        assert 0 in batches

    def test_plan_respects_max_parallel_batching(self) -> None:
        s = ParallelWorkstreamStrategy(max_parallel=2)
        ctx = _ctx(workstreams=WS_NO_DEPS)  # 3 items
        units = s.plan(ctx)
        # first 2 → batch 0, third → batch 1
        assert units[0]["batch"] == 0
        assert units[1]["batch"] == 0
        assert units[2]["batch"] == 1

    def test_recommend_high_for_no_deps(self) -> None:
        s = ParallelWorkstreamStrategy()
        score = s.recommend_for(_ctx(workstreams=WS_NO_DEPS))
        assert score >= 0.85

    def test_recommend_lower_for_deps(self) -> None:
        s = ParallelWorkstreamStrategy()
        no_deps_score = s.recommend_for(_ctx(workstreams=WS_NO_DEPS))
        deps_score = s.recommend_for(_ctx(workstreams=WS_WITH_DEPS))
        assert deps_score < no_deps_score

    def test_describe_mentions_parallel(self) -> None:
        desc = ParallelWorkstreamStrategy().describe()
        assert "parallel" in desc.lower() or "Parallel" in desc

    def test_dry_run_returns_strategy_result(self) -> None:
        s = ParallelWorkstreamStrategy()
        ctx = _ctx(workstreams=WS_NO_DEPS)
        result = s.execute_dry_run(ctx)
        assert isinstance(result, StrategyResult)
        assert result.workstreams_dispatched == 3
        assert result.workstreams_completed == 0
        assert result.mode == StrategyMode.PARALLEL_WORKSTREAM

    def test_dry_run_elapsed_is_nonnegative(self) -> None:
        result = ParallelWorkstreamStrategy().execute_dry_run(_ctx(workstreams=WS_NO_DEPS))
        assert result.elapsed_s >= 0


# ---------------------------------------------------------------------------
# TestWaterfallStrategy
# ---------------------------------------------------------------------------


class TestWaterfallStrategy:
    def test_plan_returns_all_workstreams(self) -> None:
        s = WaterfallStrategy()
        units = s.plan(_ctx(workstreams=WS_WITH_DEPS))
        assert len(units) == 3

    def test_plan_orders_by_deps(self) -> None:
        s = WaterfallStrategy()
        units = s.plan(_ctx(workstreams=WS_WITH_DEPS))
        # ws-a has no deps → must appear in stage 0
        stage_for_a = next(u["stage"] for u in units if u.get("id") == "ws-a")
        stage_for_b = next(u["stage"] for u in units if u.get("id") == "ws-b")
        stage_for_c = next(u["stage"] for u in units if u.get("id") == "ws-c")
        assert stage_for_a < stage_for_b < stage_for_c

    def test_gate_before_next_set(self) -> None:
        units = WaterfallStrategy().plan(_ctx(workstreams=WS_WITH_DEPS))
        assert all(u.get("gate_before_next") is True for u in units)

    def test_recommend_higher_for_deps(self) -> None:
        s = WaterfallStrategy()
        no_deps_score = s.recommend_for(_ctx(workstreams=WS_NO_DEPS))
        deps_score = s.recommend_for(_ctx(workstreams=WS_WITH_DEPS))
        assert deps_score >= no_deps_score

    def test_plan_no_deps_still_works(self) -> None:
        units = WaterfallStrategy().plan(_ctx(workstreams=WS_NO_DEPS))
        assert len(units) == 3

    def test_describe_mentions_gate(self) -> None:
        desc = WaterfallStrategy().describe()
        assert "gate" in desc.lower()


# ---------------------------------------------------------------------------
# TestAgileSprintStrategy
# ---------------------------------------------------------------------------


class TestAgileSprintStrategy:
    def _ws_with_priority(self) -> list[dict]:
        return [{"id": f"ws-{i}", "name": f"WS {i}", "priority": 10 - i} for i in range(6)]

    def test_plan_groups_by_sprint_capacity(self) -> None:
        s = AgileSprintStrategy(sprint_capacity=2)
        units = s.plan(_ctx(workstreams=self._ws_with_priority()))
        assert len(units) == 6

    def test_sprint_numbers_assigned(self) -> None:
        s = AgileSprintStrategy(sprint_capacity=2)
        units = s.plan(_ctx(workstreams=self._ws_with_priority()))
        sprints = {u["sprint"] for u in units}
        assert sprints == {1, 2, 3}

    def test_sprint_one_has_capacity_items(self) -> None:
        s = AgileSprintStrategy(sprint_capacity=3)
        units = s.plan(_ctx(workstreams=self._ws_with_priority()))
        sprint1 = [u for u in units if u["sprint"] == 1]
        assert len(sprint1) == 3

    def test_recommend_high_for_large_backlog(self) -> None:
        ws = [{"id": f"ws-{i}"} for i in range(8)]
        score = AgileSprintStrategy().recommend_for(_ctx(workstreams=ws))
        assert score >= 0.65

    def test_recommend_lower_for_small_backlog(self) -> None:
        ws = [{"id": f"ws-{i}"} for i in range(3)]
        score = AgileSprintStrategy().recommend_for(_ctx(workstreams=ws))
        assert score <= 0.5

    def test_describe_mentions_sprint(self) -> None:
        desc = AgileSprintStrategy().describe()
        assert "sprint" in desc.lower() or "Sprint" in desc


# ---------------------------------------------------------------------------
# TestSwarmStrategy
# ---------------------------------------------------------------------------


class TestSwarmStrategy:
    def test_plan_returns_all_workstreams(self) -> None:
        units = SwarmStrategy().plan(_ctx(workstreams=WS_NO_DEPS))
        assert len(units) == 3

    def test_coordinator_assigned_to_first(self) -> None:
        units = SwarmStrategy().plan(_ctx(workstreams=WS_NO_DEPS))
        assert units[0]["coordinator"] is True

    def test_non_first_not_coordinator(self) -> None:
        units = SwarmStrategy().plan(_ctx(workstreams=WS_NO_DEPS))
        for unit in units[1:]:
            assert unit["coordinator"] is False

    def test_swarm_index_assigned(self) -> None:
        units = SwarmStrategy().plan(_ctx(workstreams=WS_NO_DEPS))
        assert [u["swarm_index"] for u in units] == [0, 1, 2]

    def test_recommend_high_when_exploratory(self) -> None:
        score = SwarmStrategy().recommend_for(_ctx(constraints={"exploratory": True}))
        assert score >= 0.75

    def test_recommend_low_when_not_exploratory(self) -> None:
        score = SwarmStrategy().recommend_for(_ctx(constraints={"exploratory": False}))
        assert score <= 0.3

    def test_describe_mentions_coordinator(self) -> None:
        desc = SwarmStrategy().describe()
        assert "coordinator" in desc.lower()


# ---------------------------------------------------------------------------
# TestDebateCouncilStrategy
# ---------------------------------------------------------------------------


class TestDebateCouncilStrategy:
    def test_plan_creates_rounds(self) -> None:
        s = DebateCouncilStrategy(rounds=3)
        roles = ["arch", "eng", "qa"]
        units = s.plan(_ctx(committee_roles=roles))
        round_nums = {u["round"] for u in units}
        assert round_nums == {1, 2, 3}

    def test_rounds_multiplied_by_roles(self) -> None:
        s = DebateCouncilStrategy(rounds=2)
        roles = ["arch", "eng"]
        units = s.plan(_ctx(committee_roles=roles))
        assert len(units) == 4  # 2 rounds × 2 roles

    def test_each_unit_has_role(self) -> None:
        units = DebateCouncilStrategy().plan(_ctx(committee_roles=["arch", "eng", "qa"]))
        assert all("role" in u for u in units)

    def test_type_field_is_debate(self) -> None:
        units = DebateCouncilStrategy().plan(_ctx(committee_roles=["arch"]))
        assert all(u["type"] == "debate" for u in units)

    def test_recommend_high_when_high_stakes(self) -> None:
        score = DebateCouncilStrategy().recommend_for(_ctx(constraints={"high_stakes": True}))
        assert score >= 0.8

    def test_recommend_low_when_not_high_stakes(self) -> None:
        score = DebateCouncilStrategy().recommend_for(_ctx(constraints={"high_stakes": False}))
        assert score <= 0.2

    def test_describe_mentions_deliberation(self) -> None:
        desc = DebateCouncilStrategy().describe()
        assert "deliberation" in desc.lower() or "Debate" in desc


# ---------------------------------------------------------------------------
# TestHarnessEvaluationStrategy
# ---------------------------------------------------------------------------


class TestHarnessEvaluationStrategy:
    def test_plan_returns_all_workstreams(self) -> None:
        units = HarnessEvaluationStrategy().plan(_ctx(workstreams=WS_NO_DEPS))
        assert len(units) == 3

    def test_harness_flag_set(self) -> None:
        units = HarnessEvaluationStrategy().plan(_ctx(workstreams=WS_NO_DEPS))
        assert all(u["harness"] is True for u in units)

    def test_eval_index_assigned(self) -> None:
        units = HarnessEvaluationStrategy().plan(_ctx(workstreams=WS_NO_DEPS))
        assert [u["eval_index"] for u in units] == [0, 1, 2]

    def test_recommend_high_when_eval_mode(self) -> None:
        score = HarnessEvaluationStrategy().recommend_for(_ctx(constraints={"eval_mode": True}))
        assert score >= 0.7

    def test_recommend_low_when_not_eval_mode(self) -> None:
        score = HarnessEvaluationStrategy().recommend_for(_ctx(constraints={"eval_mode": False}))
        assert score <= 0.15

    def test_describe_mentions_arena(self) -> None:
        desc = HarnessEvaluationStrategy().describe()
        assert "arena" in desc.lower() or "Arena" in desc


# ---------------------------------------------------------------------------
# TestStrategySelector
# ---------------------------------------------------------------------------


class TestStrategySelector:
    def test_recommend_returns_strategy(self) -> None:
        ctx = _ctx(workstreams=WS_NO_DEPS)
        result = StrategySelector.recommend(ctx)
        assert isinstance(result, ExecutionStrategy)

    def test_recommend_parallel_for_no_deps(self) -> None:
        ctx = _ctx(workstreams=WS_NO_DEPS)
        result = StrategySelector.recommend(ctx)
        assert result.mode == StrategyMode.PARALLEL_WORKSTREAM

    def test_recommend_debate_for_high_stakes(self) -> None:
        # Use workstreams with deps so ParallelWorkstream scores lower (0.7),
        # allowing DebateCouncil's high_stakes=True score (0.85) to win.
        ctx = _ctx(workstreams=WS_WITH_DEPS, constraints={"high_stakes": True})
        result = StrategySelector.recommend(ctx)
        assert result.mode == StrategyMode.DEBATE_COUNCIL

    def test_recommend_swarm_for_exploratory(self) -> None:
        # Use workstreams with deps so ParallelWorkstream scores lower (0.7),
        # allowing Swarm's exploratory=True score (0.8) to win.
        ctx = _ctx(workstreams=WS_WITH_DEPS, constraints={"exploratory": True})
        result = StrategySelector.recommend(ctx)
        assert result.mode == StrategyMode.SWARM

    def test_get_by_mode(self) -> None:
        s = StrategySelector.get(StrategyMode.WATERFALL)
        assert s.mode == StrategyMode.WATERFALL

    def test_get_unknown_mode_raises(self) -> None:
        with pytest.raises(ValueError, match="not found"):
            # Pass a string value that doesn't correspond to any strategy
            StrategySelector.get("nonexistent_mode")  # type: ignore[arg-type]

    def test_all_modes_listed(self) -> None:
        modes = StrategySelector.all_modes()
        assert set(modes) == set(StrategyMode)

    def test_all_strategies_count(self) -> None:
        assert len(StrategySelector.ALL_STRATEGIES) == 6

    def test_each_strategy_has_unique_mode(self) -> None:
        modes = [s.mode for s in StrategySelector.ALL_STRATEGIES]
        assert len(modes) == len(set(modes))


class TestTypingContracts:
    def test_strategy_context_coerces_non_dict_items_to_name(self) -> None:
        ctx = _ctx(workstreams=[7, "trace"])  # type: ignore[list-item]
        assert ctx.workstreams == [{"name": "7"}, {"name": "trace"}]

    def test_execution_strategy_source_avoids_bare_dict_annotations(self) -> None:
        source = (
            Path(__file__).resolve().parents[2]
            / "organs/D_Governance/organs/execution/execution_strategy.py"
        ).read_text(encoding="utf-8")
        assert "# type: ignore[type-arg]" not in source
        assert "workstreams: list[dict]" not in source
        assert "constraints: dict = field(default_factory=dict)" not in source
