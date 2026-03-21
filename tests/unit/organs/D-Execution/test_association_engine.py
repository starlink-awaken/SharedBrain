import pytest
from organs.D_Execution.organs.engine.association_engine import AssociationEngine, ProceduralMapper
from organs.D_Memory.organs.fact_graph import FactGraph, Graph

def test_procedural_mapper():
    mapper = ProceduralMapper()
    facts = [
        {
            "sub": "failure:db_lock", 
            "pred": "resolved_by", 
            "obj": "patch:db.py",
            "metadata": '{"type": "procedural", "full_pattern": "database is locked", "patch_diff": "add timeout=10"}'
        },
        {
            "sub": "conceptA",
            "pred": "is",
            "obj": "conceptB"
        }
    ]
    
    hints = mapper.map_to_hints("I have a locked database", facts)
    assert len(hints) == 2
    assert "add timeout=10" in hints[0]
    assert "conceptA is conceptB" in hints[1]

def test_association_engine_heuristic(tmp_path):
    """验证启发式触发与缓存逻辑。"""
    engine = AssociationEngine()
    
    # 复杂度低，不触发
    hints = engine.trigger_association("simple task", complexity=0.5)
    assert hints == []
    
    # 手动存入一个 Mock 记忆到图谱 (为了隔离，我们使用局部的图谱实例，但因为全局状态，这里简单做一下 Mock)
    import organs.D_Memory.organs.fact_graph
    
    db_path = tmp_path / "assoc.db"
    test_graph = FactGraph(db_path=str(db_path))
    test_graph.add_fact(
        "failure:OOM", "resolved_by", "patch:gc.py", 
        {"type": "procedural", "full_pattern": "Out of memory", "patch_diff": "use generators"}
    )
    
    original_graph = organs.D_Memory.organs.fact_graph._fact_graph_singleton
    organs.D_Memory.organs.fact_graph._fact_graph_singleton = test_graph
    
    try:
        # 复杂度高，触发联想，并且关键词命中 (memory)
        hints = engine.trigger_association("Fix out of memory issue", complexity=0.9)
        assert len(hints) > 0
        assert "use generators" in hints[0]
        
        # 验证缓存生效
        # 我们暂时清空图谱，如果还有结果说明走了缓存
        empty_db_path = tmp_path / "empty_assoc.db"
        organs.D_Memory.organs.fact_graph._fact_graph_singleton = FactGraph(db_path=str(empty_db_path))
        cached_hints = engine.trigger_association("Fix out of memory issue", complexity=0.9)
        assert len(cached_hints) > 0
        assert cached_hints == hints
    finally:
        organs.D_Memory.organs.fact_graph._fact_graph_singleton = original_graph
