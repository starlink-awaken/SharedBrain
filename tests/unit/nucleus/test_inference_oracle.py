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
# Test Inference Oracle ≡ Test
# 内涵 ≝ {Test, Inference, Oracle}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestInferenceOracle)}
# 功能 ⊢ {Test_Inference, Inference_Oracle, Oracle_Init}
# =============================================================================

import warnings
from unittest.mock import Mock

import pytest

from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle
from organs.D_Execution.llm_registry import LLMProviderRegistry, OracleBridgeError


@pytest.mark.asyncio
async def test_inference_oracle_fallback():
    """验证推理神谕的多级回退逻辑。"""

    oracle = InferenceOracle()

    # Provider 1: 失败
    p1 = Mock()
    p1.priority = 10
    p1.generate.side_effect = RuntimeError("Service Down")
    oracle.register_provider("p1", p1, priority=10)

    # Provider 2: 成功
    p2 = Mock()
    p2.priority = 20
    p2_response = Mock()
    p2_response.text = "Recovery Success"
    p2_response.tokens_used = 5
    p2.generate.return_value = p2_response
    oracle.register_provider("p2", p2, priority=20)

    result = await oracle.infer("Hello")

    assert result["status"] == "success"
    assert result["content"] == "Recovery Success"
    assert result["provider"] == "p2"


@pytest.mark.asyncio
async def test_inference_oracle_propagates_unexpected_provider_error():
    """Unexpected provider errors should abort fallback and bubble up."""

    class UnexpectedProviderError(Exception):
        """Sentinel error for propagation checks."""

    oracle = InferenceOracle()

    p1 = Mock()
    p1.priority = 10
    p1.generate.side_effect = UnexpectedProviderError("provider boom")
    oracle.register_provider("p1", p1, priority=10)

    p2 = Mock()
    p2.priority = 20
    p2.generate.return_value = Mock(text="should not run", tokens_used=1)
    oracle.register_provider("p2", p2, priority=20)

    with pytest.raises(UnexpectedProviderError, match="provider boom"):
        await oracle.infer("Hello")

    p2.generate.assert_not_called()


@pytest.mark.asyncio
async def test_inference_oracle_bridge_compat():
    """验证对执行域桥接模式的兼容。"""

    oracle = InferenceOracle()

    # 用普通类代替 Mock 避免 hasattr 误判
    class BridgeProvider:
        def complete(self, prompt, **kwargs):
            return {"text": "Bridge Response", "usage": 10}

    bridge = BridgeProvider()
    oracle.register_provider("bridge", bridge)

    result = await oracle.infer("Test", provider_id="bridge")
    assert result["content"] == "Bridge Response"


@pytest.mark.asyncio
async def test_inference_oracle_bridge_nested_loop_returns_error(
    monkeypatch: pytest.MonkeyPatch,
):
    """桥接 provider 在事件循环内失败时不应伪装成 success。"""

    oracle = InferenceOracle()
    registry = LLMProviderRegistry()
    monkeypatch.setattr(InferenceOracle, "get_instance", classmethod(lambda cls: oracle))

    class AsyncProvider:
        async def complete(self, prompt, **kwargs):
            return Mock(text=f"unexpected:{prompt}", tokens_used=1)

    registry.register("bridge", AsyncProvider())

    result = await oracle.infer("Test", provider_id="bridge")

    assert result["status"] == "error"
    assert "Nested loop" in result["message"]


def test_oracle_bridge_complete_raises_concrete_bridge_error(
    monkeypatch: pytest.MonkeyPatch,
):
    """同步桥接错误应以显式异常暴露，而非成功形状 dict。"""

    oracle = InferenceOracle()
    registry = LLMProviderRegistry()
    monkeypatch.setattr(InferenceOracle, "get_instance", classmethod(lambda cls: oracle))

    class ExplodingAsyncProvider:
        async def complete(self, prompt, **kwargs):
            raise ValueError("bridge exploded")

    registry.register("bridge", ExplodingAsyncProvider())
    bridge = oracle._providers["bridge"]

    with pytest.raises(OracleBridgeError, match="bridge exploded"):
        bridge.complete("Test")


@pytest.mark.asyncio
async def test_inference_oracle_stream_propagates_unexpected_provider_error():
    """Unexpected streaming errors should not be folded into error text."""

    class UnexpectedStreamError(Exception):
        """Sentinel error for propagation checks."""

    class StreamProvider:
        async def stream(self, prompt, **kwargs):
            if False:
                yield ""
            raise UnexpectedStreamError("stream boom")

    oracle = InferenceOracle()
    oracle.register_provider("stream", StreamProvider(), priority=1)

    with pytest.raises(UnexpectedStreamError, match="stream boom"):
        async for _chunk in oracle.infer_stream("Test", provider_id="stream"):
            pass


@pytest.mark.asyncio
async def test_inference_oracle_async_provider_avoids_deprecated_detection():
    """异步 provider 不应触发 asyncio.iscoroutinefunction 弃用告警。"""

    oracle = InferenceOracle()

    class AsyncProvider:
        async def generate(self, prompt, **kwargs):
            response = Mock()
            response.text = f"ok:{prompt}"
            response.tokens_used = 1
            return response

    oracle.register_provider("async-provider", AsyncProvider(), priority=1)

    with warnings.catch_warnings():
        warnings.simplefilter("error", DeprecationWarning)
        result = await oracle.infer("hello", provider_id="async-provider")

    assert result["status"] == "success"
    assert result["content"] == "ok:hello"
