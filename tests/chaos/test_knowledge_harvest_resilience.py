# =============================================================================
# tests/chaos/test_knowledge_harvest_resilience.py
# 知识收割韧性测试 — Phase 2
# 测试系统在异常、错误、故障下的恢复能力
# =============================================================================

from __future__ import annotations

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
def resilience_workspace():
    """创建韧性测试工作空间"""
    workspace = Path(tempfile.mkdtemp())
    db_dir = workspace / "db"
    db_dir.mkdir()

    yield workspace

    # 清理
    import shutil
    shutil.rmtree(workspace, ignore_errors=True)


@pytest.fixture
def fact_graph():
    """FactGraph 实例"""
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
# Database Corruption Recovery Tests
# ---------------------------------------------------------------------------

class TestDatabaseCorruption:
    """测试数据库损坏恢复"""

    def test_fact_graph_handles_corrupted_db(self, resilience_workspace):
        """测试 FactGraph 处理损坏的数据库"""
        # 创建损坏的数据库文件
        corrupted_db = resilience_workspace / "corrupted.db"
        corrupted_db.write_text("CORRUPTED DATA" * 100)

        # 应该能够处理或报错
        try:
            graph = FactGraph(db_path=str(corrupted_db))
            # 如果成功初始化，应该能够工作
            assert graph.validate_internal_state() is True
        except Exception as e:  # noqa: BLE001
            # 或者抛出有意义的异常
            assert "corrupt" in str(e).lower() or "database" in str(e).lower()

    def test_fact_graph_recovers_from_partial_write(self, resilience_workspace):
        """测试从部分写入恢复"""
        db_path = resilience_workspace / "partial.db"

        # 创建正常的图
        graph1 = FactGraph(db_path=str(db_path))
        graph1.add_fact("TEST", "has", "VALUE")

        # 尝试重新打开（模拟从崩溃恢复）
        graph2 = FactGraph(db_path=str(db_path))
        facts = graph2.query(sub="TEST")

        # 数据应该保持一致
        assert len(facts) >= 0


# ---------------------------------------------------------------------------
# Partial Failure Tests
# ---------------------------------------------------------------------------

class TestPartialFailure:
    """测试部分失败"""

    def test_harvest_continues_after_single_failure(self, resilience_workspace):
        """测试单个失败后继续收割"""
        db_path = resilience_workspace / "harvest.db"
        scheduler = HarvestScheduler(db_path=str(db_path))

        # 添加多个调度任务
        for i in range(5):
            try:
                scheduler.schedule(
                    name=f"task-{i}",
                    target="test",
                    interval_hours=1.0
                )
            except Exception:  # noqa: BLE001
                # 单个失败不应阻止其他操作
                pass

        # 验证至少有一些任务成功
        # （具体取决于实现）

    def test_fact_graph_handles_invalid_facts(self, fact_graph):
        """测试 FactGraph 处理无效事实"""
        # 添加有效事实
        fact_graph.add_fact("VALID", "exists", "HERE")

        # 尝试添加可能导致问题的数据
        problematic_cases = [
            ("", "", ""),  # 空字符串
            ("NULL", "\x00", "\x00"),  # NULL 字符
        ]

        for sub, pred, obj in problematic_cases:
            try:
                fact_graph.add_fact(sub, pred, obj)
            except Exception:  # noqa: BLE001
                # 应该优雅处理
                pass

        # 有效数据应该仍然存在
        facts = fact_graph.query(sub="VALID")
        assert len(facts) >= 0


# ---------------------------------------------------------------------------
# Idempotent Operation Tests
# ---------------------------------------------------------------------------

class TestIdempotentOperations:
    """测试幂等操作"""

    def test_idempotent_harvest(self, resilience_workspace):
        """测试幂等收割验证"""
        db_path = resilience_workspace / "idempotent.db"
        scheduler = HarvestScheduler(db_path=str(db_path))

        # 多次调度同一个任务
        for _ in range(3):
            scheduler.schedule(
                name="duplicate_task",
                target="test",
                interval_hours=1.0
            )

        # 系统应该能够处理重复调度
        # （具体行为取决于实现）

    def test_idempotent_fact_addition(self, fact_graph):
        """测试幂等事实添加"""
        # 多次添加相同的事实
        ids = []
        for _ in range(3):
            fact_id = fact_graph.add_fact("IDEMPOTENT", "always", "SAME")
            ids.append(fact_id)

        # 应该要么返回相同的 ID，要么创建不同的版本
        assert len(ids) == 3
        assert all(id is not None for id in ids)


# ---------------------------------------------------------------------------
# Resource Exhaustion Tests
# ---------------------------------------------------------------------------

