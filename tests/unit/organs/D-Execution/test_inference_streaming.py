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
# Test Inference Streaming ≡ Test
# 内涵 ≝ {Test, Inference, Streaming}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestInferenceStreaming)}
# 功能 ⊢ {Test_Inference, Inference_Streaming, Streaming_Init}
# =============================================================================


import pytest

from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle
from organs.D_Execution.organs.engine.internal_llm_worker import InternalLlmWorker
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


def test_internal_llm_worker_resolves_async_oracle_result():
    """Regression: sync worker should resolve async InferenceOracle responses."""

    worker = object.__new__(InternalLlmWorker)
    worker.agent_id = "internal-llm-test"
    worker.persona = "reasoning"
    worker.enhance_task_with_knowledge = lambda payload, persona, cwd: None

    class AsyncOracle:
        async def infer(self, prompt: str, **kwargs):
            return {
                "status": "success",
                "content": f"async:{prompt}",
                "usage": {"tokens": 1},
            }

    worker.oracle = AsyncOracle()

    result = worker.process_task({"content": "bridge this", "summary": "async bridge"})

    assert result["status"] == "SUCCESS"
    assert result["result"] == "async:bridge this"
    assert result["handover"]["content"] == "async:bridge this"
