from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for RetryPolicy, RetryState, RetryExhaustedError and
  hatcher retry integration.
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Retry Policy ≡ Test
# 内涵 ≝ {Test, Retry, Policy}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestRetryPolicy)}
# 功能 ⊢ {Test_Retry, Retry_Policy, Policy_Init}
# =============================================================================


import time
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Execution.organs.engine.retry_policy import (
    DEFAULT_RETRY_POLICY,
    RetryExhaustedError,
    RetryPolicy,
    RetryState,
)

# ---------------------------------------------------------------------------
# RetryPolicy defaults
# ---------------------------------------------------------------------------


class TestRetryPolicyDefaults:
    def test_default_max_attempts(self) -> None:
        assert DEFAULT_RETRY_POLICY.max_attempts == 3

    def test_default_backoff_base(self) -> None:
        assert DEFAULT_RETRY_POLICY.backoff_base == 2.0

    def test_default_max_delay(self) -> None:
        assert DEFAULT_RETRY_POLICY.max_delay == 60.0

    def test_default_jitter_enabled(self) -> None:
        assert DEFAULT_RETRY_POLICY.jitter is True

    def test_custom_policy(self) -> None:
        p = RetryPolicy(max_attempts=5, backoff_base=3.0, max_delay=120.0, jitter=False)
        assert p.max_attempts == 5
        assert p.backoff_base == 3.0
        assert p.max_delay == 120.0
        assert p.jitter is False

    def test_policy_is_frozen(self) -> None:
        with pytest.raises(AttributeError):
            DEFAULT_RETRY_POLICY.max_attempts = 10  # type: ignore[misc]


# ---------------------------------------------------------------------------
# Exponential backoff
# ---------------------------------------------------------------------------


class TestDelayForAttempt:
    def test_exponential_growth_no_jitter(self) -> None:
        p = RetryPolicy(backoff_base=2.0, max_delay=60.0, jitter=False)
        assert p.delay_for_attempt(1) == 2.0
        assert p.delay_for_attempt(2) == 4.0
        assert p.delay_for_attempt(3) == 8.0
        assert p.delay_for_attempt(4) == 16.0

    def test_delay_caps_at_max_delay(self) -> None:
        p = RetryPolicy(backoff_base=2.0, max_delay=10.0, jitter=False)
        assert p.delay_for_attempt(1) == 2.0
        assert p.delay_for_attempt(4) == 10.0  # 2^4=16 capped to 10
        assert p.delay_for_attempt(10) == 10.0

    def test_custom_base(self) -> None:
        p = RetryPolicy(backoff_base=3.0, max_delay=100.0, jitter=False)
        assert p.delay_for_attempt(1) == 3.0
        assert p.delay_for_attempt(2) == 9.0
        assert p.delay_for_attempt(3) == 27.0


# ---------------------------------------------------------------------------
# Jitter
# ---------------------------------------------------------------------------


class TestJitter:
    def test_jitter_produces_variation(self) -> None:
        """With jitter enabled, repeated calls should not all be identical."""
        p = RetryPolicy(backoff_base=2.0, max_delay=60.0, jitter=True)
        delays = {p.delay_for_attempt(2) for _ in range(50)}
        # With 50 samples and uniform(0.5, 1.5), we expect multiple distinct values
        assert len(delays) > 1

    def test_jitter_stays_within_bounds(self) -> None:
        """Jitter should scale the base delay by [0.5, 1.5]."""
        p = RetryPolicy(backoff_base=2.0, max_delay=60.0, jitter=True)
        base = 2.0**3  # attempt=3 → 8.0
        for _ in range(200):
            d = p.delay_for_attempt(3)
            assert base * 0.5 <= d <= base * 1.5

    def test_no_jitter_deterministic(self) -> None:
        p = RetryPolicy(backoff_base=2.0, max_delay=60.0, jitter=False)
        delays = [p.delay_for_attempt(2) for _ in range(10)]
        assert len(set(delays)) == 1  # all identical


# ---------------------------------------------------------------------------
# RetryState
# ---------------------------------------------------------------------------


class TestRetryState:
    def test_defaults(self) -> None:
        s = RetryState()
        assert s.attempt_count == 0
        assert s.last_error == ""
        assert s.next_retry_at == 0.0
        assert s.spore_config == {}
        assert s.task_prompt == ""
        assert s.eu_budget == 0.0
        assert s.soul_context is None

    def test_mutation(self) -> None:
        s = RetryState()
        s.attempt_count = 2
        s.last_error = "boom"
        s.next_retry_at = time.monotonic() + 5.0
        assert s.attempt_count == 2
        assert s.last_error == "boom"


# ---------------------------------------------------------------------------
# RetryExhaustedError
# ---------------------------------------------------------------------------


class TestRetryExhaustedError:
    def test_message(self) -> None:
        err = RetryExhaustedError("w-123", 3, "connection refused")
        assert "w-123" in str(err)
        assert "3" in str(err)
        assert "connection refused" in str(err)

    def test_attributes(self) -> None:
        err = RetryExhaustedError("w-abc", 5, "timeout")
        assert err.worker_id == "w-abc"
        assert err.attempts == 5
        assert err.last_error == "timeout"

    def test_is_runtime_error(self) -> None:
        assert issubclass(RetryExhaustedError, RuntimeError)


# ---------------------------------------------------------------------------
# Hatcher retry integration (mock-based, no subprocess)
# ---------------------------------------------------------------------------


