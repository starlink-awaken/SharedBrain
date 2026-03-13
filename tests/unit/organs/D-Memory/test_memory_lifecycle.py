"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Summary: Integration tests for Memory Lifecycle Engine.
---
"""
import pytest
import time
import os
from organs.D_Memory.organs.fact_graph import FactGraph, reset_graph
from organs.D_Memory.organs.lifecycle_engine import ActiveConsolidator, DecayModel
from organs.D_Memory.organs.archiver import MemoryArchiver

class TestMemoryLifecycle:
    @pytest.fixture
    def graph(self, tmp_path):
        db_path = str(tmp_path / "test_fact_graph.db")
        os.environ["BOS_ROOT"] = str(tmp_path)
        reset_graph()
        g = FactGraph(db_path=db_path)
        return g

    def test_decay_and_forgetting(self, graph):
        """测试记忆衰减与遗忘。"""
        # 添加一条极其不重要且古老的事实
        fact_id = graph.add_fact("old", "is", "useless", metadata={"importance": 0.05})
        
        # 模拟时间流逝（修改 timestamp）
        with graph._get_connection() as conn:
            # 设为 30 天前
            old_ts = time.time() - (30 * 24 * 3600)
            conn.execute("UPDATE fact_triples SET timestamp = ? WHERE id = ?", (old_ts, fact_id))
            conn.commit()
            
        consolidator = ActiveConsolidator(graph=graph)
        stats = consolidator.scan_and_process()
        
        assert stats["forgotten"] == 1
        assert len(graph.query(sub="old")) == 0

    def test_consolidation_and_archiving(self, graph):
        """测试记忆固化与归档。"""
        # 添加一条非常重要且频繁访问的事实
        fact_id = graph.add_fact("core", "is", "vital")
        for _ in range(10):
            graph.record_access(fact_id)
            
        consolidator = ActiveConsolidator(graph=graph)
        # 强制设置较高的初始重要性以触发固化
        with graph._get_connection() as conn:
            conn.execute("UPDATE fact_triples SET importance = 5.0 WHERE id = ?", (fact_id,))
            conn.commit()
            
        stats = consolidator.scan_and_process()
        assert stats["consolidated"] == 1
        
        # 验证 metadata
        fact = graph.query(sub="core")[0]
        import json
        meta = json.loads(fact["metadata"])
        assert meta["consolidated"] is True
        
        # 运行归档
        archiver = MemoryArchiver(graph=graph)
        count = archiver.archive_consolidated()
        
        assert count == 1
        assert len(graph.query(sub="core")) == 0
        
        # 验证归档目录
        archive_files = os.listdir(archiver.archive_dir)
        assert len(archive_files) > 0
        assert any("cold_memory" in f for f in archive_files)
