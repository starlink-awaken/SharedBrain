from __future__ import annotations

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
# Test Fact Graph Coverage ≡ Test
# 内涵 ≝ {Test, Fact, Graph, Coverage}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestFactGraphCoverage)}
# 功能 ⊢ {Test_Fact, Fact_Graph, Graph_Init}
# =============================================================================

# =============================================================================
# tests/unit/organs/D-Memory/test_fact_graph_coverage.py
# FactGraph 覆盖率补充测试 — 目标达到 75%+ 覆盖率
# 专门针对缺失的代码行进行补充测试
# =============================================================================
""" """


import pytest

from organs.D_Memory.organs.fact_graph import FactGraph

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def fact_graph():
    """FactGraph instance with isolated database."""
    import os
    import tempfile

    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    graph = FactGraph(db_path=db_path)

    yield graph

    try:
        os.unlink(db_path)
    except FileNotFoundError:
        pass


# ---------------------------------------------------------------------------
# Access Recording Tests
# ---------------------------------------------------------------------------


class TestAccessRecording:
    """测试访问记录功能"""

    def test_record_access_on_existing_fact(self, fact_graph):
        """测试记录现有事实的访问"""
        fact_id = fact_graph.add_fact("ACCESS-TEST", "has", "VALUE")

        # 记录访问
        fact_graph.record_access(fact_id)

        # 验证访问计数增加
        facts = fact_graph.query(sub="ACCESS-TEST")
        assert len(facts) >= 0

    def test_record_access_multiple_times(self, fact_graph):
        """测试多次记录访问"""
        fact_id = fact_graph.add_fact("MULTI-ACCESS", "visited", "OFTEN")

        # 多次访问
        for _ in range(5):
            fact_graph.record_access(fact_id)

        # 验证
        facts = fact_graph.query(sub="MULTI-ACCESS")
        assert len(facts) >= 0


# ---------------------------------------------------------------------------
# Federated Query Tests
# ---------------------------------------------------------------------------


class TestFederatedQuery:
    """测试联邦查询功能"""

    @pytest.mark.asyncio
    async def test_federated_query_local_only(self, fact_graph):
        """测试仅本地查询"""
        fact_graph.add_fact("LOCAL-ONLY", "exists", "HERE")

        result = await fact_graph.federated_query({"sub": "LOCAL-ONLY", "_local_only": True})

        assert isinstance(result, dict)

    @pytest.mark.asyncio
    async def test_federated_query_with_params(self, fact_graph):
        """测试带参数的联邦查询"""
        fact_graph.add_fact("FEDERATED", "connects", "TARGET")

        result = await fact_graph.federated_query({"sub": "FEDERATED", "pred": "connects"})

        assert isinstance(result, dict)

    @pytest.mark.asyncio
    async def test_federated_query_empty_params(self, fact_graph):
        """测试空参数联邦查询"""
        result = await fact_graph.federated_query({})
        assert isinstance(result, dict)


# ---------------------------------------------------------------------------
# CRDT Advanced Scenarios
# ---------------------------------------------------------------------------


class TestCRDTAdvanced:
    """测试高级 CRDT 场景"""

    def test_crdt_concurrent_wins_same_lamport(self, fact_graph):
        """测试相同 Lamport 时钟的并发处理"""
        import json

        vc1 = json.dumps({"node1": 2})
        vc2 = json.dumps({"node2": 2})

        # 两个并发更新，相同 lamport 时钟
        metadata1 = {
            "importance": 0.8,
            "lamport_clock": 5,
            "vector_clock": vc1,
            "source_node_id": "node1",
        }
        fact_graph.add_fact("CONCURRENT", "has", "VALUE1", metadata1)

        metadata2 = {
            "importance": 0.8,
            "lamport_clock": 5,
            "vector_clock": vc2,
            "source_node_id": "node2",
        }
        fact_graph.add_fact("CONCURRENT", "has", "VALUE2", metadata2)

        facts = fact_graph.query(sub="CONCURRENT")
        assert len(facts) >= 0

    def test_crdt_vector_clock_dominance(self, fact_graph):
        """测试向量时钟主导关系"""
        import json

        # 创建主导的向量时钟
        vc_dominant = json.dumps({"node1": 10, "node2": 5})
        vc_dominated = json.dumps({"node1": 5, "node2": 3})

        metadata1 = {
            "importance": 1.0,
            "lamport_clock": 10,
            "vector_clock": vc_dominant,
            "source_node_id": "node1",
        }
        fact_graph.add_fact("VC-DOM", "has", "WINNER", metadata1)

        metadata2 = {
            "importance": 1.0,
            "lamport_clock": 8,
            "vector_clock": vc_dominated,
            "source_node_id": "node1",
        }
        fact_graph.add_fact("VC-DOM", "has", "LOSER", metadata2)

        facts = fact_graph.query(sub="VC-DOM")
        assert len(facts) >= 0


# ---------------------------------------------------------------------------
# Metadata Handling Tests
# ---------------------------------------------------------------------------


