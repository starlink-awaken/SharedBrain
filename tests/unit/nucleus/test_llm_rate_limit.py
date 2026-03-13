"""
Unit tests for LLM rate-limit retry/backoff logic in
organs/D-Execution/organs/engine/llm_adapter.py (R2-D01).

Tests:
  1. Adapter retries on 429 and succeeds on the 3rd attempt
  2. After 4 consecutive 429s, LLMRateLimitExhausted is raised
  3. Non-rate-limit errors propagate immediately (no retry)
  4. _is_rate_limit_error helper covers all recognised error types
"""
from __future__ import annotations

import importlib
import logging
import urllib.error
import urllib.request
from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# Import the adapter module under test
# ---------------------------------------------------------------------------

_MODULE_PATH = "organs.D_Execution.organs.engine.llm_adapter"


@pytest.fixture()
def adapter_module():
    """Import (or re-import) the llm_adapter module."""
    return importlib.import_module(_MODULE_PATH)


@pytest.fixture()
def live_adapter(adapter_module):
    """Return a StandardAdapter configured for OpenAI (non-mock mode)."""
    adapter = adapter_module.StandardAdapter.__new__(adapter_module.StandardAdapter)
    adapter.api_key = "sk-test-key"
    adapter.base_url = "https://api.openai.com/v1"
    adapter.model_name = "gpt-4o-mini"
    adapter.protocol = "openai"
    return adapter


# ---------------------------------------------------------------------------
# Helper to build a fake urllib HTTPError with a given status code
# ---------------------------------------------------------------------------

def _http_error(code: int, msg: str = "Error") -> urllib.error.HTTPError:
    return urllib.error.HTTPError(
        url="https://api.openai.com/v1/chat/completions",
        code=code,
        msg=msg,
        hdrs=None,  # type: ignore[arg-type]
        fp=BytesIO(b'{"error":"rate limit"}'),
    )


def _success_response() -> MagicMock:
    """Return a mock urlopen context-manager that yields a 200 JSON body."""
    import json
    body = json.dumps({
        "choices": [{"message": {"content": "hello"}}],
        "model": "gpt-4o-mini",
        "usage": {"prompt_tokens": 5, "completion_tokens": 2, "total_tokens": 7},
    }).encode()

    cm = MagicMock()
    cm.__enter__ = MagicMock(return_value=MagicMock(read=MagicMock(return_value=body)))
    cm.__exit__ = MagicMock(return_value=False)
    return cm


# ---------------------------------------------------------------------------
# Test 1: Retries twice then succeeds on 3rd attempt
# ---------------------------------------------------------------------------

def test_openai_retries_then_succeeds(live_adapter, adapter_module, caplog):
    """Two 429s then a success → 3 total calls, 2 WARNING logs, correct result."""
    rate_err = _http_error(429)

    call_count = 0

    def fake_urlopen(req, timeout=30):
        nonlocal call_count
        call_count += 1
        if call_count <= 2:
            raise rate_err
        return _success_response()

    try:
        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            with patch("time.sleep"):  # avoid actual delays
                with caplog.at_level(logging.WARNING):
                    result = live_adapter._openai_call("ping", None, None)
    finally:
        rate_err.close()

    assert call_count == 3, f"Expected 3 calls, got {call_count}"
    assert result["response"] == "hello"

    warning_logs = [r for r in caplog.records if r.levelno == logging.WARNING and "rate limited" in r.message]
    assert len(warning_logs) == 2, f"Expected 2 WARNING retry logs, got: {[r.message for r in warning_logs]}"


# ---------------------------------------------------------------------------
# Test 2: 4 consecutive 429s → LLMRateLimitExhausted
# ---------------------------------------------------------------------------

def test_openai_exhausts_retries(live_adapter, adapter_module):
    """4 consecutive 429s (> max retries=3) must raise LLMRateLimitExhausted."""
    rate_err = _http_error(429)
    call_count = 0

    def fake_urlopen(req, timeout=30):
        nonlocal call_count
        call_count += 1
        raise rate_err

    try:
        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            with patch("time.sleep"):
                with pytest.raises(adapter_module.LLMRateLimitExhausted):
                    live_adapter._openai_call("ping", None, None)
    finally:
        rate_err.close()

    # _RATE_LIMIT_MAX_RETRIES=3 → 1 initial + 3 retries = 4 total calls
    assert call_count == 4, f"Expected 4 calls (1 + 3 retries), got {call_count}"


# ---------------------------------------------------------------------------
# Test 3: Non-429 HTTP error propagates immediately without retry
# ---------------------------------------------------------------------------

def test_openai_non_rate_limit_no_retry(live_adapter, adapter_module):
    """A 500 error must NOT trigger retry — raises RuntimeError immediately."""
    server_err = _http_error(500, "Internal Server Error")
    call_count = 0

    def fake_urlopen(req, timeout=30):
        nonlocal call_count
        call_count += 1
        raise server_err

    try:
        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            with pytest.raises(RuntimeError, match="OpenAI API Error 500"):
                live_adapter._openai_call("ping", None, None)
    finally:
        server_err.close()

    assert call_count == 1, f"Expected 1 call (no retry), got {call_count}"


# ---------------------------------------------------------------------------
# Test 4: _is_rate_limit_error helper
# ---------------------------------------------------------------------------

def test_is_rate_limit_error_covers_variants(adapter_module):
    fn = adapter_module._is_rate_limit_error

    err_429 = _http_error(429)
    err_500 = _http_error(500)
    try:
        # urllib HTTPError with code 429
        assert fn(err_429) is True

        # urllib HTTPError with code 500 → not a rate-limit
        assert fn(err_500) is False
    finally:
        err_429.close()
        err_500.close()

    # Exception whose class name contains "RateLimit"
    class RateLimitError(Exception):
        pass
    assert fn(RateLimitError("too many requests")) is True

    # Exception with status_code attribute = 429
    err_with_status = Exception("err")
    err_with_status.status_code = 429  # type: ignore[attr-defined]
    assert fn(err_with_status) is True

    # Plain ValueError → not a rate-limit
    assert fn(ValueError("something")) is False


# ---------------------------------------------------------------------------
# Test 5: Anthropic path retries and exhausts symmetrically
# ---------------------------------------------------------------------------

@pytest.fixture()
def anthropic_adapter(adapter_module):
    adapter = adapter_module.StandardAdapter.__new__(adapter_module.StandardAdapter)
    adapter.api_key = "sk-ant-test"
    adapter.base_url = "https://api.anthropic.com"
    adapter.model_name = "claude-3-haiku-20240307"
    adapter.protocol = "anthropic"
    return adapter


def test_anthropic_exhausts_retries(anthropic_adapter, adapter_module):
    """Anthropic path also raises LLMRateLimitExhausted after max retries."""
    rate_err = _http_error(429)
    call_count = 0

    def fake_urlopen(req, timeout=30):
        nonlocal call_count
        call_count += 1
        raise rate_err

    try:
        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            with patch("time.sleep"):
                with pytest.raises(adapter_module.LLMRateLimitExhausted):
                    anthropic_adapter._anthropic_call("ping", None)
    finally:
        rate_err.close()

    assert call_count == 4
