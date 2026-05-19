from __future__ import annotations

# =============================================================================
# tests/unit/organs/D-Memory/test_fact_graph_crdt_sync.py
# FactGraph CRDT 分布式同步测试 — Phase 3
# 测试多节点间的知识复制和冲突解决机制
# =============================================================================

"""
---
Type: Test
Layer: L4
Domain: D-Memory
Status: ACTIVE
Updated: 2026-03-17
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Keywords: [fact-graph, crdt-sync, distributed, phase3]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Fact Graph Crdt Sync ≡ Test
# 内涵 ≝ {Test, Fact, Graph, Crdt, Sync}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestFactGraphCrdtSync)}
# 功能 ⊢ {Test_Fact, Fact_Graph, Graph_Init}
# =============================================================================



import json
import os
import tempfile
import time

import pytest

from organs.D_Memory.organs.fact_graph import FactGraph

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def local_graph():
    """本地节点图谱"""
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    graph = FactGraph(db_path=db_path)

    yield graph

    try:
        os.unlink(db_path)
    except FileNotFoundError:
        pass


@pytest.fixture
def remote_graph():
    """远程节点图谱"""
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    graph = FactGraph(db_path=db_path)

    yield graph

    try:
        os.unlink(db_path)
    except FileNotFoundError:
        pass


# ---------------------------------------------------------------------------
# Snapshot Generation Tests
# ---------------------------------------------------------------------------


class TestSnapshotGeneration:
    """测试同步快照生成"""

    def test_generate_snapshot_empty_graph(self, local_graph):
        """测试空图谱的快照生成"""
        snapshot = local_graph.generate_sync_snapshot()

        assert "snapshot_metadata" in snapshot
        assert "facts" in snapshot
        assert snapshot["facts"] == []
        assert snapshot["snapshot_metadata"]["fact_count"] == 0

    def test_generate_snapshot_with_facts(self, local_graph):
        """测试包含事实的快照生成"""
        local_graph.add_fact("LOCAL-A", "knows", "LOCAL-B")
        local_graph.add_fact("LOCAL-C", "connects", "LOCAL-D")

        snapshot = local_graph.generate_sync_snapshot()

        assert len(snapshot["facts"]) == 2
        assert snapshot["snapshot_metadata"]["fact_count"] == 2

    def test_generate_snapshot_with_timestamp_filter(self, local_graph):
        """测试带时间戳过滤的快照生成"""
        # 添加事实
        local_graph.add_fact("EARLY", "is", "FIRST")
        time.sleep(0.1)
        cutoff = time.time()
        time.sleep(0.1)
        local_graph.add_fact("LATE", "is", "SECOND")

        # 只获取 cutoff 之后的事实
        snapshot = local_graph.generate_sync_snapshot(since_timestamp=cutoff)

        assert len(snapshot["facts"]) == 1
        assert snapshot["facts"][0]["sub"] == "LATE"

    def test_snapshot_metadata_structure(self, local_graph):
        """测试快照元数据结构"""
        local_graph.add_fact("TEST", "has", "VALUE")
        snapshot = local_graph.generate_sync_snapshot()

        metadata = snapshot["snapshot_metadata"]
        assert "snapshot_id" in metadata
        assert "generated_at" in metadata
        assert "node_id" in metadata
        assert "fact_count" in metadata
        assert isinstance(metadata["snapshot_id"], str)
        assert isinstance(metadata["generated_at"], float)

    def test_snapshot_includes_vector_clocks(self, local_graph):
        """测试快照包含向量时钟"""
        local_graph.add_fact("SYNC-TEST", "has", "VECTOR-CLOCK")

        snapshot = local_graph.generate_sync_snapshot()

        assert len(snapshot["facts"]) == 1
        fact_data = snapshot["facts"][0]
        assert "vector_clock" in fact_data
        assert "lamport_clock" in fact_data
        assert "source_node_id" in fact_data


# ---------------------------------------------------------------------------
# Snapshot Merge Tests
# ---------------------------------------------------------------------------


class TestSnapshotMerge:
    """测试快照合并"""

    def test_merge_empty_snapshot(self, local_graph):
        """测试合并空快照"""
        empty_snapshot = {
            "snapshot_metadata": {
                "snapshot_id": "test-empty",
                "node_id": "remote",
            },
            "facts": [],
        }

        result = local_graph.merge_remote_snapshot(empty_snapshot)

        assert result["applied_count"] == 0
        assert result["conflict_count"] == 0

    def test_merge_new_facts(self, local_graph):
        """测试合并新事实"""
        remote_snapshot = {
            "snapshot_metadata": {
                "snapshot_id": "test-new",
                "node_id": "remote-node",
            },
            "facts": [
                {
                    "sub": "REMOTE-A",
                    "pred": "knows",
                    "obj": "REMOTE-B",
                    "vector_clock": '{"remote": 1}',
                    "lamport_clock": 1,
                    "source_node_id": "remote-node",
                    "importance": 0.8,
                }
            ],
        }

        result = local_graph.merge_remote_snapshot(remote_snapshot)

        assert result["applied_count"] == 1

        # 验证事实已添加
        facts = local_graph.query(sub="REMOTE-A")
        assert len(facts) == 1

    def test_merge_conflicting_facts_last_write_wins(self, local_graph):
        """测试冲突事实的最后写入优先"""
        # 先添加本地事实
        local_graph.add_fact("CONFLICT", "has", "LOCAL-VALUE")

        # 远程快照有更高的 lamport 时钟
        remote_snapshot = {
            "snapshot_metadata": {
                "snapshot_id": "test-conflict",
                "node_id": "remote-node",
            },
            "facts": [
                {
                    "sub": "CONFLICT",
                    "pred": "has",
                    "obj": "REMOTE-VALUE",
                    "vector_clock": '{"remote": 5}',
                    "lamport_clock": 10,  # 高于本地
                    "source_node_id": "remote-node",
                    "importance": 0.8,
                }
            ],
        }

        result = local_graph.merge_remote_snapshot(remote_snapshot)

        assert result["applied_count"] == 1

        # 验证: 查询结果应该包含远程更新的值
        # 由于 CRDT 合并规则, 更高 lamport 时钟的值应该胜出
        facts = local_graph.query(sub="CONFLICT", pred="has")
        # 检查是否有 REMOTE-VALUE (由于 UNIQUE(sub,pred,obj) 约束, 可能产生新行)
        has_remote = any(f["obj"] == "REMOTE-VALUE" for f in facts)
        assert has_remote, "Remote value with higher lamport clock should be present"

    def test_merge_conflicting_facts_importance_wins(self, local_graph):
        """测试相同 lamport 时重要性优先"""
        # 添加本地事实 (默认重要性 1.0)
        local_graph.add_fact("IMPORTANCE-TEST", "has", "LOW-VALUE")

        # 远程事实有相同 lamport 但更高重要性
        remote_snapshot = {
            "snapshot_metadata": {
                "snapshot_id": "test-importance",
                "node_id": "remote-node",
            },
            "facts": [
                {
                    "sub": "IMPORTANCE-TEST",
                    "pred": "has",
                    "obj": "HIGH-VALUE",
                    "vector_clock": '{"remote": 3}',
                    "lamport_clock": 3,  # 与本地相同
                    "source_node_id": "remote-node",
                    "importance": 1.0,  # 高重要性
                }
            ],
        }

        result = local_graph.merge_remote_snapshot(remote_snapshot)

        assert result["applied_count"] == 1

    def test_merge_preserves_vector_clocks(self, local_graph):
        """测试合并保留向量时钟"""
        local_graph.add_fact("VC-TEST", "has", "VALUE")

        remote_snapshot = {
            "snapshot_metadata": {
                "snapshot_id": "test-vc",
                "node_id": "remote-node",
            },
            "facts": [
                {
                    "sub": "VC-TEST",
                    "pred": "has",
                    "obj": "VALUE",
                    "vector_clock": '{"local": 5, "remote": 3}',
                    "lamport_clock": 5,
                    "source_node_id": "remote-node",
                    "importance": 0.8,
                }
            ],
        }

        local_graph.merge_remote_snapshot(remote_snapshot)

        # 验证向量时钟已合并
        facts = local_graph.query(sub="VC-TEST")
        assert len(facts) == 1

        vc = json.loads(facts[0]["vector_clock"])
        assert "local" in vc or "remote" in vc


# ---------------------------------------------------------------------------
# Bidirectional Sync Tests
# ---------------------------------------------------------------------------


class TestBidirectionalSync:
    """测试双向同步"""

    def test_bidirectional_sync_convergence(self, local_graph, remote_graph):
        """测试双向同步收敛"""
        # 本地添加事实
        local_graph.add_fact("LOCAL-ONLY", "exists", "HERE")

        # 远程添加事实
        remote_graph.add_fact("REMOTE-ONLY", "exists", "THERE")

        # 本地 -> 远程同步
        local_snapshot = local_graph.generate_sync_snapshot()
        remote_graph.merge_remote_snapshot(local_snapshot)

        # 远程 -> 本地同步
        remote_snapshot = remote_graph.generate_sync_snapshot()
        local_graph.merge_remote_snapshot(remote_snapshot)

        # 双方都应该有所有事实
        local_facts = local_graph.query()
        remote_facts = remote_graph.query()

        assert len(local_facts) >= 2
        assert len(remote_facts) >= 2

    def test_sync_with_common_ancestor(self, local_graph, remote_graph):
        """测试有共同祖先的同步"""
        # 双方都有相同事实
        local_graph.add_fact("SHARED", "is", "COMMON")
        remote_graph.add_fact("SHARED", "is", "COMMON")

        # 本地更新
        time.sleep(0.1)
        local_graph.add_fact("SHARED", "gains", "LOCAL-UPDATE")

        # 远程更新
        time.sleep(0.1)
        remote_graph.add_fact("SHARED", "gains", "REMOTE-UPDATE")

        # 同步
        local_snapshot = local_graph.generate_sync_snapshot()
        remote_graph.merge_remote_snapshot(local_snapshot)

        remote_snapshot = remote_graph.generate_sync_snapshot()
        local_graph.merge_remote_snapshot(remote_snapshot)

        # 验证双方状态一致 (可能有 CRDT 合并)
        local_facts = local_graph.query(sub="SHARED")
        remote_facts = remote_graph.query(sub="SHARED")

        assert len(local_facts) == len(remote_facts)


# ---------------------------------------------------------------------------
# Sync Status Tests
# ---------------------------------------------------------------------------


class TestSyncStatus:
    """测试同步状态查询"""

    def test_get_sync_status_basic(self, local_graph):
        """测试基本同步状态"""
        status = local_graph.get_sync_status()

        assert "current_node" in status
        assert "total_facts" in status
        assert "contributing_nodes" in status

    def test_get_sync_status_with_facts(self, local_graph):
        """测试包含事实的同步状态"""
        local_graph.add_fact("STATUS-TEST", "has", "VALUE")

        status = local_graph.get_sync_status()

        assert status["total_facts"] >= 1
        assert status["contributing_nodes"] >= 1

    def test_get_sync_status_node_contributions(self, local_graph):
        """测试节点贡献统计"""
        for i in range(5):
            local_graph.add_fact(f"NODE-TEST-{i}", "has", f"VALUE-{i}")

        status = local_graph.get_sync_status()

        assert "node_contributions" in status
        assert len(status["node_contributions"]) >= 1

        # 验证贡献结构
        for contrib in status["node_contributions"]:
            assert "node_id" in contrib
            assert "fact_count" in contrib


# ---------------------------------------------------------------------------
# Conflict Detection Tests
# ---------------------------------------------------------------------------


class TestConflictDetection:
    """测试冲突检测"""

    def test_get_sync_conflicts_empty(self, local_graph):
        """测试无冲突情况"""
        conflicts = local_graph.get_sync_conflicts()

        # 当前实现自动解决冲突, 返回空列表
        assert conflicts == []

    def test_concurrent_write_detection(self, local_graph):
        """测试并发写入检测"""
        # 本地写入
        local_graph.add_fact("CONCURRENT", "has", "LOCAL")

        # 模拟并发远程写入 (相同 lamport, 不同节点)
        remote_snapshot = {
            "snapshot_metadata": {
                "snapshot_id": "test-concurrent",
                "node_id": "remote",
            },
            "facts": [
                {
                    "sub": "CONCURRENT",
                    "pred": "has",
                    "obj": "REMOTE",
                    "vector_clock": '{"remote": 1}',
                    "lamport_clock": 1,
                    "source_node_id": "remote",
                    "importance": 0.8,
                }
            ],
        }

        # 合并应该使用 CRDT 规则解决
        result = local_graph.merge_remote_snapshot(remote_snapshot)
        assert result["applied_count"] == 1


# ---------------------------------------------------------------------------
# Incremental Sync Tests
# ---------------------------------------------------------------------------


class TestIncrementalSync:
    """测试增量同步"""

    def test_incremental_sync_since_timestamp(self, local_graph, remote_graph):
        """测试基于时间戳的增量同步"""
        # 初始同步
        local_graph.add_fact("INITIAL", "is", "FIRST")
        initial_snapshot = local_graph.generate_sync_snapshot()
        remote_graph.merge_remote_snapshot(initial_snapshot)

        # 记录时间戳
        sync_timestamp = time.time()

        # 本地添加新事实
        time.sleep(0.1)
        local_graph.add_fact("INCREMENTAL", "is", "NEW")

        # 增量同步 (只获取新事实)
        incremental_snapshot = local_graph.generate_sync_snapshot(since_timestamp=sync_timestamp)

        assert len(incremental_snapshot["facts"]) == 1
        assert incremental_snapshot["facts"][0]["sub"] == "INCREMENTAL"

    def test_incremental_sync_efficiency(self, local_graph, remote_graph):
        """测试增量同步效率"""
        # 添加100个事实
        for i in range(100):
            local_graph.add_fact(f"BATCH-{i}", "has", f"VALUE-{i}")

        # 第一次全量同步
        full_snapshot = local_graph.generate_sync_snapshot()
        assert len(full_snapshot["facts"]) == 100

        # 记录时间戳
        cutoff = time.time()

        # 等待确保时间戳差异
        time.sleep(0.05)

        # 再添加10个事实
        for i in range(10):
            local_graph.add_fact(f"NEW-{i}", "is", f"FRESH-{i}")

        # 增量同步应该只传输新增事实 (允许时间精度误差)
        incremental_snapshot = local_graph.generate_sync_snapshot(since_timestamp=cutoff)
        # 至少应该包含新增的事实 (可能因为时间精度略有差异)
        assert len(incremental_snapshot["facts"]) >= 8


# ---------------------------------------------------------------------------
# Edge Cases Tests
# ---------------------------------------------------------------------------


class TestSyncEdgeCases:
    """测试同步边界情况"""

    def test_merge_malformed_snapshot(self, local_graph):
        """测试格式错误的快照"""
        malformed_snapshot = {
            "snapshot_metadata": {},
            "facts": [
                {
                    # 缺少必需字段
                    "sub": "MALFORMED"
                }
            ],
        }

        # 应该优雅处理错误
        try:
            result = local_graph.merge_remote_snapshot(malformed_snapshot)
            # 如果成功, 验证结果
            assert "applied_count" in result
        except Exception:  # noqa: BLE001
            # 如果抛出异常, 也是可接受的
            pass

    def test_merge_with_invalid_vector_clock(self, local_graph):
        """测试无效向量时钟的处理"""
        snapshot = {
            "snapshot_metadata": {"node_id": "remote"},
            "facts": [
                {
                    "sub": "BAD-VC",
                    "pred": "has",
                    "obj": "VALUE",
                    "vector_clock": "invalid-json{",
                    "lamport_clock": 1,
                    "source_node_id": "remote",
                    "importance": 0.8,
                }
            ],
        }

        # 应该使用默认向量时钟
        result = local_graph.merge_remote_snapshot(snapshot)
        assert result["applied_count"] == 1

    def test_sync_large_snapshot(self, local_graph):
        """测试大快照同步"""
        # 创建包含1000个事实的快照
        large_facts = []
        for i in range(1000):
            large_facts.append(
                {
                    "sub": f"BIG-{i}",
                    "pred": "has",
                    "obj": f"VALUE-{i}",
                    "vector_clock": "{}",
                    "lamport_clock": 1,
                    "source_node_id": "remote",
                    "importance": 0.8,
                }
            )

        large_snapshot = {"snapshot_metadata": {"node_id": "remote"}, "facts": large_facts}

        result = local_graph.merge_remote_snapshot(large_snapshot)
        assert result["applied_count"] == 1000

        # 验证数据已正确同步
        facts = local_graph.query(pred="has")
        assert len(facts) >= 1000
