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
# Test Async Utils ≡ Test
# 内涵 ≝ {Test, Async, Utils}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAsyncUtils)}
# 功能 ⊢ {Test_Async, Async_Utils, Utils_Init}
# =============================================================================

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: Z-Microkernel
Authority: AGENTS.md
Summary: 'Async utility bridge tests: run_sync, run_async, with_timeout'
---
Tests for nucleus.Z_Microkernel.organs.async_utils

Covers happy-path and error-path behaviour of the async/sync bridge:
- run_sync from a sync context (no running loop)
- run_sync from a thread (no async context)
- with_timeout raises asyncio.TimeoutError on timeout when raise_on_timeout=True
- with_timeout returns fallback value on timeout by default
- run_async runs a blocking function from an async context
"""

import asyncio
import sys
import threading
from pathlib import Path

import pytest

# ── Path setup ──────────────────────────────────────────────────────────────
ROOT = Path(__file__).parents[5]
ASYNC_UTILS_DIR = ROOT / "nucleus" / "Z-Microkernel" / "organs"
if str(ASYNC_UTILS_DIR) not in sys.path:
    sys.path.insert(0, str(ASYNC_UTILS_DIR))

try:
    from nucleus.Z_Microkernel.organs.async_utils import run_async, run_sync, with_timeout
except ImportError:
    sys.path.insert(0, str(ROOT / "nucleus" / "Z-Microkernel" / "organs"))
    from async_utils import run_async, run_sync, with_timeout

# ── Helpers ──────────────────────────────────────────────────────────────────

async def _identity(value):
    """Simple coroutine that immediately returns *value*."""
    return value

async def _slow(delay: float = 10.0):
    """Coroutine that sleeps for *delay* seconds."""
    await asyncio.sleep(delay)
    return "done"

# ── Tests: run_sync ───────────────────────────────────────────────────────────

def test_run_sync_from_sync_context_returns_value():
    """run_sync from a plain sync context must return coroutine result."""
    result = run_sync(_identity(42))
    assert result == 42

def test_run_sync_string_return():
    """run_sync works for string return values."""
    result = run_sync(_identity("hello_bos"))
    assert result == "hello_bos"

def test_run_sync_none_return():
    """run_sync works when coroutine returns None."""
    result = run_sync(_identity(None))
    assert result is None

def test_run_sync_dict_return():
    """run_sync works for dict return values."""
    data = {"key": "value", "count": 99}
    result = run_sync(_identity(data))
    assert result == data

def test_run_sync_safe_in_thread():
    """run_sync from a worker thread (no event loop) must work correctly."""
    results = []
    errors = []

    async def coro():
        return "thread_result"

    def thread_fn():
        try:
            results.append(run_sync(coro()))
        except Exception as exc:  # noqa: BLE001
            errors.append(exc)

    t = threading.Thread(target=thread_fn, daemon=True)
    t.start()
    t.join(timeout=5.0)

    assert not errors, f"thread raised: {errors[0]}"
    assert results == ["thread_result"]

def test_run_sync_multiple_calls_sequential():
    """Multiple sequential run_sync calls all return correct results."""
    for i in range(5):
        result = run_sync(_identity(i))
        assert result == i

# ── Tests: with_timeout ───────────────────────────────────────────────────────

def test_with_timeout_completes_before_deadline():
    """with_timeout returns result when coroutine finishes in time."""
    result = run_sync(with_timeout(_identity("fast"), timeout_seconds=5.0))
    assert result == "fast"

def test_with_timeout_raises_on_timeout_flag():
    """with_timeout(raise_on_timeout=True) raises asyncio.TimeoutError."""
    with pytest.raises(asyncio.TimeoutError):
        run_sync(
            with_timeout(
                _slow(delay=10.0),
                timeout_seconds=0.05,
                raise_on_timeout=True,
            )
        )

def test_with_timeout_returns_none_by_default():
    """with_timeout returns None (default timeout_result) when it times out."""
    result = run_sync(
        with_timeout(_slow(delay=10.0), timeout_seconds=0.05)
    )
    assert result is None

def test_with_timeout_returns_custom_fallback():
    """with_timeout returns custom timeout_result on timeout."""
    fallback = {"status": "timeout", "value": -1}
    result = run_sync(
        with_timeout(
            _slow(delay=10.0),
            timeout_seconds=0.05,
            timeout_result=fallback,
        )
    )
    assert result == fallback

# ── Tests: run_async ──────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_run_async_runs_blocking_function():
    """run_async executes a synchronous function without blocking the loop."""

    def blocking_add(a, b):
        return a + b

    result = await run_async(blocking_add, 3, 4)
    assert result == 7

@pytest.mark.asyncio
async def test_run_async_with_kwargs():
    """run_async passes keyword arguments to the sync function."""

    def greet(name, greeting="Hello"):
        return f"{greeting}, {name}!"

    result = await run_async(greet, "BOS", greeting="Welcome")
    assert result == "Welcome, BOS!"

@pytest.mark.asyncio
async def test_run_async_exception_propagates():
    """run_async propagates exceptions raised by the sync function."""

    def boom():
        raise ValueError("intentional_error")

    with pytest.raises(ValueError, match="intentional_error"):
        await run_async(boom)
