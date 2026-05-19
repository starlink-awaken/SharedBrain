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
# Test Knowledge Harvest Performance ≡ Test
# 内涵 ≝ {Test, Knowledge, Harvest, Performance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestKnowledgeHarvestPerformance)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Harvest, Harvest_Init}
# =============================================================================

# =============================================================================
# tests/performance/test_knowledge_harvest_performance.py
# 知识收割性能基准测试 — Phase 2
# 目标: 建立性能基准，确保系统在大规模数据下保持高性能
# =============================================================================


import os
import tempfile
import time
from pathlib import Path

import pytest

from organs.D_Governance.organs.harvest_scheduler import HarvestScheduler
from organs.D_Memory.organs.fact_graph import FactGraph

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def performance_workspace():
    """创建性能测试工作空间"""
    workspace = Path(tempfile.mkdtemp())
    db_dir = workspace / "db"
    db_dir.mkdir()

    yield workspace

    # 清理
    import shutil

    shutil.rmtree(workspace, ignore_errors=True)


@pytest.fixture
def large_fact_graph():
    """创建大规模 FactGraph 用于性能测试"""
    import tempfile

    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    graph = FactGraph(db_path=db_path)

    # 预填充数据
    large_batch = [
        (f"PERF-NODE-{i}", "connects", f"PERF-NODE-{i + 1}", {"index": i}) for i in range(1000)
    ]
    graph.add_facts(large_batch)

    yield graph

    try:
        os.unlink(db_path)
    except FileNotFoundError:
        pass


# ---------------------------------------------------------------------------
# FactGraph Performance Tests
# ---------------------------------------------------------------------------


class TestFactGraphPerformance:
    """测试 FactGraph 性能"""

    def test_factgraph_query_latency_p99(self, large_fact_graph):
        """测试 FactGraph 查询延迟 P99"""
        latencies = []

        # 执行 100 次查询
        for i in range(100):
            start = time.perf_counter()
            large_fact_graph.query(sub=f"PERF-NODE-{i}")
            latency = time.perf_counter() - start
            latencies.append(latency)

        # 计算 P99
        latencies.sort()
        p99 = latencies[98]  # 99th percentile

        # P99 延迟应该小于 100ms
        assert p99 < 0.1, f"P99 latency {p99:.3f}s exceeds 100ms"

    def test_factgraph_insert_throughput(self, performance_workspace):
        """测试 FactGraph 插入吞吐量"""
        db_path = performance_workspace / "fact_graph.db"
        graph = FactGraph(db_path=str(db_path))

        # 测试批量插入 1000 条
        batch = [(f"BATCH-{i}", "in", "GROUP", {"timestamp": time.time()}) for i in range(1000)]

        start = time.perf_counter()
        ids = graph.add_facts(batch)
        duration = time.perf_counter() - start

        assert len(ids) == 1000
        # 1000 条插入应该在 1 秒内完成
        assert duration < 1.0, f"Insert took {duration:.2f}s, exceeds 1s"

    def test_factgraph_large_dataset_query(self, large_fact_graph):
        """测试大数据集查询性能"""
        start = time.perf_counter()
        facts = large_fact_graph.query(pred="connects")
        duration = time.perf_counter() - start

        assert len(facts) >= 1000
        # 查询 1000 条记录应该在 50ms 内完成
        assert duration < 0.05, f"Query took {duration:.3f}s, exceeds 50ms"


# ---------------------------------------------------------------------------
# HarvestScheduler Performance Tests
# ---------------------------------------------------------------------------


