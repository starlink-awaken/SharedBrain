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
# Test Llm Adapter Retry ≡ Test
# 内涵 ≝ {Test, Llm, Adapter, Retry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLlmAdapterRetry)}
# 功能 ⊢ {Test_Llm, Llm_Adapter, Adapter_Init}
# =============================================================================

"""
Unit tests for LLM rate-limit retry/backoff in nucleus/Z-Spore/engine/llm_adapter.py.

Tests mirror the coverage in tests/unit/nucleus/test_llm_rate_limit.py
(which covers organs.D_Execution.organs.engine.llm_adapter) but target
the canonical nucleus-layer adapter at nucleus.Z_Spore.engine.llm_adapter.

Tests:
  1. OpenAI adapter retries on 429 and succeeds on 2nd attempt
  2. OpenAI adapter raises LLMRateLimitExhausted after max retries
  3. Non-rate-limit errors are NOT retried (propagate immediately)
  4. _is_rate_limit_error helper recognises all known error shapes
  5. Anthropic adapter raises LLMRateLimitExhausted after max retries
  6. Retry delays follow exponential backoff pattern
"""


import importlib
import urllib.error
from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest

_MODULE_PATH = "nucleus.Z_Spore.engine.llm_adapter"


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def adapter_module():
    return importlib.import_module(_MODULE_PATH)


@pytest.fixture()
def live_adapter(adapter_module):
    """OpenAI-protocol StandardAdapter (non-mock)."""
    adapter = adapter_module.StandardAdapter.__new__(adapter_module.StandardAdapter)
    adapter.api_key = "sk-test-key"
    adapter.base_url = "https://api.openai.com/v1"
    adapter.model_name = "gpt-4o-mini"
    adapter.protocol = "openai"
    return adapter


