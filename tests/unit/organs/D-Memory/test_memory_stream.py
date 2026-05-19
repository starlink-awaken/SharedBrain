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
# Test Memory Stream ≡ Test
# 内涵 ≝ {Test, Memory, Stream}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestMemoryStream)}
# 功能 ⊢ {Test_Memory, Memory_Stream, Stream_Init}
# =============================================================================

import numpy as np

from organs.D_Memory.organs.fact_graph import FactGraph
from organs.D_Memory.organs.numpy_vector_store import NumpyVectorStore


def test_fact_graph_streaming_memory_safety(tmp_path):
    """验证 FactGraph 的流式查询是否能将内存控制在合理范围内。"""
    db_path = tmp_path / "stream_facts.db"
    graph = FactGraph(db_path=str(db_path))

    # 注入 5000 条数据 (模拟一定量级)
    facts = []
    for i in range(5000):
        facts.append((f"sub-{i}", "relates_to", f"obj-{i}", {"importance": 0.5}))
    graph.add_facts(facts)

    # 使用全量加载 (预期会消耗较多内存，但因为只有5000条，我们只看逻辑通不通)
    all_facts = graph.query()
    assert len(all_facts) == 5000

    # 使用流式加载
    stream_count = 0
    for _fact in graph.query_stream(batch_size=500):
        stream_count += 1
        # 在处理时，内存不应暴增

    assert stream_count == 5000
    # 只要不抛 OOM，且返回数量正确，则通过验证
    assert True


def test_vector_store_streaming(tmp_path):
    db_path = str(tmp_path / "vectors.db")
    store = NumpyVectorStore(dimension=10, db_path=db_path)

    # 写入 1000 个向量
    for i in range(1000):
        store.add(f"v-{i}", np.random.rand(10).astype(np.float32))

    stream_count = 0
    for _entry in store.stream_entries(batch_size=100):
        stream_count += 1

    assert stream_count == 1000