class TestHarvestSchedulerPerformance:
    """测试收割调度器性能"""

    def test_harvest_1000_entries_throughput(self, performance_workspace):
        """测试收割 1000 个条目的吞吐量"""
        db_path = performance_workspace / "harvest.db"
        scheduler = HarvestScheduler(db_path=str(db_path))

        # 批量添加 1000 个条目
        start = time.perf_counter()
        for i in range(1000):
            scheduler.schedule(
                name=f"PERF-ITER-{i}", target="knowledge_harvest", interval_hours=1.0
            )
        duration = time.perf_counter() - start

        # 1000 个条目应该在 2 秒内完成
        assert duration < 2.0, f"Scheduling 1000 entries took {duration:.2f}s"

    def test_get_fresh_performance(self, performance_workspace):
        """测试获取新鲜知识性能"""
        db_path = performance_workspace / "harvest.db"
        scheduler = HarvestScheduler(db_path=str(db_path))

        # 添加 100 个条目
        for i in range(100):
            scheduler.schedule(name=f"FRESH-{i}", target="knowledge_harvest", interval_hours=1.0)

        # 测试查询性能
        start = time.perf_counter()
        scheduler.get_fresh_knowledge()
        duration = time.perf_counter() - start

        # 查询应该很快
        assert duration < 0.1, f"get_fresh took {duration:.3f}s, exceeds 100ms"


# ---------------------------------------------------------------------------
# Memory Usage Tests
# ---------------------------------------------------------------------------


class TestMemoryUsage:
    """测试内存使用"""

    def test_memory_usage_under_load(self, performance_workspace):
        """测试负载下内存使用"""
        import os

        import psutil

        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB

        # 创建大型数据集
        db_path = performance_workspace / "memory_test.db"
        graph = FactGraph(db_path=str(db_path))

        # 添加 5000 条事实
        large_batch = [
            (f"MEM-NODE-{i}", "has", f"MEM-VALUE-{i}", {"data": "x" * 100}) for i in range(5000)
        ]
        graph.add_facts(large_batch)

        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory

        # 内存增长应该合理 (< 100MB)
        assert memory_increase < 100, f"Memory increased by {memory_increase:.1f}MB, exceeds 100MB"


# ---------------------------------------------------------------------------
# Concurrent Performance Tests
# ---------------------------------------------------------------------------


