from __future__ import annotations

# =============================================================================
# tests/unit/organs/D-Memory/test_fact_graph_adaptive_freshness.py
# FactGraph 智能衰减算法测试 — Phase 3
# 测试基于时间和访问频率的自适应新鲜度计算
# =============================================================================

"""
---
Type: Test
Layer: L4
Domain: D-Memory
Status: ACTIVE
Updated: 2026-03-17
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Keywords: [fact-graph, adaptive-freshness, phase3]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Fact Graph Adaptive Freshness ≡ Test
# 内涵 ≝ {Test, Fact, Graph, Adaptive, Freshness}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestFactGraphAdaptiveFreshness)}
# 功能 ⊢ {Test_Fact, Fact_Graph, Graph_Init}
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
def fact_graph():
    """FactGraph instance with isolated database."""
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    graph = FactGraph(db_path=db_path)

    yield graph

    try:
        os.unlink(db_path)
    except FileNotFoundError:
        pass


# ---------------------------------------------------------------------------
# Freshness Score Computation Tests
# ---------------------------------------------------------------------------


class TestFreshnessScoreComputation:
    """测试新鲜度分数计算"""

    def test_compute_freshness_score_new_fact(self, fact_graph):
        """测试新事实的高新鲜度分数"""
        fact_id = fact_graph.add_fact("FRESH-NEW", "is", "RECENT")

        freshness = fact_graph.compute_freshness_score(fact_id)

        # 新事实应该有接近 1.0 的新鲜度
        assert freshness >= 0.9, f"New fact should have high freshness, got {freshness}"

    def test_compute_freshness_score_old_fact(self, fact_graph):
        """测试旧事实的低新鲜度分数"""
        # 创建一个旧事实 (通过直接修改数据库)
        fact_id = fact_graph.add_fact("OLD-FACT", "is", "ANCIENT")

        # 手动设置旧时间戳 (100天前)
        old_timestamp = time.time() - (100 * 86400)
        with fact_graph._get_connection() as conn:
            conn.execute(
                "UPDATE fact_triples SET timestamp = ? WHERE id = ?", (old_timestamp, fact_id)
            )

        freshness = fact_graph.compute_freshness_score(fact_id)

        # 100天的事实应该有较低的新鲜度 (具体值取决于重要性)
        assert freshness < 0.8, f"Old fact should have lower freshness, got {freshness}"

    def test_freshness_with_access_bonus(self, fact_graph):
        """测试访问加成效果"""
        fact_id = fact_graph.add_fact("ACCESSED", "is", "POPULAR")

        # 模拟多次访问
        for _ in range(10):
            fact_graph.record_access(fact_id)

        freshness = fact_graph.compute_freshness_score(fact_id)

        # 频繁访问的事实应该有访问加成
        assert freshness >= 0.9, f"Accessed fact should have bonus, got {freshness}"

    def test_freshness_with_high_importance(self, fact_graph):
        """测试高重要性事实的衰减减缓"""
        # 测试较短时间范围的高重要性事实
        metadata = {"importance": 1.0}
        fact_id = fact_graph.add_fact("IMPORTANT", "has", "VALUE", metadata)

        # 设置为相对较新的 (10天前)
        medium_timestamp = time.time() - (10 * 86400)
        with fact_graph._get_connection() as conn:
            conn.execute(
                "UPDATE fact_triples SET timestamp = ? WHERE id = ?", (medium_timestamp, fact_id)
            )

        freshness = fact_graph.compute_freshness_score(fact_id)

        # 高重要性事实在10天后应该仍有较高新鲜度
        assert freshness > 0.6, f"Important fact should decay slower, got {freshness}"

    def test_freshness_nonexistent_fact(self, fact_graph):
        """测试不存在事实的新鲜度"""
        freshness = fact_graph.compute_freshness_score("nonexistent-id")
        assert freshness == 0.0


# ---------------------------------------------------------------------------
# Freshness Decay Application Tests
# ---------------------------------------------------------------------------


class TestFreshnessDecayApplication:
    """测试新鲜度衰减应用"""

    def test_apply_freshness_decay_basic(self, fact_graph):
        """测试基本衰减应用"""
        # 创建一些事实
        for i in range(10):
            fact_graph.add_fact(f"STALE-{i}", "is", "OLD")

        # 手动设置为旧事实 (超过默认90天阈值)
        old_timestamp = time.time() - (100 * 86400)
        with fact_graph._get_connection() as conn:
            conn.execute("UPDATE fact_triples SET timestamp = ?", (old_timestamp,))

        # 应用衰减
        result = fact_graph.apply_freshness_decay(threshold_days=90)

        assert "updated_count" in result
        assert "skipped_count" in result
        assert result["updated_count"] > 0

    def test_apply_freshness_decay_with_accessed_facts(self, fact_graph):
        """测试访问过的事实不被衰减"""
        # 创建事实并频繁访问
        fact_id = fact_graph.add_fact("FREQUENTLY-ACCESSED", "is", "ACTIVE")

        for _ in range(10):
            fact_graph.record_access(fact_id)

        # 设置为旧时间戳
        old_timestamp = time.time() - (100 * 86400)
        with fact_graph._get_connection() as conn:
            conn.execute(
                "UPDATE fact_triples SET timestamp = ? WHERE id = ?", (old_timestamp, fact_id)
            )

        # 应用衰减 (阈值是 access_count < 5)
        result = fact_graph.apply_freshness_decay(threshold_days=90)

        # 访问次数 >= 5 的事实应该被跳过
        assert result["updated_count"] == 0

    def test_apply_freshness_decay_custom_threshold(self, fact_graph):
        """测试自定义衰减阈值"""
        # 创建事实
        fact_graph.add_fact("MEDIUM-AGE", "is", "FACT")

        # 设置为 50 天前
        medium_timestamp = time.time() - (50 * 86400)
        with fact_graph._get_connection() as conn:
            conn.execute("UPDATE fact_triples SET timestamp = ?", (medium_timestamp,))

        # 使用 30 天阈值
        result = fact_graph.apply_freshness_decay(threshold_days=30)

        # 50天 > 30天阈值, 应该被衰减
        assert result["updated_count"] > 0

    def test_apply_freshness_decay_custom_factor(self, fact_graph):
        """测试自定义衰减系数"""
        fact_id = fact_graph.add_fact("HIGH-IMPORTANCE", "is", "VAL", {"importance": 1.0})

        # 设置为旧时间戳
        old_timestamp = time.time() - (100 * 86400)
        with fact_graph._get_connection() as conn:
            conn.execute(
                "UPDATE fact_triples SET timestamp = ? WHERE id = ?", (old_timestamp, fact_id)
            )

        # 应用小衰减系数 (0.9 而不是默认 0.5)
        result = fact_graph.apply_freshness_decay(threshold_days=90, decay_factor=0.9)

        assert result["updated_count"] > 0

        # 验证重要性只降低了 10%
        facts = fact_graph.query(sub="HIGH-IMPORTANCE")
        if facts:
            assert facts[0]["importance"] >= 0.85  # 1.0 * 0.9 = 0.9


# ---------------------------------------------------------------------------
# Freshness Query Tests
# ---------------------------------------------------------------------------


class TestFreshnessQuery:
    """测试按新鲜度查询"""

    def test_query_by_freshness_default_threshold(self, fact_graph):
        """测试默认阈值新鲜度查询"""
        # 添加新事实
        fact_graph.add_fact("RECENT-1", "is", "NEW")
        fact_graph.add_fact("RECENT-2", "is", "FRESH")

        results = fact_graph.query_by_freshness(min_freshness=0.5)

        assert len(results) >= 2
        for result in results:
            assert "freshness_score" in result
            assert result["freshness_score"] >= 0.5

    def test_query_by_freshness_high_threshold(self, fact_graph):
        """测试高阈值新鲜度查询"""
        # 添加新事实
        fact_graph.add_fact("VERY-RECENT", "is", "NOW")

        results = fact_graph.query_by_freshness(min_freshness=0.95)

        # 应该只返回非常新鲜的事实
        for result in results:
            assert result["freshness_score"] >= 0.95

    def test_query_by_freshness_with_limit(self, fact_graph):
        """测试限制返回数量的新鲜度查询"""
        # 添加多个事实
        for i in range(10):
            fact_graph.add_fact(f"FACT-{i}", "has", "VALUE")

        results = fact_graph.query_by_freshness(min_freshness=0.0, limit=5)

        assert len(results) <= 5

    def test_query_by_freshness_ordering(self, fact_graph):
        """测试新鲜度查询结果排序"""
        # 添加事实
        fact_graph.add_fact("FIRST", "is", "OLDEST")
        time.sleep(0.01)  # 确保时间戳不同
        fact_graph.add_fact("SECOND", "is", "NEWEST")

        results = fact_graph.query_by_freshness(min_freshness=0.0)

        # 结果应该按新鲜度降序排列
        if len(results) >= 2:
            assert results[0]["freshness_score"] >= results[1]["freshness_score"]

    def test_query_by_freshness_empty_result(self, fact_graph):
        """测试空结果的新鲜度查询"""
        # 设置极高的阈值
        results = fact_graph.query_by_freshness(min_freshness=0.999)

        assert results == []


# ---------------------------------------------------------------------------
# Integration Tests
# ---------------------------------------------------------------------------


class TestAdaptiveFreshnessIntegration:
    """测试智能衰减集成场景"""

    def test_full_freshness_lifecycle(self, fact_graph):
        """测试完整的新鲜度生命周期"""
        # 1. 创建新事实
        fact_id = fact_graph.add_fact("LIFECYCLE", "goes", "THROUGH-STAGES")

        # 2. 验证初始高新鲜度
        initial_freshness = fact_graph.compute_freshness_score(fact_id)
        assert initial_freshness >= 0.9

        # 3. 模拟时间流逝和访问
        time.sleep(0.1)
        for _ in range(5):
            fact_graph.record_access(fact_id)

        # 4. 新鲜度应该仍然较高 (访问加成)
        accessed_freshness = fact_graph.compute_freshness_score(fact_id)
        assert accessed_freshness > 0.8

    def test_mixed_freshness_population(self, fact_graph):
        """测试混合新鲜度的人群"""
        # 创建不同"年龄"的事实
        fact_ids = []

        # 新事实
        fact_ids.append(fact_graph.add_fact("NEW", "is", "FRESH"))

        # 中等年龄
        medium_id = fact_graph.add_fact("MEDIUM", "is", "AGED")
        medium_timestamp = time.time() - (30 * 86400)
        with fact_graph._get_connection() as conn:
            conn.execute(
                "UPDATE fact_triples SET timestamp = ? WHERE id = ?", (medium_timestamp, medium_id)
            )
        fact_ids.append(medium_id)

        # 旧事实
        old_id = fact_graph.add_fact("OLD", "is", "STALE")
        old_timestamp = time.time() - (100 * 86400)
        with fact_graph._get_connection() as conn:
            conn.execute(
                "UPDATE fact_triples SET timestamp = ? WHERE id = ?", (old_timestamp, old_id)
            )
        fact_ids.append(old_id)

        # 查询所有新鲜度级别的事实
        fresh_facts = fact_graph.query_by_freshness(min_freshness=0.7)
        medium_facts = fact_graph.query_by_freshness(min_freshness=0.3)
        all_facts = fact_graph.query_by_freshness(min_freshness=0.0)

        # 验证数量关系
        assert len(all_facts) >= len(medium_facts) >= len(fresh_facts)

    def test_freshness_preserves_important_facts(self, fact_graph):
        """测试新鲜度保护重要事实"""
        # 创建高重要性旧事实
        important_id = fact_graph.add_fact("CRITICAL", "must", "SURVIVE", {"importance": 1.0})

        # 创建低重要性旧事实
        trivial_id = fact_graph.add_fact("TRIVIAL", "can", "EXPIRE", {"importance": 0.3})

        # 设置为相同旧时间戳
        old_timestamp = time.time() - (80 * 86400)
        with fact_graph._get_connection() as conn:
            conn.execute(
                "UPDATE fact_triples SET timestamp = ? WHERE id IN (?, ?)",
                (old_timestamp, important_id, trivial_id),
            )

        # 计算新鲜度
        important_freshness = fact_graph.compute_freshness_score(important_id)
        trivial_freshness = fact_graph.compute_freshness_score(trivial_id)

        # 重要事实应该比琐碎事实更新鲜
        assert important_freshness > trivial_freshness
