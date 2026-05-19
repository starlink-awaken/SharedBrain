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
# Test Reranker Integration ≡ Test
# 内涵 ≝ {Test, Reranker, Integration}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestRerankerIntegration)}
# 功能 ⊢ {Test_Reranker, Reranker_Integration, Integration_Init}
# =============================================================================


import pytest

from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle
from organs.D_Execution.organs.engine.mock_provider import LocalMockProvider


@pytest.mark.asyncio
async def test_inference_oracle_context_compression():
    """验证 InferenceOracle 是否能正确应用 Reranker 压缩上下文。"""
    oracle = InferenceOracle.get_instance()
    mock = LocalMockProvider()
    oracle.register_provider("mock_rerank_test", mock, priority=1)

    # 模拟大量的原始事实
    massive_facts = [
        {"sub": f"Fact-{i}", "pred": "is", "obj": "irrelevant", "importance": 0.1}
        for i in range(50)
    ]
    # 加入一条重要事实
    massive_facts.append({"sub": "Target", "pred": "is", "obj": "CRITICAL", "importance": 1.0})

    # 执行带上下文的推理
    # 注意：我们这里不需要真的 LLM 返回，只需验证 _preprocess_context 后的 prompt 长度
    kwargs = {"context_facts": massive_facts, "eu_budget": 1.0}
    enhanced_prompt = await oracle._preprocess_context("What is critical?", kwargs)

    # 验证压缩效果：
    # 1. 原始 51 条事实应该被压缩到了 10 条（Local Reranker 策略）
    assert enhanced_prompt.count("- Fact-") <= 10
    # 2. 重要事实应该被保留（因为 Local Reranker 按 importance 排序）
    assert "Target is CRITICAL" in enhanced_prompt

    _log_info = f"Enhanced prompt length: {len(enhanced_prompt)}"
    assert len(enhanced_prompt) < 2000  # 确保没有塞入全部 51 条事实