class TestConcurrentPerformance:
    """测试并发性能"""

    def test_concurrent_harvest_workers(self, performance_workspace):
        """测试并发收割 Workers 性能"""
        import threading

        db_path = performance_workspace / "concurrent.db"
        scheduler = HarvestScheduler(db_path=str(db_path))

        results = []
        errors = []

        def worker(worker_id):
            try:
                start = time.perf_counter()
                for i in range(50):
                    scheduler.schedule(
                        name=f"WORKER-{worker_id}-ITER-{i}",
                        target="concurrent_test",
                        interval_hours=1.0,
                    )
                duration = time.perf_counter() - start
                results.append((worker_id, duration))
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        # 启动 5 个并发 workers
        threads = [threading.Thread(target=worker, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0, f"Errors occurred: {errors}"
        assert len(results) == 5

        # 所有 workers 应该在合理时间内完成
        for worker_id, duration in results:
            assert duration < 1.0, f"Worker {worker_id} took {duration:.2f}s"


# ---------------------------------------------------------------------------
# E2E Performance Tests
# ---------------------------------------------------------------------------


class TestE2EPerformance:
    """测试端到端性能"""

    def test_full_harvest_pipeline_latency(self, performance_workspace):
        """测试完整收割流程延迟"""
        from organs.D_Governance.organs.retrospective import RetrospectiveEngine

        harvest_db = performance_workspace / "harvest.db"
        retro_db = performance_workspace / "retrospective.db"
        fact_db = performance_workspace / "fact_graph.db"

        scheduler = HarvestScheduler(db_path=str(harvest_db))
        retro = RetrospectiveEngine(db_path=str(retro_db))
        graph = FactGraph(db_path=str(fact_db))

        start = time.perf_counter()

        # 完整流程
        retro.record(
            iteration_id="PERF-E2E",
            what_worked=["fast_execution"],
            what_failed=[],
            lessons=["performance_matters"],
            recommendations=[],
        )

        scheduler.schedule(name="PERF-E2E", target="e2e_test", interval_hours=1.0)

        graph.add_fact(sub="PERF-E2E", pred="produced", obj="RETRO", metadata={})

        duration = time.perf_counter() - start

        # 完整流程应该在 500ms 内完成
        assert duration < 0.5, f"E2E pipeline took {duration:.2f}s, exceeds 500ms"

    def test_knowledge_distillation_latency(self, performance_workspace):
        """测试知识蒸馏延迟"""
        # 注意：这个测试可能需要真实的 Gateway，如果没有则会跳过
        try:
            from organs.D_Memory.organs.knowledge_distiller import KnowledgeDistiller
        except ImportError:
            pytest.skip("KnowledgeDistiller not available")

        distiller = KnowledgeDistiller()

        # 测试小规模蒸馏
        test_context = "性能测试：系统在 100ms 内完成查询操作"
        start = time.perf_counter()
        result = distiller.distill_intelligence(test_context, source_type="performance")
        duration = time.perf_counter() - start

        # 蒸馏应该在合理时间内完成（如果 Gateway 可用）
        if result:  # 只有在 Gateway 可用时才检查
            assert duration < 10.0, f"Distillation took {duration:.2f}s, exceeds 10s"


# ---------------------------------------------------------------------------
# Performance Regression Tests
# ---------------------------------------------------------------------------


class TestPerformanceRegression:
    """性能回归测试"""

    def test_query_performance_baseline(self, large_fact_graph):
        """查询性能基线测试"""
        # 这个测试建立了性能基线，用于检测回归
        iterations = 50
        total_time = 0

        for i in range(iterations):
            start = time.perf_counter()
            large_fact_graph.query(sub=f"PERF-NODE-{i % 100}")
            total_time += time.perf_counter() - start

        avg_latency = total_time / iterations

        # 平均延迟应该小于 10ms
        assert avg_latency < 0.01, f"Average latency {avg_latency:.3f}s exceeds 10ms baseline"

    def test_insert_performance_baseline(self, performance_workspace):
        """插入性能基线测试"""
        db_path = performance_workspace / "insert_perf.db"
        graph = FactGraph(db_path=str(db_path))

        iterations = 100
        total_time = 0

        for i in range(iterations):
            batch = [(f"BASELINE-{i}-{j}", "has", f"VAL-{j}", None) for j in range(10)]
            start = time.perf_counter()
            graph.add_facts(batch)
            total_time += time.perf_counter() - start

        avg_time = total_time / iterations

        # 每次批量插入（10 条）应该在 5ms 内完成
        assert avg_time < 0.005, f"Average insert time {avg_time:.3f}s exceeds 5ms baseline"


# ---------------------------------------------------------------------------
# Performance Under Stress Tests
# ---------------------------------------------------------------------------


class TestPerformanceUnderStress:
    """压力测试下的性能"""

    def test_performance_with_10k_facts(self, performance_workspace):
        """测试 10k 事实下的性能"""
        db_path = performance_workspace / "stress_10k.db"
        graph = FactGraph(db_path=str(db_path))

        # 插入 10k 事实
        start = time.perf_counter()
        batch = [(f"STRESS-{i}", "in", "LARGE", {"index": i}) for i in range(10000)]
        ids = graph.add_facts(batch)
        insert_duration = time.perf_counter() - start

        assert len(ids) == 10000
        # 10k 插入应该在 5 秒内完成
        assert insert_duration < 5.0, f"10k insert took {insert_duration:.2f}s"

        # 测试查询性能
        start = time.perf_counter()
        facts = graph.query(pred="in")
        query_duration = time.perf_counter() - start

        assert len(facts) == 10000
        # 查询 10k 应该在 100ms 内完成
        assert query_duration < 0.1, f"10k query took {query_duration:.3f}s"
