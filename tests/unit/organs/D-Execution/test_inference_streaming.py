import pytest
import asyncio
from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle
from organs.D_Execution.organs.engine.mock_provider import LocalMockProvider

@pytest.mark.asyncio
async def test_inference_oracle_streaming():
    """验证 InferenceOracle 是否能正确处理流式响应。"""
    oracle = InferenceOracle.get_instance()
    # 注册刚才写的 MockProvider
    mock = LocalMockProvider()
    oracle.register_provider("mock_test", mock, priority=1)
    
    # 1. 异步完整推理
    res = await oracle.infer("Decompose a project", provider_id="mock_test")
    assert res["status"] == "success"
    assert "Mock Step 1" in res["content"]
    
    # 2. 流式推理
    chunks = []
    async for chunk in oracle.infer_stream("Calculate 1+1", provider_id="mock_test"):
        chunks.append(chunk)
    
    full_text = "".join(chunks)
    assert "42" in full_text
    assert len(chunks) > 1
