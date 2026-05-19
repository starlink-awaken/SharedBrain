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
# Test Evolution Engine Impl ≡ Test
# 内涵 ≝ {Test, Evolution, Engine, Impl}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestEvolutionEngineImpl)}
# 功能 ⊢ {Test_Evolution, Evolution_Engine, Engine_Init}
# =============================================================================

# ---
# domain: Z-Genesis
# layer: test
# status: active
# ---
"""Tests for Z-Genesis EvolutionEngine implementation."""

import asyncio
import time

from nucleus.Z_Genesis.engine.evolution_engine_impl import EvolutionEngine
from nucleus.Z_Genesis.interfaces.evolution_engine import (
    EvolutionReport,
    Improvement,
    Outcome,
)


def _run(coro):
    return asyncio.run(coro)


def _make_outcome(action: str, success: bool, result: object = None) -> Outcome:
    return Outcome(
        action=action,
        result=result if result is not None else success,
        timestamp=time.time(),
        context={"success": success},
    )


async def _observe_many(engine, outcomes):
    for o in outcomes:
        await engine.observe(o)


class TestObserve:
    def test_observe_records_outcome(self):
        engine = EvolutionEngine()
        _run(engine.observe(_make_outcome("deploy", True)))
        assert len(engine._outcomes) == 1

    def test_observe_multiple(self):
        engine = EvolutionEngine()
        _run(_observe_many(engine, [_make_outcome(f"a{i}", True) for i in range(5)]))
        assert len(engine._outcomes) == 5


class TestAnalyze:
    def test_no_outcomes_no_improvements(self):
        engine = EvolutionEngine()
        assert _run(engine.analyze()) == []

    def test_all_success_no_improvements(self):
        engine = EvolutionEngine()

        async def _go():
            for _ in range(5):
                await engine.observe(_make_outcome("build", True))
            return await engine.analyze()

        assert _run(_go()) == []

    def test_below_threshold_proposes_improvement(self):
        engine = EvolutionEngine()

        async def _go():
            for _ in range(3):
                await engine.observe(_make_outcome("deploy", False))
            await engine.observe(_make_outcome("deploy", True))
            return await engine.analyze()

        result = _run(_go())
        assert len(result) == 1
        assert result[0].target_path == "deploy"
        assert result[0].change_type == "refactor"

    def test_improvements_sorted_by_confidence(self):
        engine = EvolutionEngine()

        async def _go():
            await engine.observe(_make_outcome("a", False))
            await engine.observe(_make_outcome("b", True))
            await engine.observe(_make_outcome("b", False))
            return await engine.analyze()

        result = _run(_go())
        assert len(result) == 2
        assert result[0].confidence >= result[1].confidence

    def test_custom_threshold(self):
        engine = EvolutionEngine(config={"success_threshold": 0.5})

        async def _go():
            for _ in range(3):
                await engine.observe(_make_outcome("test", True))
            for _ in range(2):
                await engine.observe(_make_outcome("test", False))
            return await engine.analyze()

        assert _run(_go()) == []


class TestApply:
    def test_apply_returns_true(self):
        engine = EvolutionEngine()
        imp = Improvement(
            description="fix",
            target_path="deploy",
            change_type="patch",
            confidence=0.9,
        )
        assert _run(engine.apply(imp)) is True

    def test_apply_tracks_accepted(self):
        engine = EvolutionEngine()

        async def _go():
            for i in range(3):
                await engine.apply(
                    Improvement(
                        description=f"fix-{i}",
                        target_path="x",
                        change_type="config",
                        confidence=0.5,
                    )
                )

        _run(_go())
        assert len(engine._applied) == 3


class TestReport:
    def test_report_empty(self):
        engine = EvolutionEngine()
        report = _run(engine.report())
        assert isinstance(report, EvolutionReport)
        assert report.outcomes_analyzed == 0
        assert report.improvements_proposed == 0

    def test_report_after_cycle(self):
        engine = EvolutionEngine()

        async def _go():
            await engine.observe(_make_outcome("x", False))
            await engine.analyze()
            return await engine.report()

        report = _run(_go())
        assert report.outcomes_analyzed == 1
        assert report.improvements_proposed >= 1
        assert report.cycle_id == engine.get_cycle_id()


class TestCycleManagement:
    def test_get_cycle_id(self):
        engine = EvolutionEngine()
        cid = engine.get_cycle_id()
        assert isinstance(cid, str) and len(cid) == 12

    def test_reset_cycle_changes_id(self):
        engine = EvolutionEngine()
        old = engine.get_cycle_id()
        new = engine.reset_cycle()
        assert old != new
        assert engine.get_cycle_id() == new

    def test_reset_clears_state(self):
        engine = EvolutionEngine()

        async def _go():
            await engine.observe(_make_outcome("x", True))
            engine.reset_cycle()
            return await engine.report()

        report = _run(_go())
        assert report.outcomes_analyzed == 0
