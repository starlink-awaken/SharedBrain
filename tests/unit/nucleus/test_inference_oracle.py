from unittest.mock import Mock

from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle


import pytest
from unittest.mock import Mock

@pytest.mark.asyncio
async def test_inference_oracle_fallback():
    """验证推理神谕的多级回退逻辑。"""
    from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle
    oracle = InferenceOracle()

    # Provider 1: 失败
    p1 = Mock()
    p1.priority = 10
    p1.generate.side_effect = Exception("Service Down")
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
async def test_inference_oracle_bridge_compat():
    """验证对执行域桥接模式的兼容。"""
    from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle
    oracle = InferenceOracle()

    # 用普通类代替 Mock 避免 hasattr 误判
    class BridgeProvider:
        def complete(self, prompt, **kwargs):
            return {"text": "Bridge Response", "usage": 10}

    bridge = BridgeProvider()
    oracle.register_provider("bridge", bridge)

    result = await oracle.infer("Test", provider_id="bridge")
    assert result["content"] == "Bridge Response"
