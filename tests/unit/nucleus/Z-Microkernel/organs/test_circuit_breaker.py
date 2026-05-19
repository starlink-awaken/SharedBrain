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
# Test Circuit Breaker ≡ Test
# 内涵 ≝ {Test, Circuit, Breaker}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCircuitBreaker)}
# 功能 ⊢ {Test_Circuit, Circuit_Breaker, Breaker_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import time
from unittest.mock import patch

import pytest

from nucleus.Z_Microkernel.organs.circuit_breaker import (
    CircuitBreaker,
    CircuitConfig,
    CircuitOpenError,
    CircuitState,
)


@pytest.fixture()
def breaker() -> CircuitBreaker:
    return CircuitBreaker(
        name="test",
        config=CircuitConfig(
            failure_threshold=3,
            recovery_timeout=1.0,
            half_open_max_calls=1,
            success_threshold=2,
        ),
    )


class TestCircuitBreaker:
    def test_initial_state_closed(self, breaker: CircuitBreaker) -> None:
        assert breaker.get_state() == CircuitState.CLOSED

    def test_successful_call(self, breaker: CircuitBreaker) -> None:
        result = breaker.call(lambda: 42)
        assert result == 42
        assert breaker.get_state() == CircuitState.CLOSED

    def test_failure_below_threshold(self, breaker: CircuitBreaker) -> None:
        for _ in range(2):
            with pytest.raises(ValueError):
                breaker.call(self._failing_fn)
        assert breaker.get_state() == CircuitState.CLOSED

    def test_opens_at_threshold(self, breaker: CircuitBreaker) -> None:
        for _ in range(3):
            with pytest.raises(ValueError):
                breaker.call(self._failing_fn)
        assert breaker.get_state() == CircuitState.OPEN

    def test_open_rejects_calls(self, breaker: CircuitBreaker) -> None:
        self._trip(breaker)
        with pytest.raises(CircuitOpenError):
            breaker.call(lambda: 1)

    def test_transitions_to_half_open(self, breaker: CircuitBreaker) -> None:
        self._trip(breaker)
        with patch("nucleus.Z_Microkernel.organs.circuit_breaker.time") as mock_time:
            mock_time.time.return_value = time.time() + 2.0
            assert breaker.get_state() == CircuitState.HALF_OPEN

    def test_half_open_success_closes(self, breaker: CircuitBreaker) -> None:
        breaker_2 = CircuitBreaker(
            name="t2",
            config=CircuitConfig(
                failure_threshold=3,
                recovery_timeout=0.0,
                half_open_max_calls=3,
                success_threshold=2,
            ),
        )
        self._trip(breaker_2)
        breaker_2.call(lambda: 1)
        assert breaker_2.get_state() == CircuitState.HALF_OPEN
        breaker_2.call(lambda: 1)
        assert breaker_2.get_state() == CircuitState.CLOSED

    def test_half_open_failure_reopens(self, breaker: CircuitBreaker) -> None:
        b = CircuitBreaker(
            name="t3",
            config=CircuitConfig(
                failure_threshold=3,
                recovery_timeout=0.0,
                half_open_max_calls=2,
                success_threshold=2,
            ),
        )
        self._trip(b)
        with pytest.raises(ValueError):
            b.call(self._failing_fn)
        # After failure in HALF_OPEN, internal state is OPEN
        assert b._state == CircuitState.OPEN

    def test_reset(self, breaker: CircuitBreaker) -> None:
        self._trip(breaker)
        breaker.reset()
        assert breaker.get_state() == CircuitState.CLOSED
        assert breaker.call(lambda: 99) == 99

    def test_force_open(self, breaker: CircuitBreaker) -> None:
        breaker.force_open()
        assert breaker.get_state() == CircuitState.OPEN

    def test_force_close(self, breaker: CircuitBreaker) -> None:
        self._trip(breaker)
        breaker.force_close()
        assert breaker.get_state() == CircuitState.CLOSED

    def test_metrics(self, breaker: CircuitBreaker) -> None:
        breaker.call(lambda: 1)
        metrics = breaker.get_metrics()
        assert metrics["name"] == "test"
        assert metrics["total_successes"] == 1
        assert metrics["total_failures"] == 0
        assert len(metrics["state_history"]) >= 1

    def test_success_resets_failure_count(self, breaker: CircuitBreaker) -> None:
        with pytest.raises(ValueError):
            breaker.call(self._failing_fn)
        with pytest.raises(ValueError):
            breaker.call(self._failing_fn)
        breaker.call(lambda: 1)
        with pytest.raises(ValueError):
            breaker.call(self._failing_fn)
        with pytest.raises(ValueError):
            breaker.call(self._failing_fn)
        assert breaker.get_state() == CircuitState.CLOSED

    def test_half_open_call_limit(self) -> None:
        b = CircuitBreaker(
            name="limit",
            config=CircuitConfig(
                failure_threshold=1,
                recovery_timeout=0.0,
                half_open_max_calls=1,
                success_threshold=1,
            ),
        )
        with pytest.raises(ValueError):
            b.call(self._failing_fn)
        assert b.get_state() == CircuitState.HALF_OPEN
        b.call(lambda: 1)
        assert b.get_state() == CircuitState.CLOSED

    # -- helpers --

    @staticmethod
    def _failing_fn() -> None:
        raise ValueError("boom")

    @staticmethod
    def _trip(b: CircuitBreaker) -> None:
        for _ in range(b.config.failure_threshold):
            with pytest.raises(ValueError):
                b.call(TestCircuitBreaker._failing_fn)
