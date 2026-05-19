from __future__ import annotations

"""
---
Type: Tests
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: L3
Summary: Unit tests for ExponentialBackoff LLM retry strategy.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Llm Retry ≡ Test
# 内涵 ≝ {Test, Llm, Retry}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestLlmRetry)}
# 功能 ⊢ {Test_Llm, Llm_Retry, Retry_Init}
# =============================================================================



from unittest.mock import patch

import pytest

from organs.D_Immunity.organs.llm_retry import ExponentialBackoff, with_llm_retry

# ===========================================================================
# delay_for() — progression and jitter bounds
# ===========================================================================


class TestDelayFor:
    """ExponentialBackoff.delay_for() produces correct base delays and jitter."""

    def test_delay_attempt0_base_2s(self) -> None:
        """Attempt 0 uses base_delay * 2^0 = base_delay before jitter."""
        eb = ExponentialBackoff(base_delay=2.0, jitter_factor=0.0)
        assert eb.delay_for(0) == pytest.approx(2.0)

    def test_delay_attempt1_base_4s(self) -> None:
        """Attempt 1 uses base_delay * 2^1 = 4s before jitter."""
        eb = ExponentialBackoff(base_delay=2.0, jitter_factor=0.0)
        assert eb.delay_for(1) == pytest.approx(4.0)

    def test_delay_attempt2_base_8s(self) -> None:
        """Attempt 2 uses base_delay * 2^2 = 8s before jitter."""
        eb = ExponentialBackoff(base_delay=2.0, jitter_factor=0.0)
        assert eb.delay_for(2) == pytest.approx(8.0)

    def test_delay_progression_doubles(self) -> None:
        """Each attempt doubles the previous base delay."""
        eb = ExponentialBackoff(base_delay=1.0, jitter_factor=0.0)
        delays = [eb.delay_for(i) for i in range(5)]
        for i in range(4):
            assert delays[i + 1] == pytest.approx(delays[i] * 2)

    def test_delay_capped_at_max_delay(self) -> None:
        """delay_for() never exceeds max_delay even for large attempt indices."""
        eb = ExponentialBackoff(base_delay=2.0, max_delay=10.0, jitter_factor=0.0)
        # Attempt 10: 2 * 2^10 = 2048s >> max_delay
        assert eb.delay_for(10) == pytest.approx(10.0)

    def test_jitter_within_20_percent_bounds(self) -> None:
        """With 20% jitter, delay stays within ±20% of capped base."""
        eb = ExponentialBackoff(base_delay=2.0, jitter_factor=0.2)
        base = 2.0  # attempt 0, no cap
        samples = [eb.delay_for(0) for _ in range(200)]
        for s in samples:
            assert base * 0.8 - 0.001 <= s <= base * 1.2 + 0.001, (
                f"Sample {s} outside [{base * 0.8}, {base * 1.2}]"
            )

    def test_jitter_produces_variation(self) -> None:
        """Jitter causes different delays across calls (not all identical)."""
        eb = ExponentialBackoff(base_delay=2.0, jitter_factor=0.2)
        samples = {eb.delay_for(0) for _ in range(50)}
        assert len(samples) > 1, "Jitter should produce variation"

    def test_delay_never_negative(self) -> None:
        """delay_for() always returns a non-negative value."""
        eb = ExponentialBackoff(base_delay=0.001, jitter_factor=0.99)
        for attempt in range(10):
            assert eb.delay_for(attempt) >= 0.0


# ===========================================================================
# Retry behaviour — success, retry, failure
# ===========================================================================


class TestRetryBehaviour:
    """ExponentialBackoff retry logic: succeed, retry, exhaust."""

    def test_successful_call_on_first_try(self) -> None:
        """Function that succeeds immediately is not retried."""
        eb = ExponentialBackoff(max_retries=3, base_delay=0.0)
        call_count = 0

        @eb
        def fn() -> str:
            nonlocal call_count
            call_count += 1
            return "ok"

        result = fn()
        assert result == "ok"
        assert call_count == 1

    def test_retry_on_transient_then_success(self) -> None:
        """Function that fails once then succeeds retries and returns result."""
        eb = ExponentialBackoff(max_retries=3, base_delay=0.0)
        call_count = 0

        @eb
        def fn() -> str:
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise ConnectionError("transient")
            return "recovered"

        result = fn()
        assert result == "recovered"
        assert call_count == 2

    def test_raises_after_max_retries_exceeded(self) -> None:
        """RuntimeError is raised when all retries are exhausted."""
        eb = ExponentialBackoff(max_retries=2, base_delay=0.0)

        @eb
        def always_fails() -> None:
            raise ConnectionError("always fails")

        with pytest.raises(RuntimeError, match="LLM call failed after 2 retries"):
            always_fails()

    def test_total_calls_equals_max_retries_plus_one(self) -> None:
        """Total call count = max_retries + 1 (first attempt + retries)."""
        max_retries = 3
        eb = ExponentialBackoff(max_retries=max_retries, base_delay=0.0)
        call_count = 0

        @eb
        def always_fails() -> None:
            nonlocal call_count
            call_count += 1
            raise ConnectionError("fail")

        with pytest.raises(RuntimeError):
            always_fails()

        assert call_count == max_retries + 1

    def test_original_exception_chained(self) -> None:
        """RuntimeError.__cause__ is the last retryable exception."""
        eb = ExponentialBackoff(max_retries=1, base_delay=0.0)

        @eb
        def fn() -> None:
            raise TimeoutError("timed out")

        with pytest.raises(RuntimeError) as exc_info:
            fn()

        assert isinstance(exc_info.value.__cause__, TimeoutError)

    def test_non_retryable_exception_propagates_immediately(self) -> None:
        """Exception types not in retryable_exceptions propagate without retry."""
        eb = ExponentialBackoff(max_retries=3, base_delay=0.0)
        call_count = 0

        @eb
        def fn() -> None:
            nonlocal call_count
            call_count += 1
            raise ValueError("not retryable")

        with pytest.raises(ValueError):
            fn()

        assert call_count == 1, "Should not retry on non-retryable exception"

    def test_custom_retryable_exceptions(self) -> None:
        """Custom exception types trigger retries when configured."""

        class CustomAPIError(Exception):
            pass

        eb = ExponentialBackoff(
            max_retries=2,
            base_delay=0.0,
            retryable_exceptions=(CustomAPIError,),
        )
        call_count = 0

        @eb
        def fn() -> None:
            nonlocal call_count
            call_count += 1
            raise CustomAPIError("rate limited")

        with pytest.raises(RuntimeError):
            fn()

        assert call_count == 3  # 1 initial + 2 retries

    def test_decorator_preserves_function_metadata(self) -> None:
        """@ExponentialBackoff preserves __name__ and __doc__ via functools.wraps."""
        eb = ExponentialBackoff(max_retries=1, base_delay=0.0)

        @eb
        def my_llm_call() -> str:
            """Call the LLM."""
            return "result"

        assert my_llm_call.__name__ == "my_llm_call"
        assert my_llm_call.__doc__ == "Call the LLM."

    def test_sleeps_between_retries(self) -> None:
        """time.sleep is called between retry attempts with positive delay."""
        eb = ExponentialBackoff(max_retries=2, base_delay=1.0, jitter_factor=0.0)
        call_count = 0

        @eb
        def fn() -> None:
            nonlocal call_count
            call_count += 1
            raise ConnectionError("fail")

        sleep_durations: list[float] = []

        def mock_sleep(duration: float) -> None:
            sleep_durations.append(duration)

        with patch("organs.D_Immunity.organs.llm_retry.time.sleep", side_effect=mock_sleep):
            with pytest.raises(RuntimeError):
                fn()

        assert len(sleep_durations) == 2  # sleep before attempt 2 and 3
        assert all(d > 0 for d in sleep_durations)

    def test_delay_increases_between_retries(self) -> None:
        """Sleep duration increases for each subsequent retry (no jitter)."""
        eb = ExponentialBackoff(max_retries=3, base_delay=1.0, jitter_factor=0.0)
        call_count = 0

        @eb
        def fn() -> None:
            nonlocal call_count
            call_count += 1
            raise ConnectionError("fail")

        sleep_durations: list[float] = []

        def mock_sleep(duration: float) -> None:
            sleep_durations.append(duration)

        with patch("organs.D_Immunity.organs.llm_retry.time.sleep", side_effect=mock_sleep):
            with pytest.raises(RuntimeError):
                fn()

        assert sleep_durations == sorted(sleep_durations), (
            f"Expected increasing delays, got {sleep_durations}"
        )


# ===========================================================================
# with_llm_retry() functional wrapper
# ===========================================================================


class TestWithLlmRetry:
    """with_llm_retry() functional interface."""

    def test_with_llm_retry_success(self) -> None:
        """with_llm_retry() returns result of a successful callable."""
        result = with_llm_retry(lambda: 42)
        assert result == 42

    def test_with_llm_retry_raises_after_exhausting(self) -> None:
        """with_llm_retry() raises RuntimeError after max_retries failures."""
        call_count = 0

        def always_fail() -> None:
            nonlocal call_count
            call_count += 1
            raise ConnectionError("fail")

        with pytest.raises(RuntimeError, match="LLM call failed after 1 retries"):
            with_llm_retry(always_fail, max_retries=1, base_delay=0.0)

        assert call_count == 2  # 1 initial + 1 retry
