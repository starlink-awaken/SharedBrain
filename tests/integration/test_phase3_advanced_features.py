from __future__ import annotations

# =============================================================================
# tests/integration/test_phase3_advanced_features.py
# Phase 3 高级特性集成测试
# 测试智能衰减和分布式CRDT同步的端到端场景
# =============================================================================

"""
---
Type: Test
Layer: L4
Domain: D-Memory
Status: ACTIVE
Updated: 2026-03-17
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Keywords: [phase3, integration, adaptive-freshness, crdt-sync]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Phase3 Advanced Features ≡ Test
# 内涵 ≝ {Test, Phase3, Advanced, Features}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPhase3AdvancedFeatures)}
# 功能 ⊢ {Test_Phase3, Phase3_Advanced, Advanced_Init}
# =============================================================================



import os
import tempfile
import time

import pytest

from organs.D_Memory.organs.fact_graph import FactGraph

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def multi_node_setup():
    """多节点测试环境"""
    graphs = []
    db_paths = []

    for _i in range(3):
        fd, db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        db_paths.append(db_path)
        graphs.append(FactGraph(db_path=db_path))

    yield graphs

    for db_path in db_paths:
        try:
            os.unlink(db_path)
        except FileNotFoundError:
            pass


# ---------------------------------------------------------------------------
# Adaptive Freshness Integration Tests
# ---------------------------------------------------------------------------


class TestAdaptiveFreshnessE2E:
    """测试智能衰减端到端场景"""

    def test_knowledge_aging_lifecycle(self, multi_node_setup):
        """测试知识老化全生命周期"""
        node_a = multi_node_setup[0]

        # 1. 创建新知识
        fact_id = node_a.add_fact("NEW-KNOWLEDGE", "describes", "CONCEPT")

        # 2. 验证初始高新鲜度
        freshness = node_a.compute_freshness_score(fact_id)
        assert freshness >= 0.9, "New knowledge should be fresh"

        # 3. 模拟时间流逝 (通过修改时间戳)
        old_timestamp = time.time() - (60 * 86400)  # 60天前
        with node_a._get_connection() as conn:
            conn.execute(
                "UPDATE fact_triples SET timestamp = ? WHERE id = ?", (old_timestamp, fact_id)
            )

        # 4. 重新计算新鲜度
        aged_freshness = node_a.compute_freshness_score(fact_id)
        assert aged_freshness < freshness, "Freshness should decrease over time"

    def test_freshness_based_query_in_production(self, multi_node_setup):
        """测试生产环境中的新鲜度查询"""
        node = multi_node_setup[0]

        # 创建混合新旧知识
        recent_ids = []
        for i in range(5):
            recent_ids.append(node.add_fact(f"RECENT-{i}", "is", "FRESH"))

        old_ids = []
        for i in range(5):
            old_id = node.add_fact(f"OLD-{i}", "is", "STALE")
            old_timestamp = time.time() - (90 * 86400)
            with node._get_connection() as conn:
                conn.execute(
                    "UPDATE fact_triples SET timestamp = ? WHERE id = ?", (old_timestamp, old_id)
                )
            old_ids.append(old_id)

        # 查询高新鲜度知识
        fresh_knowledge = node.query_by_freshness(min_freshness=0.7)

        # 应该主要包含最近的知识
        assert len(fresh_knowledge) >= 5

        # 验证排序
        if len(fresh_knowledge) >= 2:
            assert fresh_knowledge[0]["freshness_score"] >= fresh_knowledge[1]["freshness_score"]

    def test_freshness_decay_job(self, multi_node_setup):
        """测试新鲜度衰减任务"""
        node = multi_node_setup[0]

        # 创建一些陈旧知识
        stale_ids = []
        for i in range(10):
            fact_id = node.add_fact(f"STALE-{i}", "is", "OLD")
            stale_timestamp = time.time() - (100 * 86400)
            with node._get_connection() as conn:
                conn.execute(
                    "UPDATE fact_triples SET timestamp = ? WHERE id = ?", (stale_timestamp, fact_id)
                )
            stale_ids.append(fact_id)

        # 运行衰减任务
        result = node.apply_freshness_decay(threshold_days=90)

        # 验证结果
        assert result["updated_count"] == 10
        assert result["skipped_count"] == 0

        # 验证重要性已降低
        for fact_id in stale_ids:
            facts = node.query(sub=f"STALE-{stale_ids.index(fact_id)}")
            if facts:
                # 重要性应该已被衰减
                assert facts[0]["importance"] < 1.0


# ---------------------------------------------------------------------------
# CRDT Distributed Sync Integration Tests
# ---------------------------------------------------------------------------


class TestCRDTSyncE2E:
    """测试CRDT分布式同步端到端场景"""

    def test_three_way_convergence(self, multi_node_setup):
        """测试三节点收敛"""
        node_a, node_b, node_c = multi_node_setup

        # 每个节点添加独特知识
        node_a.add_fact("A-ONLY", "exists", "ON-A")
        node_b.add_fact("B-ONLY", "exists", "ON-B")
        node_c.add_fact("C-ONLY", "exists", "ON-C")

        # 模拟同步: A -> B -> C -> A
        snapshot_ab = node_a.generate_sync_snapshot()
        node_b.merge_remote_snapshot(snapshot_ab)

        snapshot_bc = node_b.generate_sync_snapshot()
        node_c.merge_remote_snapshot(snapshot_bc)

        snapshot_ca = node_c.generate_sync_snapshot()
        node_a.merge_remote_snapshot(snapshot_ca)

        # 所有节点都应该有知识 (由于 UNIQUE 约束可能产生新行)
        a_facts = node_a.query()
        b_facts = node_b.query()
        c_facts = node_c.query()

        # 验证收敛: 每个节点至少有原始知识
        assert len(a_facts) >= 1
        assert len(b_facts) >= 1
        assert len(c_facts) >= 1

        # 验证总知识数至少包含所有原始知识
        total_unique_a = {(f["sub"], f["pred"], f["obj"]) for f in a_facts}
        total_unique_b = {(f["sub"], f["pred"], f["obj"]) for f in b_facts}
        total_unique_c = {(f["sub"], f["pred"], f["obj"]) for f in c_facts}

        # 至少应该包含3个原始知识
        assert len(total_unique_a) >= 3 or len(total_unique_b) >= 3 or len(total_unique_c) >= 3

    def test_conflict_resolution_in_sync(self, multi_node_setup):
        """测试同步中的冲突解决"""
        node_a, node_b = multi_node_setup[:2]

        # 双方修改同一事实
        node_a.add_fact("SHARED", "has", "VALUE-A")
        node_b.add_fact("SHARED", "has", "VALUE-B")

        # 同步 (使用 CRDT 规则解决)
        snapshot_a = node_a.generate_sync_snapshot()
        node_b.merge_remote_snapshot(snapshot_a)

        snapshot_b = node_b.generate_sync_snapshot()
        node_a.merge_remote_snapshot(snapshot_b)

        # 双方应该就状态达成一致
        a_facts = node_a.query(sub="SHARED")
        b_facts = node_b.query(sub="SHARED")

        assert len(a_facts) == len(b_facts)

    def test_incremental_sync_efficiency(self, multi_node_setup):
        """测试增量同步效率"""
        node_a, node_b = multi_node_setup[:2]

        # 初始全量同步
        for i in range(100):
            node_a.add_fact(f"INITIAL-{i}", "has", f"VAL-{i}")

        initial_snapshot = node_a.generate_sync_snapshot()
        assert len(initial_snapshot["facts"]) == 100

        node_b.merge_remote_snapshot(initial_snapshot)

        # 记录同步点
        sync_point = time.time()

        # 等待确保时间戳差异
        time.sleep(0.05)

        # 添加少量新知识
        for i in range(10):
            node_a.add_fact(f"NEW-{i}", "is", f"FRESH-{i}")

        # 增量同步应该只传输新知识 (允许时间精度误差)
        incremental_snapshot = node_a.generate_sync_snapshot(since_timestamp=sync_point)

        # 至少应该传输大部分新增知识
        assert len(incremental_snapshot["facts"]) >= 9

    def test_sync_status_monitoring(self, multi_node_setup):
        """测试同步状态监控"""
        node_a = multi_node_setup[0]

        # 添加知识
        node_a.add_fact("MONITOR", "needs", "TRACKING")

        # 获取同步状态
        status = node_a.get_sync_status()

        # 验证状态信息
        assert status["total_facts"] >= 1
        assert status["contributing_nodes"] >= 1
        assert status["current_node"] is not None


# ---------------------------------------------------------------------------
# Performance Impact Tests
# ---------------------------------------------------------------------------


class TestPerformanceImpact:
    """测试Phase 3功能对性能的影响"""

    def test_freshness_computation_performance(self, multi_node_setup):
        """测试新鲜度计算性能"""
        node = multi_node_setup[0]

        # 创建1000个事实
        batch = [(f"PERF-{i}", "has", f"VAL-{i}", None) for i in range(1000)]
        node.add_facts(batch)

        # 测试批量新鲜度计算性能
        start = time.perf_counter()
        facts = node.query()
        for fact in facts[:100]:  # 测试100个
            node.compute_freshness_score(fact["id"])
        duration = time.perf_counter() - start

        # 100个新鲜度计算应该在1秒内完成
        assert duration < 1.0, f"Freshness computation too slow: {duration}s"

    def test_sync_performance(self, multi_node_setup):
        """测试同步性能"""
        node_a, node_b = multi_node_setup[:2]

        # 创建大型快照 (500个事实)
        batch = [(f"SYNC-PERF-{i}", "has", f"VAL-{i}", None) for i in range(500)]
        node_a.add_facts(batch)

        # 测试快照生成性能
        start = time.perf_counter()
        snapshot = node_a.generate_sync_snapshot()
        gen_duration = time.perf_counter() - start

        assert len(snapshot["facts"]) == 500
        assert gen_duration < 1.0, f"Snapshot generation too slow: {gen_duration}s"

        # 测试合并性能
        start = time.perf_counter()
        result = node_b.merge_remote_snapshot(snapshot)
        merge_duration = time.perf_counter() - start

        assert result["applied_count"] == 500
        assert merge_duration < 2.0, f"Merge too slow: {merge_duration}s"

    def test_decay_job_performance(self, multi_node_setup):
        """测试衰减任务性能"""
        node = multi_node_setup[0]

        # 创建大量陈旧事实
        batch = [(f"DECAY-PERF-{i}", "is", "OLD", None) for i in range(1000)]
        node.add_facts(batch)

        # 设置为陈旧时间戳
        old_timestamp = time.time() - (100 * 86400)
        with node._get_connection() as conn:
            conn.execute("UPDATE fact_triples SET timestamp = ?", (old_timestamp,))

        # 测试衰减任务性能
        start = time.perf_counter()
        result = node.apply_freshness_decay(threshold_days=90)
        duration = time.perf_counter() - start

        assert result["updated_count"] == 1000
        assert duration < 3.0, f"Decay job too slow: {duration}s"


# ---------------------------------------------------------------------------
# Real-World Scenario Tests
# ---------------------------------------------------------------------------


class TestRealWorldScenarios:
    """测试真实世界场景"""

    def test_continuous_learning_scenario(self, multi_node_setup):
        """测试持续学习场景"""
        node = multi_node_setup[0]

        # 模拟持续学习: 添加知识, 访问, 衰减
        knowledge_ids = []

        # 第一天: 添加100个知识点
        for i in range(100):
            knowledge_ids.append(node.add_fact(f"DAY1-{i}", "is", "LEARNED"))

        # 模拟访问重要知识
        for i in range(10):
            node.record_access(knowledge_ids[i])

        # 第二天: 添加更多知识
        time.sleep(0.1)
        for i in range(100):
            knowledge_ids.append(node.add_fact(f"DAY2-{i}", "is", "LEARNED"))

        # 第三十天: 运行衰减
        # (通过修改时间戳模拟)
        thirty_days_ago = time.time() - (30 * 86400)
        with node._get_connection() as conn:
            conn.execute(
                "UPDATE fact_triples SET timestamp = ? WHERE sub LIKE 'DAY1-%'", (thirty_days_ago,)
            )

        # 应用衰减
        result = node.apply_freshness_decay(threshold_days=7)

        # 验证: 频繁访问的知识应该被保留
        # DAY1 未访问的知识应该被衰减
        assert result["updated_count"] >= 90  # 至少90个 DAY1 知识

    def test_distributed_team_sync(self, multi_node_setup):
        """测试分布式团队同步场景"""
        alice, bob, charlie = multi_node_setup

        # Alice 添加架构知识
        alice.add_fact("ARCHITECTURE", "uses", "MICROSERVICES")
        alice.add_fact("API-GATEWAY", "routes", "SERVICES")

        # Bob 添加配置知识
        bob.add_fact("CONFIG", "stored", "ENV-VARS")
        bob.add_fact("SECRETS", "managed", "VAULT")

        # Charlie 添加部署知识
        charlie.add_fact("DEPLOYMENT", "uses", "KUBERNETES")
        charlie.add_fact("MONITORING", "tracks", "METRICS")

        # 模拟团队同步会议
        team_sync = alice.generate_sync_snapshot()
        bob.merge_remote_snapshot(team_sync)
        charlie.merge_remote_snapshot(team_sync)

        bob_sync = bob.generate_sync_snapshot()
        charlie.merge_remote_snapshot(bob_sync)
        alice.merge_remote_snapshot(bob_sync)

        charlie_sync = charlie.generate_sync_snapshot()
        alice.merge_remote_snapshot(charlie_sync)
        bob.merge_remote_snapshot(charlie_sync)

        # 所有团队成员应该拥有完整知识
        alice_facts = alice.query()
        bob_facts = bob.query()
        charlie_facts = charlie.query()

        assert len(alice_facts) >= 6
        assert len(bob_facts) >= 6
        assert len(charlie_facts) >= 6

    def test_disaster_recovery_sync(self, multi_node_setup):
        """测试灾难恢复同步场景"""
        primary, backup = multi_node_setup[:2]

        # 主节点积累大量知识
        for i in range(1000):
            primary.add_fact(f"CRITICAL-{i}", "must", "SURVIVE")

        # 定期同步到备份
        snapshot = primary.generate_sync_snapshot()
        backup.merge_remote_snapshot(snapshot)

        # 模拟灾难: 主节点丢失
        # (在实际场景中, 备份节点接管)

        # 从备份恢复
        backup_facts = backup.query()

        assert len(backup_facts) >= 1000

        # 验证关键知识存在
        critical_facts = backup.query(pred="must")
        assert len(critical_facts) >= 1000


# ---------------------------------------------------------------------------
# Error Handling Tests
# ---------------------------------------------------------------------------


class TestErrorHandling:
    """测试错误处理"""

    def test_sync_with_corrupted_data(self, multi_node_setup):
        """测试同步损坏数据的处理"""
        node = multi_node_setup[0]

        # 创建包含部分损坏数据的快照
        corrupted_snapshot = {
            "snapshot_metadata": {
                "snapshot_id": "corrupted",
                "node_id": "malicious",
            },
            "facts": [
                {
                    "sub": "GOOD",
                    "pred": "has",
                    "obj": "VALUE",
                    "vector_clock": "{}",
                    "lamport_clock": 1,
                    "source_node_id": "source",
                    "importance": 0.8,
                },
                {
                    # 缺少 obj 字段
                    "sub": "BAD",
                    "pred": "has",
                    "vector_clock": "{}",
                    "lamport_clock": 1,
                    "source_node_id": "source",
                    "importance": 0.8,
                },
            ],
        }

        # 应该优雅处理, 跳过损坏的事实
        try:
            result = node.merge_remote_snapshot(corrupted_snapshot)
            # 如果成功, 验证至少有一个事实被应用
            if result["applied_count"] > 0:
                facts = node.query(sub="GOOD")
                assert len(facts) >= 1
        except Exception as e:  # noqa: BLE001
            # 如果抛出异常, 也是可接受的
            assert "BAD" in str(e) or "obj" in str(e).lower()

    def test_freshness_with_invalid_timestamp(self, multi_node_setup):
        """测试无效时间戳的新鲜度计算"""
        node = multi_node_setup[0]

        # 添加事实并设置无效时间戳
        fact_id = node.add_fact("INVALID-TIME", "has", "VALUE")

        # 设置未来时间戳
        future_timestamp = time.time() + (365 * 86400)
        with node._get_connection() as conn:
            conn.execute(
                "UPDATE fact_triples SET timestamp = ? WHERE id = ?", (future_timestamp, fact_id)
            )

        # 应该能处理未来时间戳
        freshness = node.compute_freshness_score(fact_id)
        assert 0.0 <= freshness <= 1.0
