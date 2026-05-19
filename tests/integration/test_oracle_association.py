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
# Test Oracle Association ≡ Test
# 内涵 ≝ {Test, Oracle, Association}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOracleAssociation)}
# 功能 ⊢ {Test_Oracle, Oracle_Association, Association_Init}
# =============================================================================


import psutil
import pytest

from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle
from organs.D_Execution.organs.engine.mock_provider import LocalMockProvider


@pytest.mark.asyncio
async def test_oracle_association_integration(tmp_path, monkeypatch):
    """验证 InferenceOracle 能正确触发并融合跨语境联想。"""
    oracle = InferenceOracle.get_instance()
    mock = LocalMockProvider()
    oracle.register_provider("mock_assoc_test", mock, priority=1)

    # 存入一条跨域记忆
    import organs.D_Memory.organs.fact_graph

    test_graph = organs.D_Memory.organs.fact_graph.FactGraph(db_path=str(tmp_path / "int.db"))
    test_graph.add_fact(
        "failure:network_timeout",
        "resolved_by",
        "patch:retry.py",
        {"type": "procedural", "full_pattern": "timeout", "patch_diff": "use exponential backoff"},
    )

    original_graph = organs.D_Memory.organs.fact_graph._fact_graph_singleton
    organs.D_Memory.organs.fact_graph._fact_graph_singleton = test_graph

    try:
        process = psutil.Process()
        mem_before = process.memory_info().rss

        # 触发高复杂度任务，应包含联想
        kwargs = {"complexity": 0.9}
        enhanced_prompt = await oracle._preprocess_context("Fix the network timeout issue", kwargs)

        assert "ASSOCIATIVE INSIGHTS" in enhanced_prompt
        assert "use exponential backoff" in enhanced_prompt

        # 触发低复杂度任务，不应联想
        kwargs_simple = {"complexity": 0.3}
        simple_prompt = await oracle._preprocess_context("Just a test", kwargs_simple)

        assert "ASSOCIATIVE INSIGHTS" not in simple_prompt

        mem_after = process.memory_info().rss
        # 内存不应该有剧烈波动 (严格控制在 10MB 内)
        assert abs(mem_after - mem_before) < 10 * 1024 * 1024

    finally:
        organs.D_Memory.organs.fact_graph._fact_graph_singleton = original_graph