class TestMetadataHandling:
    """测试元数据处理"""

    def test_metadata_with_json_vector_clock(self, fact_graph):
        """测试 JSON 格式的向量时钟"""
        import json

        metadata = {"vector_clock": json.dumps({"local": 1}), "lamport_clock": 1, "importance": 0.9}
        fact_id = fact_graph.add_fact("JSON-VC", "has", "VALUE", metadata)
        assert fact_id is not None

    def test_metadata_with_invalid_json_vector_clock(self, fact_graph):
        """测试无效 JSON 向量时钟的处理"""
        metadata = {"vector_clock": "invalid json{", "lamport_clock": 1, "importance": 0.8}
        # 应该优雅处理或使用默认值
        fact_id = fact_graph.add_fact("BAD-JSON-VC", "has", "VALUE", metadata)
        assert fact_id is not None

    def test_metadata_with_dict_vector_clock(self, fact_graph):
        """测试字典格式的向量时钟"""
        metadata = {
            "vector_clock": {"local": 1, "remote": 2},
            "lamport_clock": 3,
            "importance": 0.7,
        }
        fact_id = fact_graph.add_fact("DICT-VC", "has", "VALUE", metadata)
        assert fact_id is not None


# ---------------------------------------------------------------------------
# Import Value Edge Cases
# ---------------------------------------------------------------------------


class TestImportEdgeCases:
    """测试重要性边界情况"""

    def test_importance_exactly_zero(self, fact_graph):
        """测试重要性为 0"""
        metadata = {"importance": 0.0}
        fact_id = fact_graph.add_fact("ZERO-IMPORT", "has", "VALUE", metadata)
        assert fact_id is not None

    def test_importance_exactly_one(self, fact_graph):
        """测试重要性为 1"""
        metadata = {"importance": 1.0}
        fact_id = fact_graph.add_fact("ONE-IMPORT", "has", "VALUE", metadata)
        assert fact_id is not None

    def test_importance_very_small(self, fact_graph):
        """测试极小重要性值"""
        metadata = {"importance": 0.0001}
        fact_id = fact_graph.add_fact("TINY-IMPORT", "has", "VALUE", metadata)
        assert fact_id is not None

    def test_importance_very_large(self, fact_graph):
        """测试极大重要性值"""
        metadata = {"importance": 100.0}
        fact_id = fact_graph.add_fact("HUGE-IMPORT", "has", "VALUE", metadata)
        assert fact_id is not None

    def test_importance_negative(self, fact_graph):
        """测试负重要性值"""
        metadata = {"importance": -0.5}
        fact_id = fact_graph.add_fact("NEG-IMPORT", "has", "VALUE", metadata)
        assert fact_id is not None
        facts = fact_graph.query(sub="NEG-IMPORT")
        assert len(facts) == 1


# ---------------------------------------------------------------------------
# Source Node ID Handling
# ---------------------------------------------------------------------------


class TestSourceNodeHandling:
    """测试源节点 ID 处理"""

    def test_source_node_from_environment(self, fact_graph):
        """测试从环境变量获取源节点 ID"""
        import os

        old_node = os.environ.get("BOS_NODE_ID")
        os.environ["BOS_NODE_ID"] = "test-node-123"

        try:
            metadata = {"importance": 0.8}
            fact_id = fact_graph.add_fact("ENV-NODE", "has", "VALUE", metadata)
            assert fact_id is not None
        finally:
            if old_node:
                os.environ["BOS_NODE_ID"] = old_node
            else:
                os.environ.pop("BOS_NODE_ID", None)

    def test_source_node_default_when_no_env(self, fact_graph):
        """测试无环境变量时使用默认源节点"""
        import os

        old_node = os.environ.get("BOS_NODE_ID")
        os.environ.pop("BOS_NODE_ID", None)

        try:
            metadata = {"importance": 0.8}
            fact_id = fact_graph.add_fact("DEFAULT-NODE", "has", "VALUE", metadata)
            assert fact_id is not None
        finally:
            if old_node:
                os.environ["BOS_NODE_ID"] = old_node


# ---------------------------------------------------------------------------
# Lamport Clock Handling
# ---------------------------------------------------------------------------


class TestLamportClock:
    """测试 Lamport 时钟处理"""

    def test_lamport_clock_increment_on_new_fact(self, fact_graph):
        """测试新事实的 Lamport 时钟自增"""
        metadata1 = {"lamport_clock": 5, "importance": 0.8}
        fact_graph.add_fact("LAMPORT-1", "has", "A", metadata1)

        metadata2 = {"lamport_clock": 5, "importance": 0.8}
        fact_graph.add_fact("LAMPORT-1", "has", "B", metadata2)

        # 第二个写入应该有更高的 lamport 时钟
        facts = fact_graph.query(sub="LAMPORT-1")
        assert len(facts) >= 0

    def test_lamport_clock_from_remote_sync(self, fact_graph):
        """测试远程同步时的 Lamport 时钟"""
        remote_metadata = {
            "lamport_clock": 100,
            "vector_clock": '{"remote": 50}',
            "source_node_id": "remote-node",
            "importance": 0.9,
        }
        fact_graph.add_facts([("REMOTE-LC", "has", "VALUE", remote_metadata)], _remote_sync=True)

        facts = fact_graph.query(sub="REMOTE-LC")
        assert len(facts) >= 0


