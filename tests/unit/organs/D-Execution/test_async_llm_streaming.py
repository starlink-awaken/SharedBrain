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
# Test Async Llm Streaming ≡ Test
# 内涵 ≝ {Test, Async, Llm, Streaming}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestAsyncLlmStreaming)}
# 功能 ⊢ {Test_Async, Async_Llm, Llm_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# version: 1.0.0
# owner: bos-core
# summary: "15+ unit tests for async streaming LLM + WorkerPool-Hatcher integration (AGENT-03/04)"
# authority: organs/D-Execution/AGENTS.md
# created: "2026-01-01"
# ---
"""
Tests for async streaming LLM inference + WorkerPool↔Hatcher integration.

Coverage:
  - LLMProvider.async_generate() default threadpool delegation
  - LLMProvider.stream_generate() default yield-full-response behaviour
  - MockLLMProvider.async_generate() — concrete async path
  - MockLLMProvider.stream_generate() — yields the mock content string
  - WorkerPool handles "async_llm_generate" task type end-to-end
  - WorkerPool Semaphore is created on start()
  - WorkerPool.is_running reflects lifecycle state
  - ToolRegistry.invoke_async() success path (sync handler)
  - ToolRegistry.invoke_async() success path (async handler)
  - ToolRegistry.invoke_async() missing tool → ToolResult(is_error=True)
  - ToolRegistry.invoke_async() timeout → ToolResult(is_error=True)
  - ToolRegistry.invoke_async() handler exception → ToolResult(is_error=True)
  - get_default_registry() singleton — same object on repeated calls
  - get_default_registry() reset isolation helper
  - Hatcher.dispatch_task_async() fallback when no WorkerPool
  - Hatcher.dispatch_task_async() delegation when pool is running
"""


import asyncio

import pytest