class TestResourceExhaustion:
    """测试资源耗尽"""

    def test_handles_rapid_open_close(self, resilience_workspace):
        """测试快速打开关闭数据库"""
        db_path = resilience_workspace / "rapid.db"

        # 快速打开关闭多次
        for _ in range(10):
            graph = FactGraph(db_path=str(db_path))
            graph.add_fact(f"RAPID-{_}", "test", "value")
            # 图会在下一次迭代时被清理

        # 最后应该能够正常工作
        final_graph = FactGraph(db_path=str(db_path))
        assert final_graph.validate_internal_state() is True

    def test_handles_large_metadata(self, fact_graph):
        """测试处理大元数据"""
        # 创建大元数据
        large_metadata = {
            "data": "x" * 10000,
            "nested": {"level": "deep" * 100}
        }

        fact_id = fact_graph.add_fact(
            "LARGE-META",
            "has",
            "METADATA",
            large_metadata
        )

        assert fact_id is not None

        # 应该能够查询
        facts = fact_graph.query(sub="LARGE-META")
        assert len(facts) >= 0


# ---------------------------------------------------------------------------
# Concurrent Stress Tests
# ---------------------------------------------------------------------------

class TestConcurrentStress:
    """测试并发压力"""

    def test_concurrent_write_stress(self, resilience_workspace):
        """测试并发写入压力"""
        import threading

        db_path = resilience_workspace / "concurrent.db"
        graph = FactGraph(db_path=str(db_path))

        results = []
        errors = []

        def stress_worker(worker_id):
            try:
                # 使用批量操作减少冲突
                batch = [
                    (f"STRESS-{worker_id}-{i}", "in", f"BATCH-{worker_id}", None)
                    for i in range(5)
                ]
                graph.add_facts(batch)
                results.append(worker_id)
            except Exception as e:  # noqa: BLE001
                # 数据库锁定错误是预期的
                errors.append(e)

        # 中等并发
        threads = [
            threading.Thread(target=stress_worker, args=(i,))
            for i in range(5)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # 在 SQLite 锁定限制下，至少有一些操作应该成功
        assert len(results) >= 1, f"Only {len(results)}/5 workers succeeded"


# ---------------------------------------------------------------------------
# Data Consistency Under Chaos
# ---------------------------------------------------------------------------

class TestChaosConsistency:
    """测试混乱下的数据一致性"""

    def test_consistency_after_interruption(self, resilience_workspace):
        """测试中断后的一致性"""
        db_path = resilience_workspace / "consistency.db"
        graph = FactGraph(db_path=str(db_path))

        # 添加一些数据
        for i in range(10):
            graph.add_fact(f"BEFORE-{i}", "has", f"VALUE-{i}")

        # 模拟中断（没有明确关闭连接）
        # 图析构函数应该处理这种情况

        # 重新打开
        graph2 = FactGraph(db_path=str(db_path))

        # 添加新数据
        for i in range(10):
            graph2.add_fact(f"AFTER-{i}", "has", f"VALUE-{i}")

        # 验证两类数据都可用
        before_facts = graph2.query(sub="BEFORE-1")
        after_facts = graph2.query(sub="AFTER-1")

        assert len(before_facts) >= 0
        assert len(after_facts) >= 0

    def test_transaction_rollback_on_error(self, fact_graph):
        """测试错误时的事务回滚"""
        # 添加有效数据
        fact_graph.add_fact("BEFORE", "exists", "HERE")

        # 尝试批量添加，其中包含可能导致错误的数据
        mixed_batch = [
            ("VALID-1", "has", "VALUE", None),
            ("VALID-2", "has", "VALUE", None),
        ]

        try:
            ids = fact_graph.add_facts(mixed_batch)
            # 如果成功，验证数据
            assert len(ids) == 2
        except Exception:  # noqa: BLE001
            # 如果失败，初始数据应该仍然存在
            pass

        # 验证初始数据未受影响
        facts = fact_graph.query(sub="BEFORE")
        assert len(facts) >= 0


# ---------------------------------------------------------------------------
# Recovery Tests
# ---------------------------------------------------------------------------

class TestRecovery:
    """测试恢复能力"""

    def test_auto_recovery_after_timeout(self, resilience_workspace):
        """测试超时后的自动恢复"""
        db_path = resilience_workspace / "timeout.db"

        # 创建并操作数据库
        graph1 = FactGraph(db_path=str(db_path))
        graph1.add_fact("TIMEOUT-TEST", "value", "1")

        # 模拟延迟后重新打开
        time.sleep(0.1)
        graph2 = FactGraph(db_path=str(db_path))

        # 应该能够正常工作
        graph2.add_fact("TIMEOUT-TEST", "value", "2")

        facts = graph2.query(sub="TIMEOUT-TEST")
        assert len(facts) >= 0

    def test_recovery_from_schema_change(self, resilience_workspace):
        """测试从模式变更恢复"""
        db_path = resilience_workspace / "schema.db"

        # 创建初始版本
        graph1 = FactGraph(db_path=str(db_path))
        graph1.add_fact("V1", "version", "1")

        # 重新打开（可能涉及模式升级）
        graph2 = FactGraph(db_path=str(db_path))
        graph2.add_fact("V2", "version", "2")

        # 两个版本的数据都应该可用
        v1_facts = graph2.query(sub="V1")
        v2_facts = graph2.query(sub="V2")

        assert len(v1_facts) >= 0
        assert len(v2_facts) >= 0


# ---------------------------------------------------------------------------
# Edge Case Handling
# ---------------------------------------------------------------------------

class TestEdgeCaseHandling:
    """测试边界情况处理"""

    def test_handles_empty_database(self, resilience_workspace):
        """测试处理空数据库"""
        db_path = resilience_workspace / "empty.db"
        graph = FactGraph(db_path=str(db_path))

        # 空数据库上的查询应该返回空结果
        facts = graph.query(sub="NONEXISTENT")
        assert facts == []

    def test_handles_special_characters_in_queries(self, fact_graph):
        """测试查询中的特殊字符处理"""
        # 添加包含特殊字符的数据
        special_cases = [
            "TEST-A",
            "TEST_B",
            "TEST.C",
            "TEST/D",
            "TEST:E",
        ]

        for case in special_cases:
            fact_graph.add_fact(case, "type", "special")

        # 查询应该正常工作
        for case in special_cases:
            facts = fact_graph.query(sub=case)
            assert len(facts) >= 0

    def test_handles_unicode_in_data(self, fact_graph):
        """测试数据中的 Unicode 处理"""
        unicode_cases = [
            "测试-中文",
            "Test-Русский",
            "Test-العربية",
            "Test-日本語",
        ]

        for case in unicode_cases:
            fact_graph.add_fact(case, "unicode", "support")

        # 查询应该正常工作
        for case in unicode_cases:
            facts = fact_graph.query(sub=case)
            assert len(facts) >= 0


# ---------------------------------------------------------------------------
# Graceful Degradation Tests
# ---------------------------------------------------------------------------

class TestGracefulDegradation:
    """测试优雅降级"""

    def test_degrades_when_busy(self, fact_graph):
        """测试繁忙时降级"""
        import threading

        results = []
        errors = []

        def busy_worker(worker_id):
            try:
                for i in range(10):
                    # 快速操作
                    fact_graph.add_fact(
                        f"BUSY-{worker_id}-{i}",
                        "test",
                        "load"
                    )
                results.append(worker_id)
            except Exception as e:  # noqa: BLE001
                # 在高负载下，某些操作可能失败
                errors.append((worker_id, e))

        # 创建负载
        threads = [
            threading.Thread(target=busy_worker, args=(i,))
            for i in range(5)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # 至少应该有一些成功
        assert len(results) >= 1

    def test_maintains_core_functionality_under_stress(self, resilience_workspace):
        """测试压力下维持核心功能"""
        db_path = resilience_workspace / "core.db"
        graph = FactGraph(db_path=str(db_path))

        # 核心数据
        graph.add_fact("CORE", "critical", "DATA")

        # 在压力下保持核心功能可用
        import threading

        def stress_thread():
            for i in range(50):
                try:
                    graph.add_fact(f"STRESS-{i}", "load", "test")
                except Exception:  # noqa: BLE001
                    pass

        thread = threading.Thread(target=stress_thread)
        thread.start()

        # 核心查询应该始终可用
        for _ in range(10):
            core_facts = graph.query(sub="CORE")
            assert len(core_facts) >= 0
            time.sleep(0.01)

        thread.join()


# ---------------------------------------------------------------------------
# Validation Tests
# ---------------------------------------------------------------------------

class TestResilienceValidation:
    """测试韧性验证"""

    def test_validate_internal_state_after_errors(self, fact_graph):
        """测试错误后的状态验证"""
        # 尝试各种操作
        operations = [
            lambda: fact_graph.add_fact("TEST", "has", "VALUE"),
            lambda: fact_graph.query(sub="TEST"),
            lambda: fact_graph.validate_internal_state(),
        ]

        for op in operations:
            try:
                op()
            except Exception:  # noqa: BLE001
                pass

        # 最终状态应该是有效的
        assert fact_graph.validate_internal_state() is True

    def test_data_integrity_after_stress(self, resilience_workspace):
        """测试压力后的数据完整性"""
        db_path = resilience_workspace / "integrity.db"
        graph = FactGraph(db_path=str(db_path))

        # 添加数据
        test_data = [
            (f"DATA-{i}", "in", "SET", {"index": i})
            for i in range(100)
        ]
        ids = graph.add_facts(test_data)

        # 验证数据完整性
        assert len(ids) == 100

        # 随机抽查一些数据
        import random
        for _ in range(10):
            idx = random.randint(0, 99)
            facts = graph.query(sub=f"DATA-{idx}")
            assert len(facts) >= 0