@pytest.fixture()
def anthropic_adapter(adapter_module):
    """Anthropic-protocol StandardAdapter (non-mock)."""
    adapter = adapter_module.StandardAdapter.__new__(adapter_module.StandardAdapter)
    adapter.api_key = "sk-ant-test"
    adapter.base_url = "https://api.anthropic.com"
    adapter.model_name = "claude-3-haiku-20240307"
    adapter.protocol = "anthropic"
    return adapter


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _http_error(code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(
        url="https://api.openai.com/v1/chat/completions",
        code=code,
        msg="Error",
        hdrs=None,  # type: ignore[arg-type]
        fp=BytesIO(b'{"error":"rate limit"}'),
    )


def _success_urlopen(content: str = "hello"):
    """Mock urllib.request.urlopen returning a valid OpenAI-style response."""
    import json

    resp_body = json.dumps(
        {
            "choices": [{"message": {"content": content}}],
            "model": "gpt-4o-mini",
            "usage": {"total_tokens": 10},
        }
    ).encode()
    mock_resp = MagicMock()
    mock_resp.__enter__ = lambda s: s
    mock_resp.__exit__ = MagicMock(return_value=False)
    mock_resp.read.return_value = resp_body
    return mock_resp


# ---------------------------------------------------------------------------
# Test 1: Retries on 429 and succeeds on 2nd attempt
# ---------------------------------------------------------------------------


def test_openai_retries_then_succeeds(live_adapter, adapter_module, caplog):
    """Adapter retries once after 429, then succeeds on 2nd call."""
    import logging

    rate_err = _http_error(429)
    side_effects = [rate_err, _success_urlopen("ok")]

    try:
        with (
            patch("urllib.request.urlopen", side_effect=side_effects),
            patch("time.sleep"),  # don't actually sleep
            caplog.at_level(logging.WARNING),
        ):
            result = live_adapter._openai_call("hello", None, None)
    finally:
        rate_err.close()

    assert result["response"] == "ok"
    assert any("rate limited" in r.message.lower() for r in caplog.records)


# ---------------------------------------------------------------------------
# Test 2: LLMRateLimitExhausted after max retries
# ---------------------------------------------------------------------------


def test_openai_exhausts_retries(live_adapter, adapter_module):
    """After _RATE_LIMIT_MAX_RETRIES+1 consecutive 429s, LLMRateLimitExhausted is raised."""
    _max_retries = adapter_module._RATE_LIMIT_MAX_RETRIES
    rate_err = _http_error(429)

    try:
        with (
            patch("urllib.request.urlopen", side_effect=rate_err),
            patch("time.sleep"),
        ):
            with pytest.raises(adapter_module.LLMRateLimitExhausted):
                live_adapter._openai_call("hello", None, None)
    finally:
        rate_err.close()


# ---------------------------------------------------------------------------
# Test 3: Non-rate-limit errors propagate immediately (no retry)
# ---------------------------------------------------------------------------


def test_openai_non_rate_limit_no_retry(live_adapter, adapter_module):
    """A 500 error must raise RuntimeError immediately without retrying."""
    call_count = 0
    server_err = _http_error(500)

    def side_effect(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        raise server_err

    try:
        with (
            patch("urllib.request.urlopen", side_effect=side_effect),
            patch("time.sleep"),
        ):
            with pytest.raises(RuntimeError, match="500"):
                live_adapter._openai_call("hello", None, None)
    finally:
        server_err.close()

    assert call_count == 1, "500 error should not trigger any retry"


# ---------------------------------------------------------------------------
# Test 4: _is_rate_limit_error recognises all variants
# ---------------------------------------------------------------------------


def test_is_rate_limit_error_covers_variants(adapter_module):
    fn = adapter_module._is_rate_limit_error

    err_429 = _http_error(429)
    err_500 = _http_error(500)
    try:
        # urllib HTTPError 429
        assert fn(err_429) is True

        # Non-429 HTTPError
        assert fn(err_500) is False
    finally:
        err_429.close()
        err_500.close()

    # Exception with status_code attribute
    exc_with_status = Exception("rate limited")
    exc_with_status.status_code = 429  # type: ignore[attr-defined]
    assert fn(exc_with_status) is True

    # Exception named with RateLimit
    class RateLimitError(Exception):
        pass

    assert fn(RateLimitError("too many")) is True

    # Generic exception — not a rate limit
    assert fn(ValueError("bad value")) is False


# ---------------------------------------------------------------------------
# Test 5: Anthropic adapter raises LLMRateLimitExhausted after max retries
# ---------------------------------------------------------------------------


def test_anthropic_exhausts_retries(anthropic_adapter, adapter_module):
    """Anthropic path also exhausts retries and raises LLMRateLimitExhausted."""
    rate_err = _http_error(429)
    try:
        with (
            patch("urllib.request.urlopen", side_effect=rate_err),
            patch("time.sleep"),
        ):
            with pytest.raises(adapter_module.LLMRateLimitExhausted):
                anthropic_adapter._anthropic_call("hello", None)
    finally:
        rate_err.close()


# ---------------------------------------------------------------------------
# Test 6: Retry delays follow exponential backoff
# ---------------------------------------------------------------------------


def test_retry_delays_are_exponential(live_adapter, adapter_module):
    """Each retry delay must be ≥ base * 2^attempt (exponential growth)."""
    base = adapter_module._RATE_LIMIT_BASE_DELAY
    _max_retries = adapter_module._RATE_LIMIT_MAX_RETRIES

    sleep_calls: list[float] = []

    def capture_sleep(delay: float) -> None:
        sleep_calls.append(delay)

    rate_err = _http_error(429)
    try:
        with (
            patch("urllib.request.urlopen", side_effect=rate_err),
            patch("time.sleep", side_effect=capture_sleep),
        ):
            with pytest.raises(adapter_module.LLMRateLimitExhausted):
                live_adapter._openai_call("hello", None, None)
    finally:
        rate_err.close()

    assert len(sleep_calls) == _max_retries
    for i, delay in enumerate(sleep_calls):
        expected_min = base * (2**i)
        assert delay >= expected_min, (
            f"Retry {i} delay {delay:.2f}s is less than expected minimum {expected_min:.2f}s"
        )
