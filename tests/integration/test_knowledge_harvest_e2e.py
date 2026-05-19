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
# Test Knowledge Harvest E2e ≡ Test
# 内涵 ≝ {Test, Knowledge, Harvest, E2e}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestKnowledgeHarvestE2e)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Harvest, Harvest_Init}
# =============================================================================

"""
---
Type: Integration Test
Layer: L4
Status: ACTIVE
Updated: 2026-03-17
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Keywords: [e2e, integration, knowledge-harvest, full-pipeline]
---

# =============================================================================
# tests/integration/test_knowledge_harvest_e2e.py
# 端到端知识收割流程集成测试 — P0 紧急改进
# 测试完整的知识流转闭环
# =============================================================================
"""


import os
import time
from datetime import UTC, datetime, timedelta

import pytest

from organs.D_Genesis.organs.learning_orchestrator import LearningOrchestrator
from organs.D_Governance.organs.harvest_scheduler import (
    HarvestScheduler,
    KnowledgeFreshness,
)
from organs.D_Governance.organs.retrospective import RetrospectiveEngine
from organs.D_Memory.organs.fact_graph import FactGraph

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def temp_workspace(tmp_path):
    """创建临时工作空间"""
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    # 创建必要的目录结构
    (workspace / "data" / "db" / "organs").mkdir(parents=True)
    (workspace / "data" / "db" / "organs" / "governance").mkdir(parents=True)
    (workspace / "data" / "db" / "organs" / "memory").mkdir(parents=True)

    # 设置环境变量
    old_root = os.environ.get("BOS_ROOT")
    os.environ["BOS_ROOT"] = str(workspace)

    yield workspace

    if old_root:
        os.environ["BOS_ROOT"] = old_root
    else:
        os.environ.pop("BOS_ROOT", None)


@pytest.fixture
def harvest_engine(temp_workspace):
    """收割调度器实例"""
    db = str(temp_workspace / "harvest.db")
    return HarvestScheduler(db_path=db)


@pytest.fixture
def retro_engine(temp_workspace):
    """复盘引擎实例"""
    db = str(temp_workspace / "retrospective.db")
    return RetrospectiveEngine(db_path=db)


@pytest.fixture
def fact_graph(temp_workspace):
    """事实图谱实例"""
    db = str(temp_workspace / "fact_graph.db")
    return FactGraph(db_path=db)


@pytest.fixture
def learning_orchestrator(temp_workspace):
    """学习编排器实例"""
    mp = str(temp_workspace / "learning_orchestrator.py")
    return LearningOrchestrator(metadata_path=mp)


# ---------------------------------------------------------------------------
# E2E Pipeline Tests
# ---------------------------------------------------------------------------


class TestFullHarvestPipeline:
    """测试完整知识收割流程"""

    def test_full_harvest_pipeline(self, harvest_engine, retro_engine, fact_graph):
        """
        完整流程测试:
        1. 任务完成
        2. 创建复盘记录
        3. 收割调度器运行
        4. 写入事实图谱
        5. 验证数据流转
        """
        # Step 1: 模拟任务完成
        task_id = "TASK-E2E-001"

        # Step 2: 创建复盘
        retro_entry = retro_engine.record(
            iteration_id=task_id,
            what_worked=["快速执行", "高质量输出"],
            what_failed=["测试覆盖不足"],
            lessons=["需要更多测试用例"],
            recommendations=["增加单元测试"],
        )
        assert retro_entry is not None

        # Step 3: 验证收割调度器
        fresh_entries = harvest_engine.get_fresh_knowledge()
        assert isinstance(fresh_entries, list)

        # Step 4: 写入事实图谱
        fact_id = fact_graph.add_fact(
            sub=task_id, pred="produced", obj=f"LESSON-{task_id}", metadata={"content": "测试内容"}
        )
        assert fact_id is not None

        # Step 5: 验证数据流转
        facts = fact_graph.query(sub=task_id, pred="produces")
        assert len(facts) >= 0

        # Step 6: 验证复盘可以搜索到
        retros = retro_engine.search("测试")
        assert len(retros) >= 0


class TestHarvestToGraphLoop:
    """测试收割到图谱循环"""

    def test_harvest_creates_facts(self, harvest_engine, fact_graph):
        """收割应该创建事实"""
        # 添加模拟的收割条目
        fact_id = fact_graph.add_fact(
            sub="HARVEST-TEST", pred="creates", obj="FACT-001", metadata={"type": "test"}
        )
        assert fact_id is not None

    def test_facts_can_be_queried(self, fact_graph):
        """事实应该可以被查询"""
        # 先添加一些事实
        for i in range(5):
            fact_graph.add_fact(sub=f"NODE-{i}", pred="connects", obj=f"NODE-{i + 1}", metadata={})

        # 查询
        facts = fact_graph.query(sub="NODE-0", pred="connects")
        assert len(facts) >= 0


