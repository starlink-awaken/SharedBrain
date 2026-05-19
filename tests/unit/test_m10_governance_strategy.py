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
# Test M10 Governance Strategy ≡ Test
# 内涵 ≝ {Test, M10, Governance, Strategy}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10GovernanceStrategy)}
# 功能 ⊢ {Test_M10, M10_Governance, Governance_Init}
# =============================================================================

"""Unit tests for D-Governance ExecutionStrategy and CollabProtocol.

Covers 6 strategy types, StrategySelector, CollabProtocolRegistry.
"""


import pytest

from organs.D_Governance.organs.collab_protocol import (
    CollabProtocolRegistry,
    GateReviewProtocol,
    RetrospectiveProtocol,
)
from organs.D_Governance.organs.execution.execution_strategy import _resolve_selector_mode
from organs.D_Governance.organs.execution_strategy import (
    STRATEGY_TYPE_TO_MODE,
    ExecutionStrategy,
    ExecutionStrategyLibrary,
    StrategyContext,
    StrategyMode,
    StrategyResult,
    StrategySelector,
    StrategyType,
)

ALL_STRATEGY_MODES = [
    StrategyMode.PARALLEL_WORKSTREAM,
    StrategyMode.WATERFALL,
    StrategyMode.AGILE_SPRINT,
    StrategyMode.SWARM,
    StrategyMode.DEBATE_COUNCIL,
    StrategyMode.HARNESS_EVAL,
]


class TestStrategyModes:
    def test_six_strategies_in_selector(self) -> None:
        assert len(StrategySelector.ALL_STRATEGIES) == 6

    def test_all_modes_accessible(self) -> None:
        modes = StrategySelector.all_modes()
        assert len(modes) == 6
        for mode in ALL_STRATEGY_MODES:
            assert mode in modes

    @pytest.mark.parametrize("mode", ALL_STRATEGY_MODES)
    def test_get_strategy_by_mode(self, mode: StrategyMode) -> None:
        strategy = StrategySelector.get(mode)
        assert isinstance(strategy, ExecutionStrategy)
        assert strategy.mode == mode

    def test_get_unknown_mode_raises(self) -> None:
        with pytest.raises(ValueError):
            StrategySelector.get("nonexistent_mode")  # type: ignore[arg-type]


class TestStrategyRecommend:
    def _ctx(self, **kwargs: object) -> StrategyContext:
        defaults: dict = {
            "phase_number": 7,
            "title": "Test Phase",
            "workstreams": [],
            "committee_roles": ["@Prime"],
        }
        defaults.update(kwargs)
        return StrategyContext(**defaults)  # type: ignore[arg-type]

    def test_recommend_returns_strategy(self) -> None:
        ctx = self._ctx()
        result = StrategySelector.recommend(ctx)
        assert isinstance(result, ExecutionStrategy)

    def test_parallel_recommended_for_many_tasks(self) -> None:
        ctx = self._ctx(workstreams=[{"id": f"ws-{i}"} for i in range(20)])
        result = StrategySelector.recommend(ctx)
        assert isinstance(result, ExecutionStrategy)

    def test_each_strategy_has_describe(self) -> None:
        for s in StrategySelector.ALL_STRATEGIES:
            desc = s.describe()
            assert isinstance(desc, str)
            assert len(desc) > 0

    def test_dry_run_returns_result(self) -> None:
        ctx = self._ctx()
        for s in StrategySelector.ALL_STRATEGIES:
            result = s.execute_dry_run(ctx)
            assert isinstance(result, StrategyResult)

    def test_get_for_plan_uses_plan_strategy_type(self) -> None:
        plan = ExecutionStrategyLibrary.swarm()
        result = StrategySelector.get_for_plan(plan)
        assert isinstance(result, ExecutionStrategy)
        assert result.mode == StrategyMode.SWARM

    def test_get_for_type_uses_shared_mapping(self) -> None:
        result = StrategySelector.get_for_type(StrategyType.WATERFALL)
        assert isinstance(result, ExecutionStrategy)
        assert result.mode == StrategyMode.WATERFALL

    def test_get_for_type_matches_public_selector_mapping(self) -> None:
        for strategy_type, expected_mode in STRATEGY_TYPE_TO_MODE.items():
            result = StrategySelector.get_for_type(strategy_type)
            assert result.mode == expected_mode

    def test_public_selector_mapping_is_read_only(self) -> None:
        with pytest.raises(TypeError):
            STRATEGY_TYPE_TO_MODE[StrategyType.KANBAN] = StrategyMode.SWARM

    def test_get_for_plan_rejects_unmapped_strategy_type(self) -> None:
        plan = ExecutionStrategyLibrary.kanban()
        with pytest.raises(ValueError, match="does not map to a concrete StrategyMode"):
            StrategySelector.get_for_plan(plan)

    def test_get_for_plan_uses_selector_mode_bridge(self) -> None:
        class _PlanStub:
            strategy_type = StrategyType.KANBAN

            def selector_mode(self) -> StrategyMode | None:
                return StrategyMode.SWARM

        result = StrategySelector.get_for_plan(_PlanStub())

        assert isinstance(result, ExecutionStrategy)
        assert result.mode == StrategyMode.SWARM

    def test_resolve_selector_mode_prefers_plan_bridge(self) -> None:
        class _PlanStub:
            strategy_type = StrategyType.KANBAN

            def selector_mode(self) -> StrategyMode | None:
                return StrategyMode.SWARM

        assert _resolve_selector_mode(_PlanStub()) == StrategyMode.SWARM

    def test_resolve_selector_mode_supports_strategy_type(self) -> None:
        assert _resolve_selector_mode(StrategyType.WATERFALL) == StrategyMode.WATERFALL


