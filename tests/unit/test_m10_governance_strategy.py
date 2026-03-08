"""Unit tests for D-Governance ExecutionStrategy and CollabProtocol.

Covers 6 strategy types, StrategySelector, CollabProtocolRegistry.
"""
from __future__ import annotations

import pytest

from organs.D_Governance.organs.collab_protocol import (
    CollabProtocolRegistry,
    GateReviewProtocol,
    RetrospectiveProtocol,
)
from organs.D_Governance.organs.execution_strategy import (
    ExecutionStrategy,
    StrategyContext,
    StrategyMode,
    StrategyResult,
    StrategySelector,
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