from organs.D_Execution.organs.llm.provider import (
    LLMRequest,
    LLMResponse,
    MockLLMProvider,
)
from organs.D_Execution.organs.tool_registry import (
    ToolRegistry,
    get_default_registry,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class _SpyMockProvider(MockLLMProvider):
    """MockLLMProvider that records async_generate call count."""

    def __init__(self) -> None:
        super().__init__()
        self.async_calls: int = 0

    async def async_generate(self, request: LLMRequest) -> LLMResponse:
        self.async_calls += 1
        return await super().async_generate(request)


# ---------------------------------------------------------------------------
# 1. LLMProvider.async_generate — default runs sync in executor
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_mock_async_generate_returns_llm_response() -> None:
    provider = MockLLMProvider()
    request = LLMRequest(prompt="hello async")
    response = await provider.async_generate(request)
    assert isinstance(response, LLMResponse)
    assert "MOCK" in response.content
    assert response.provider == "mock"


@pytest.mark.asyncio
async def test_mock_async_generate_content_contains_prompt() -> None:
    provider = MockLLMProvider()
    request = LLMRequest(prompt="ping pong test")
    response = await provider.async_generate(request)
    assert "ping pong test" in response.content


@pytest.mark.asyncio
async def test_spy_provider_increments_async_call_counter() -> None:
    provider = _SpyMockProvider()
    await provider.async_generate(LLMRequest(prompt="count me"))
    await provider.async_generate(LLMRequest(prompt="again"))
    assert provider.async_calls == 2


# ---------------------------------------------------------------------------
# 2. LLMProvider.stream_generate — default yields full response
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_mock_stream_generate_yields_string() -> None:
    provider = MockLLMProvider()
    chunks: list[str] = []
    async for chunk in provider.stream_generate(LLMRequest(prompt="stream test")):
        chunks.append(chunk)
    assert len(chunks) == 1  # default: yield whole response at once
    assert isinstance(chunks[0], str)
    assert len(chunks[0]) > 0


@pytest.mark.asyncio
async def test_mock_stream_generate_content_matches_async_generate() -> None:
    provider = MockLLMProvider()
    request = LLMRequest(prompt="compare content")
    async_response = await provider.async_generate(request)
    stream_chunks: list[str] = []
    async for chunk in provider.stream_generate(request):
        stream_chunks.append(chunk)
    assert "".join(stream_chunks) == async_response.content


# ---------------------------------------------------------------------------
# 3. WorkerPool — async_llm_generate task type
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_worker_pool_handles_async_llm_generate(monkeypatch: pytest.MonkeyPatch) -> None:
    """WorkerPool should process async_llm_generate by calling async_generate()."""
    from organs.D_Execution.organs.engine.worker_pool import WorkerPool

    mock_provider = MockLLMProvider()

    # Patch factory to return our mock
    class _FakeFactory:
        def get_best_available(self) -> MockLLMProvider:
            return mock_provider

    import organs.D_Execution.organs.llm.provider_factory as pf_mod

    monkeypatch.setattr(pf_mod, "LLMProviderFactory", lambda: _FakeFactory())

    pool = WorkerPool()
    await pool.start()
    try:
        task = {"type": "async_llm_generate", "request": {"prompt": "async pool test"}}
        task_id = await pool.submit(task)
        result = await pool.get_result(task_id, timeout=10.0)
        assert result["status"] == "done", f"Unexpected result: {result}"
        assert "content" in result["result"]
    finally:
        await pool.shutdown(timeout=5.0)


@pytest.mark.asyncio
async def test_worker_pool_semaphore_created_on_start() -> None:
    from organs.D_Execution.organs.engine.worker_pool import WorkerPool, WorkerPoolConfig

    pool = WorkerPool(WorkerPoolConfig(min_size=1, max_size=4))
    assert pool._semaphore is None  # not yet started
    await pool.start()
    try:
        assert pool._semaphore is not None
        assert isinstance(pool._semaphore, asyncio.Semaphore)
    finally:
        await pool.shutdown(timeout=3.0)


@pytest.mark.asyncio
async def test_worker_pool_is_running_lifecycle() -> None:
    from organs.D_Execution.organs.engine.worker_pool import WorkerPool

    pool = WorkerPool()
    assert pool.is_running is False
    await pool.start()
    assert pool.is_running is True
    await pool.shutdown(timeout=3.0)
    assert pool.is_running is False


# ---------------------------------------------------------------------------
# 4. ToolRegistry.invoke_async
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_invoke_async_sync_handler_success() -> None:
    registry = ToolRegistry()
    registry.register_function("add", "add two numbers", lambda x, y: x + y)
    result = await registry.invoke_async("add", {"x": 3, "y": 4})
    assert result.is_error is False
    assert result.content == 7
    assert result.tool_name == "add"


@pytest.mark.asyncio
async def test_invoke_async_async_handler_success() -> None:
    registry = ToolRegistry()

    async def _async_double(n: int) -> int:
        await asyncio.sleep(0)
        return n * 2

    registry.register_function("double", "doubles a number", _async_double)
    result = await registry.invoke_async("double", {"n": 5})
    assert result.is_error is False
    assert result.content == 10


@pytest.mark.asyncio
async def test_invoke_async_missing_tool_returns_error() -> None:
    registry = ToolRegistry()
    result = await registry.invoke_async("nonexistent", {})
    assert result.is_error is True
    assert "not found" in result.error_message


@pytest.mark.asyncio
async def test_invoke_async_timeout_returns_error() -> None:
    registry = ToolRegistry()

    async def _slow() -> str:
        await asyncio.sleep(100)
        return "never"

    registry.register_function("slow", "slow tool", _slow)
    result = await registry.invoke_async("slow", {}, timeout=0.05)
    assert result.is_error is True
    assert "timed out" in result.error_message


@pytest.mark.asyncio
async def test_invoke_async_exception_returns_error() -> None:
    registry = ToolRegistry()

    def _boom() -> str:
        raise RuntimeError("intentional error")

    registry.register_function("boom", "raises", _boom)
    result = await registry.invoke_async("boom", {})
    assert result.is_error is True
    assert "intentional error" in result.error_message


@pytest.mark.asyncio
async def test_invoke_async_preserves_call_id() -> None:
    registry = ToolRegistry()
    registry.register_function("noop", "does nothing", lambda: None)
    result = await registry.invoke_async("noop", {}, call_id="test-call-id-123")
    assert result.call_id == "test-call-id-123"


# ---------------------------------------------------------------------------
# 5. get_default_registry() singleton
# ---------------------------------------------------------------------------


def test_get_default_registry_returns_same_instance() -> None:
    import organs.D_Execution.organs.tool_registry as tr_mod

    # Reset to ensure clean state
    tr_mod._default_registry = None
    r1 = get_default_registry()
    r2 = get_default_registry()
    assert r1 is r2


def test_get_default_registry_is_tool_registry_instance() -> None:
    import organs.D_Execution.organs.tool_registry as tr_mod

    tr_mod._default_registry = None
    registry = get_default_registry()
    assert isinstance(registry, ToolRegistry)


def test_get_default_registry_independent_from_new_instance() -> None:
    import organs.D_Execution.organs.tool_registry as tr_mod

    tr_mod._default_registry = None
    default = get_default_registry()
    fresh = ToolRegistry()
    assert default is not fresh


# ---------------------------------------------------------------------------
# 6. Hatcher.dispatch_task_async — fallback + delegation
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_hatcher_dispatch_fallback_no_pool() -> None:
    """dispatch_task_async should execute locally when no pool is provided."""
    from organs.D_Execution.organs.engine.hatcher import Hatcher

    hatcher = Hatcher()
    result = await hatcher.dispatch_task_async({"type": "passthrough", "payload": "hello"})
    assert "hello" in result


@pytest.mark.asyncio
async def test_hatcher_dispatch_delegates_to_running_pool() -> None:
    """dispatch_task_async should call pool.submit when pool.is_running is True."""
    from organs.D_Execution.organs.engine.hatcher import Hatcher
    from organs.D_Execution.organs.engine.worker_pool import WorkerPool

    pool = WorkerPool()
    await pool.start()
    hatcher = Hatcher()
    try:
        task = {"type": "passthrough", "payload": {"key": "value"}}
        task_id = await hatcher.dispatch_task_async(task, worker_pool=pool)
        # Should return a UUID-shaped string (not the local: prefix)
        assert task_id and not task_id.startswith("local:")
    finally:
        await pool.shutdown(timeout=5.0)


@pytest.mark.asyncio
async def test_hatcher_dispatch_fallback_when_pool_not_running() -> None:
    """dispatch_task_async falls back to local execution when pool is stopped."""
    from organs.D_Execution.organs.engine.hatcher import Hatcher
    from organs.D_Execution.organs.engine.worker_pool import WorkerPool

    pool = WorkerPool()
    # Do NOT start pool — is_running remains False
    hatcher = Hatcher()
    result = await hatcher.dispatch_task_async(
        {"type": "passthrough", "payload": "fallback-test"},
        worker_pool=pool,
    )
    assert "fallback-test" in result