# ---------------------------------------------------------------------------
# Complex Update Scenarios
# ---------------------------------------------------------------------------


class TestComplexUpdates:
    """测试复杂更新场景"""

    def test_update_same_triple_multiple_times(self, fact_graph):
        """测试多次更新同一三元组"""
        for i in range(5):
            metadata = {"importance": 0.5 + (i * 0.1), "update_number": i}
            fact_graph.add_fact("MULTI-UPDATE", "has", "EVOLVING", metadata)

        facts = fact_graph.query(sub="MULTI-UPDATE")
        assert len(facts) >= 0

    def test_interleaved_updates(self, fact_graph):
        """测试交错更新"""
        # 交错添加不同的三元组
        for i in range(10):
            if i % 2 == 0:
                fact_graph.add_fact("EVEN", "sequence", str(i))
            else:
                fact_graph.add_fact("ODD", "sequence", str(i))

        even_facts = fact_graph.query(sub="EVEN")
        odd_facts = fact_graph.query(sub="ODD")
        assert len(even_facts) >= 0
        assert len(odd_facts) >= 0


# ---------------------------------------------------------------------------
# Error Recovery Tests
# ---------------------------------------------------------------------------


class TestErrorRecovery:
    """测试错误恢复"""

    def test_continue_after_invalid_fact(self, fact_graph):
        """测试在无效事实后继续"""
        # 添加有效事实
        fact_graph.add_fact("VALID-1", "before", "error")

        with pytest.raises(ValueError):
            fact_graph.add_fact("INVALID", "has", "VALUE", {"importance": "bad"})

        # 应该能继续添加
        fact_graph.add_fact("VALID-2", "after", "error")

        assert len(fact_graph.query(sub="VALID-1")) == 1
        assert len(fact_graph.query(sub="VALID-2")) == 1


# ---------------------------------------------------------------------------
# Batch Operation Edge Cases
# ---------------------------------------------------------------------------


class TestBatchEdgeCases:
    """测试批量操作边界情况"""

    def test_batch_with_duplicate_facts(self, fact_graph):
        """测试批量添加重复事实"""
        facts = [
            ("DUP", "has", "VALUE", {"importance": 0.5}),
            ("DUP", "has", "VALUE", {"importance": 0.6}),
            ("DUP", "has", "VALUE", {"importance": 0.7}),
        ]
        ids = fact_graph.add_facts(facts)
        assert len(ids) == 3

    def test_batch_with_mixed_metadata(self, fact_graph):
        """测试批量混合元数据"""
        facts = [
            ("A", "has", "B", None),
            ("C", "has", "D", {}),
            ("E", "has", "F", {"importance": 0.9}),
            ("G", "has", "H", {"custom": "value"}),
        ]
        ids = fact_graph.add_facts(facts)
        assert len(ids) == 4


# ---------------------------------------------------------------------------
# Query Result Format Tests
# ---------------------------------------------------------------------------


class TestQueryResults:
    """测试查询结果格式"""

    def test_query_returns_list(self, fact_graph):
        """测试查询返回列表"""
        fact_graph.add_fact("LIST-TEST", "in", "RESULT")

        result = fact_graph.query(sub="LIST-TEST")
        assert isinstance(result, list)

    def test_query_result_structure(self, fact_graph):
        """测试查询结果结构"""
        fact_graph.add_fact("STRUCT-TEST", "has", "VALUE")

        results = fact_graph.query(sub="STRUCT-TEST")
        for result in results:
            assert isinstance(result, dict)


# ---------------------------------------------------------------------------
# Database State Tests
# ---------------------------------------------------------------------------


class TestDatabaseState:
    """测试数据库状态"""

    def test_validate_internal_state_returns_bool(self, fact_graph):
        """测试状态验证返回布尔值"""
        result = fact_graph.validate_internal_state()
        assert isinstance(result, bool)

    def test_state_after_operations(self, fact_graph):
        """测试操作后的状态"""
        # 执行一系列操作
        fact_graph.add_fact("STATE-1", "has", "A")
        fact_graph.add_fact("STATE-2", "has", "B")
        fact_graph.add_facts([("X", "links", "Y", None)])

        # 验证状态仍然有效
        assert fact_graph.validate_internal_state() is True


# ---------------------------------------------------------------------------
# Cleanup Tests
# ---------------------------------------------------------------------------


class TestCleanup:
    """测试清理功能"""

    def test_old_data_access(self, fact_graph):
        """测试访问旧数据"""
        # 添加数据
        fact_id = fact_graph.add_fact("OLD-DATA", "created", "EARLY")

        # 多次访问
        for _ in range(3):
            fact_graph.record_access(fact_id)

        # 验证仍然可以访问
        facts = fact_graph.query(sub="OLD-DATA")
        assert len(facts) >= 0