class TestHatcherRetryIntegration:
    """Test retry wiring in Hatcher without spawning real processes."""

    @pytest.fixture()
    def _patch_membrane(self) -> None:
        """Patch BaseMembrane so Hatcher.__init__ doesn't need real metadata."""

    def _make_hatcher(self) -> object:
        """Build a Hatcher with mocked BaseMembrane."""
        with (
            patch(
                "organs.D_Execution.organs.engine.hatcher.core.BaseMembrane.__init__",
                return_value=None,
            ),
            patch(
                "organs.D_Execution.organs.engine.hatcher.core.BaseMembrane.initialize",
                return_value=None,
            ),
        ):
            from organs.D_Execution.organs.engine.hatcher import Hatcher

            h = Hatcher()
        return h

    def _spore(self, handler_type: str = "cli_subprocess") -> dict:
        return {
            "id": "test-spore",
            "handler_type": handler_type,
            "cli_command_template": "echo '{TASK_PROMPT}'",
            "capabilities": ["test.*"],
            "cost_class": "low",
            "default_eu_budget": 100.0,
            "hatch_timeout_s": 1.0,
            "env_whitelist": [],
        }

    def test_hatch_without_retry_raises_immediately(self) -> None:
        h = self._make_hatcher()
        with patch.object(h, "_dispatch_hatch", side_effect=Exception("boom")):
            # No retry policy → exception propagates
            with pytest.raises(Exception, match="boom"):
                h.hatch(self._spore(), "prompt", 100.0, retry_policy=None)

    def test_hatch_with_retry_succeeds_on_second_attempt(self) -> None:
        from organs.D_Execution.organs.engine.hatcher import HatchError

        h = self._make_hatcher()
        mock_handle = MagicMock()
        mock_handle.worker_id = "w-retry-ok"

        call_count = 0

        def _side_effect(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise HatchError("first failure")
            return mock_handle

        policy = RetryPolicy(max_attempts=3, backoff_base=0.01, max_delay=0.02, jitter=False)
        with patch.object(h, "_dispatch_hatch", side_effect=_side_effect):
            result = h.hatch(self._spore(), "prompt", 100.0, retry_policy=policy)

        assert result is mock_handle
        assert call_count == 2  # initial + 1 retry

    def test_hatch_with_retry_exhausted_raises(self) -> None:
        from organs.D_Execution.organs.engine.hatcher import HatchError

        h = self._make_hatcher()
        policy = RetryPolicy(max_attempts=2, backoff_base=0.01, max_delay=0.02, jitter=False)

        with patch.object(h, "_dispatch_hatch", side_effect=HatchError("always fails")):
            with pytest.raises(RetryExhaustedError) as exc_info:
                h.hatch(self._spore(), "prompt", 100.0, retry_policy=policy)

        assert exc_info.value.attempts == 2
        assert "always fails" in exc_info.value.last_error

    def test_dead_letter_event_on_exhaustion(self) -> None:
        from organs.D_Execution.organs.engine.hatcher import HatchError

        h = self._make_hatcher()
        policy = RetryPolicy(max_attempts=1, backoff_base=0.01, max_delay=0.02, jitter=False)

        events: list[tuple[str, dict]] = []
        original_emit = __import__(
            "organs.D_Execution.organs.engine.hatcher", fromlist=["_emit_hatcher_event"]
        )._emit_hatcher_event

        def capture_emit(event_type: str, payload: dict) -> None:
            events.append((event_type, payload))
            original_emit(event_type, payload)

        with (
            patch.object(h, "_dispatch_hatch", side_effect=HatchError("fail")),
            patch(
                "organs.D_Execution.organs.engine.hatcher.core._emit_hatcher_event",
                side_effect=capture_emit,
            ),
        ):
            with pytest.raises(RetryExhaustedError):
                h.hatch(self._spore(), "prompt", 100.0, retry_policy=policy)

        dead_letter_events = [e for e in events if e[0] == "hatcher.worker.dead_letter"]
        assert len(dead_letter_events) == 1
        assert dead_letter_events[0][1]["attempts"] == 1

    def test_retry_state_recorded_after_success(self) -> None:
        from organs.D_Execution.organs.engine.hatcher import HatchError

        h = self._make_hatcher()
        mock_handle = MagicMock()
        mock_handle.worker_id = "w-state-check"

        call_count = 0

        def _side_effect(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count <= 2:
                raise HatchError(f"failure #{call_count}")
            return mock_handle

        policy = RetryPolicy(max_attempts=5, backoff_base=0.01, max_delay=0.02, jitter=False)
        with patch.object(h, "_dispatch_hatch", side_effect=_side_effect):
            result = h.hatch(self._spore(), "prompt", 100.0, retry_policy=policy)

        assert result.worker_id == "w-state-check"
        state = h._retry_states.get("w-state-check")
        assert state is not None
        assert state.attempt_count == 2  # 2 retries before success

    def test_no_retry_without_policy(self) -> None:
        """When no retry_policy is given, HatchError propagates immediately."""
        from organs.D_Execution.organs.engine.hatcher import HatchError

        h = self._make_hatcher()
        with patch.object(h, "_dispatch_hatch", side_effect=HatchError("boom")):
            with pytest.raises(HatchError, match="boom"):
                h.hatch(self._spore(), "prompt", 100.0)