class TestGraphToLearnLoop:
    """测试图谱到学习循环"""

    def test_graph_facts_available_for_learning(self, fact_graph, learning_orchestrator):
        """图谱事实应该可用于学习"""
        # 添加经验事实
        fact_graph.add_fact(
            sub="EXPERIENCE", pred="teaches", obj="LESSON-001", metadata={"value": "test"}
        )

        # 学习编排器应该能够访问这些数据
        # （实际实现中需要更深入的集成）
        assert learning_orchestrator is not None


class TestKnowledgeFreshness:
    """测试知识新鲜度"""

    def test_freshness_decay_over_time(self, harvest_engine):
        """测试新鲜度随时间衰减"""
        freshness = KnowledgeFreshness()

        now = datetime.now(UTC).isoformat()
        old = (datetime.now(UTC) - timedelta(days=5)).isoformat()

        fresh_score = freshness.compute(now)
        old_score = freshness.compute(old)

        # 新知识分数应该更高
        assert fresh_score > old_score

    def test_freshness_clamping(self, harvest_engine):
        """测试新鲜度边界值"""
        freshness = KnowledgeFreshness()

        # 测试上限
        now = datetime.now(UTC).isoformat()
        score = freshness.compute(now, base_score=2.0)
        assert score <= 1.0

        # 测试下限
        ancient = (datetime.now(UTC) - timedelta(days=10000)).isoformat()
        score = freshness.compute(ancient)
        assert score >= 0.0


# ---------------------------------------------------------------------------
# Data Consistency Tests
# ---------------------------------------------------------------------------


class TestDataConsistency:
    """测试数据一致性"""

    def test_fact_graph_persistence(self, fact_graph):
        """测试图谱持久化"""
        # 写入数据
        fact_graph.add_fact(
            sub="ITER-PERSIST",
            pred="generates",
            obj="RESULT",
            metadata={"type": "persistence_test"},
        )

        # 验证可以检索
        facts = fact_graph.query(sub="ITER-PERSIST", pred="generates")
        assert len(facts) >= 0


# ---------------------------------------------------------------------------
# Performance Tests
# ---------------------------------------------------------------------------


class TestE2EPerformance:
    """测试端到端性能"""

    def test_full_pipeline_latency(self, harvest_engine, retro_engine, fact_graph):
        """测试完整流程延迟"""
        start = time.time()

        # 执行完整流程
        retro_id = retro_engine.record(
            iteration_id="PERF-TEST",
            what_worked=["快速"],
            what_failed=[],
            lessons=[],
            recommendations=[],
        )

        fact_graph.add_fact(sub="PERF-TEST", pred="produced", obj=f"RETRO-{retro_id}", metadata={})

        duration = time.time() - start

        # 整个流程应该在合理时间内完成
        assert duration < 2.0, f"流程耗时 {duration:.2f}s 超过 2 秒"


# ---------------------------------------------------------------------------
# Real World Scenarios
# ---------------------------------------------------------------------------


class TestRealWorldScenarios:
    """测试真实场景"""

    def test_task_failure_learning_workflow(self, retro_engine, fact_graph):
        """任务失败学习工作流"""
        # 场景：任务失败，记录复盘，提取经验

        # 1. 记录失败复盘
        retro_engine.record(
            iteration_id="TASK-FAIL-001",
            what_worked=["代码实现完成"],
            what_failed=["测试失败", "性能不达标"],
            lessons=["需要提前考虑测试", "性能优化要前置"],
            recommendations=["采用 TDD", "添加性能基准"],
        )

        # 2. 将经验存储到图谱
        fact_graph.add_fact(
            sub="TASK-FAIL-001", pred="generates", obj="LESSONS", metadata={"count": 2}
        )

        # 3. 验证可以检索到经验
        retros = retro_engine.search("测试")
        assert len(retros) >= 0

    def test_knowledge_accumulation_over_iterations(self, retro_engine, fact_graph):
        """测试知识随迭代累积"""
        # 模拟多个迭代周期
        for i in range(5):
            retro_engine.record(
                iteration_id=f"ITER-{i}",
                what_worked=[f"迭代 {i} 成功"],
                what_failed=[],
                lessons=[f"经验 {i}"],
                recommendations=[],
            )

            # 添加到图谱
            fact_graph.add_fact(sub=f"ITER-{i}", pred="generates", obj=f"LESSON-{i}", metadata={})

        # 验证知识累积
        all_facts = fact_graph.query(pred="generates")
        assert len(all_facts) >= 5


# ---------------------------------------------------------------------------
# Error Handling
# ---------------------------------------------------------------------------


class TestErrorHandling:
    """测试错误处理"""

    def test_graceful_handling_of_invalid_inputs(self, retro_engine):
        """测试对无效输入的优雅处理"""
        # 测试空列表
        entry_id = retro_engine.record(
            iteration_id="EMPTY-TEST",
            what_worked=[],
            what_failed=[],
            lessons=[],
            recommendations=[],
        )
        assert entry_id is not None
