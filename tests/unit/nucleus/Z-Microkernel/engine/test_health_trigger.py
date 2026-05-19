from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Summary: Focused regressions for HealthThresholdTrigger monitoring behavior.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Health Trigger ≡ Test
# 内涵 ≝ {Test, Health, Trigger}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHealthTrigger)}
# 功能 ⊢ {Test_Health, Health_Trigger, Trigger_Init}
# =============================================================================



import pytest

import nucleus.Z_Microkernel.engine.health_trigger as health_trigger_mod
from nucleus.Z_Microkernel.engine.health_trigger import HealthThresholdTrigger


class _FakeOracle:
    def __init__(
        self,
        *,
        score: float = 0.2,
        report: list[dict[str, object]] | None = None,
        score_error: Exception | None = None,
    ) -> None:
        self._score = score
        self._report = report if report is not None else [{"endpoint": "bos://x", "p99": 1500}]
        self._score_error = score_error

    def get_system_health_score(self) -> float:
        if self._score_error is not None:
            raise self._score_error
        return self._score

    def get_slo_report(self) -> list[dict[str, object]]:
        return self._report


@pytest.mark.asyncio
async def test_trigger_invokes_handler_when_threshold_breached(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(health_trigger_mod, "MetricsOracle", lambda: _FakeOracle())

    trigger = HealthThresholdTrigger(threshold=0.8, check_interval=0.0)
    calls: list[tuple[float, dict[str, object]]] = []

    def _handler(score: float, context: dict[str, object]) -> None:
        calls.append((score, context))
        trigger.stop()

    async def _sleep(_interval: float) -> None:
        return None

    monkeypatch.setattr(health_trigger_mod.asyncio, "sleep", _sleep)
    trigger.add_handler(_handler)

    await trigger.start()

    assert len(calls) == 1
    assert calls[0][0] == 0.2
    assert calls[0][1]["slo_report"] == [{"endpoint": "bos://x", "p99": 1500}]


@pytest.mark.asyncio
async def test_trigger_bubbles_unexpected_handler_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(health_trigger_mod, "MetricsOracle", lambda: _FakeOracle())
    trigger = HealthThresholdTrigger(threshold=0.8, check_interval=0.0)

    def _boom(_score: float, _context: dict[str, object]) -> None:
        raise RuntimeError("handler boom")

    async def _unexpected_sleep(_interval: float) -> None:
        raise AssertionError("sleep should not be reached when handler errors")

    monkeypatch.setattr(health_trigger_mod.asyncio, "sleep", _unexpected_sleep)
    trigger.add_handler(_boom)

    with pytest.raises(RuntimeError, match="handler boom"):
        await trigger.start()


@pytest.mark.asyncio
async def test_trigger_bubbles_unexpected_oracle_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        health_trigger_mod,
        "MetricsOracle",
        lambda: _FakeOracle(score_error=RuntimeError("oracle boom")),
    )
    trigger = HealthThresholdTrigger(threshold=0.8, check_interval=0.0)

    async def _unexpected_sleep(_interval: float) -> None:
        raise AssertionError("sleep should not be reached when oracle errors")

    monkeypatch.setattr(health_trigger_mod.asyncio, "sleep", _unexpected_sleep)
    with pytest.raises(RuntimeError, match="oracle boom"):
        await trigger.start()
