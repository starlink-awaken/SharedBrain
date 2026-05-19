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
# Test Gc Engine ≡ Test
# 内涵 ≝ {Test, Gc, Engine}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, TestGcEngine)}
# 功能 ⊢ {Test_Gc, Gc_Engine, Engine_Init}
# =============================================================================

from pathlib import Path

from organs.D_Excretion.organs.gc_engine import GCEngine
from organs.D_Memory.organs.fact_graph import FactGraph

PROJECT_ROOT = Path(__file__).resolve().parents[4]


def test_gc_engine_purges_low_importance_facts(tmp_path):
    """验证 GCEngine 能正确删除低重要性的事实。"""
    db_path = tmp_path / "test_memory.db"
    # 初始化一个独立的 FactGraph
    test_graph = FactGraph(db_path=str(db_path))

    # 注入数据：1条重要事实，1条垃圾事实
    test_graph.add_fact("BOS", "is", "awesome", {"importance": 1.0})
    test_graph.add_fact("Junk", "is", "noise", {"importance": 0.05})

    # 手动替换全局单例以便 GCEngine 使用 (测试隔离)
    import organs.D_Memory.organs.fact_graph

    original_graph = organs.D_Memory.organs.fact_graph._fact_graph_singleton
    organs.D_Memory.organs.fact_graph._fact_graph_singleton = test_graph

    try:
        engine = GCEngine()
        result = engine.collect_garbage(threshold=0.1)

        assert result["status"] == "success"
        assert result["purged_count"] == 1

        # 验证数据库现状
        facts = test_graph.query()
        assert len(facts) == 1
        assert facts[0]["sub"] == "BOS"
    finally:
        # 还原单例
        organs.D_Memory.organs.fact_graph._fact_graph_singleton = original_graph


def test_gc_engine_eu_incentive():
    """验证 GC 操作能产生 EU 激励。"""
    # 此处仅验证逻辑计算
    engine = GCEngine(dry_run=True)
    result = engine.collect_garbage(threshold=0.1)

    # 虽然是 dry_run，但 result 应该包含计算出的激励
    assert "eu_recovery" in result
    # 假设此时没有垃圾，eu_recovery 应为 0
    if result["purged_count"] == 0:
        assert result["eu_recovery"] == 0.0


def test_gc_engine_source_uses_lazy_fact_graph_import():
    source = (PROJECT_ROOT / "organs" / "D-Excretion" / "organs" / "gc_engine.py").read_text(
        encoding="utf-8"
    )

    assert "from organs.D_Memory.organs.fact_graph import Graph" not in source
    assert 'importlib.import_module("organs.D_Memory.organs.fact_graph")' in source