class TestCollabProtocolRegistry:
    def test_create_gate_review(self) -> None:
        reg = CollabProtocolRegistry()
        gate = reg.create_gate_review("phase-7")
        assert isinstance(gate, GateReviewProtocol)

    def test_create_retrospective(self) -> None:
        reg = CollabProtocolRegistry()
        retro = reg.create_retrospective("phase-7")
        assert isinstance(retro, RetrospectiveProtocol)

    def test_create_and_get_adr(self) -> None:
        reg = CollabProtocolRegistry()
        adr = reg.create_adr("ADR-100", "Use CQRS")
        fetched = reg.get_adr("ADR-100")
        assert fetched is adr
        assert fetched.title == "Use CQRS"

    def test_get_missing_adr_returns_none(self) -> None:
        reg = CollabProtocolRegistry()
        assert reg.get_adr("ADR-999") is None

    def test_list_adrs_empty(self) -> None:
        reg = CollabProtocolRegistry()
        assert reg.list_adrs() == []

    def test_list_adrs_filtered_by_status(self) -> None:
        reg = CollabProtocolRegistry()
        adr = reg.create_adr("ADR-200", "Event Sourcing")
        adr.accept()
        all_adrs = reg.list_adrs()
        accepted = reg.list_adrs(status="accepted")
        assert len(all_adrs) == 1
        assert len(accepted) == 1


# ===========================================================================
# StrategyContext coercion tests (Fix 2)
# ===========================================================================


class TestStrategyContextCoercion:
    """StrategyContext.__post_init__ auto-coerces workstreams list[str] → list[dict]."""

    def _ctx(self, workstreams: list) -> StrategyContext:
        return StrategyContext(
            phase_number=1,
            title="Coercion Test",
            workstreams=workstreams,
            committee_roles=["@Prime"],
        )

    def test_strategy_context_coerce_str_list(self) -> None:
        """list[str] workstreams are coerced to list[dict] with 'name' key."""
        ctx = self._ctx(["tracing", "metrics"])
        assert ctx.workstreams == [{"name": "tracing"}, {"name": "metrics"}]

    def test_strategy_context_dict_list_unchanged(self) -> None:
        """list[dict] workstreams pass through unchanged."""
        ws = [{"name": "observability", "priority": 1}]
        ctx = self._ctx(ws)
        assert ctx.workstreams == [{"name": "observability", "priority": 1}]

    def test_strategy_selector_recommend_with_str_workstreams(self) -> None:
        """Full round-trip: str workstreams → recommend → no AttributeError."""
        ctx = StrategyContext(
            phase_number=3,
            title="Str Workstream Round-Trip",
            workstreams=["auth", "billing", "notifications"],
            committee_roles=["@Lead"],
        )
        # All strategies iterate workstreams as dicts; this must not raise
        strategy = StrategySelector.recommend(ctx)
        assert isinstance(strategy, ExecutionStrategy)
        plan = strategy.plan(ctx)
        assert isinstance(plan, list)
        # Each plan entry is a dict; name key was coerced from str
        for entry in plan:
            assert isinstance(entry, dict)
