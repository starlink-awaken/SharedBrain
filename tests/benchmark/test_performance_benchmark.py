# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
SharedBrain B-OS 性能基准测试

测试关键组件的性能指标，建立性能基准数据库。
所有性能测试都应 < 100ms 延迟。
"""

import importlib.util
import sys
import time
from pathlib import Path

import pytest

# ── 动态加载模块 ─────────────────────────────────────────────────


def _load_module(name: str, rel_path: str):
    """从相对路径动态加载模块"""
    root_path = Path(__file__).parent.parent.parent
    abs_path = root_path / rel_path
    module_dir = str(abs_path.parent)
    if module_dir not in sys.path:
        sys.path.insert(0, module_dir)

    spec = importlib.util.spec_from_file_location(name, str(abs_path))
    if spec is None or spec.loader is None:
        raise FileNotFoundError(f"Could not load module {name} from {rel_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# 加载被测试模块
_mm_mod = _load_module("memory_manager", "organs/D-Memory/organs/memory_manager.py")
_al_mod = _load_module("archetype_loader", "organs/D-Memory/organs/archetype_loader.py")

MemoryManager = _mm_mod.MemoryManager
ArchetypeLoader = _al_mod.ArchetypeLoader


# ── Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def tmp_archetypes(tmp_path):
    """创建最小化的临时原型目录"""
    workers = tmp_path / "workers"
    workers.mkdir()
    (workers / "test_agent.yaml").write_text(
        "id: test-agent\npersona: Test Agent\ncapabilities:\n- test.*\n",
        encoding="utf-8",
    )

    synapses = tmp_path / "synapses"
    synapses.mkdir()
    (synapses / "test_tool.yaml").write_text(
        "tool_id: test-tool\nbinary_path: echo\ncapabilities: [test.run]\n",
        encoding="utf-8",
    )

    cells = tmp_path / "cells"
    cells.mkdir()
    (cells / "law_01_test.md").write_text(
        "---\nType: Cell\nStatus: ACTIVE\nVersion: 1.0.0\n---\n# Test Law\nContent.",
        encoding="utf-8",
    )

    return tmp_path


@pytest.fixture
def loader(tmp_archetypes):
    return ArchetypeLoader(archetypes_root=tmp_archetypes)


@pytest.fixture
def mem_dir(tmp_path):
    d = tmp_path / "memory"
    d.mkdir()
    return d


@pytest.fixture
def manager(loader, mem_dir):
    mgr = MemoryManager(
        agent_id="perf-agent",
        task_id="perf-task",
        archetype_loader=loader,
        base_dir=mem_dir,
    )
    yield mgr
    mgr.close()


# ════════════════════════════════════════════════════════════════
# MemoryManager 性能基准
# ════════════════════════════════════════════════════════════════


class TestMemoryManagerBenchmark:
    """MemoryManager 性能基准测试"""

    @pytest.mark.benchmark
    def test_transient_write_latency(self, manager):
        """临时记忆写入延迟 < 1ms"""
        iterations = 1000

        start = time.perf_counter()
        for i in range(iterations):
            manager.write_transient(f"key_{i}", f"value_{i}")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 1.0, f"临时记忆写入过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Transient Write Latency: {elapsed_ms:.3f}ms/次")

    @pytest.mark.benchmark
    def test_transient_read_latency(self, manager):
        """临时记忆读取延迟 < 1ms"""
        # 预热
        manager.write_transient("key", "value")
        iterations = 1000

        start = time.perf_counter()
        for _ in range(iterations):
            manager.read_transient("key")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 1.0, f"临时记忆读取过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Transient Read Latency: {elapsed_ms:.3f}ms/次")

    @pytest.mark.benchmark
    def test_private_write_latency(self, manager):
        """私有记忆写入延迟 < 50ms"""
        iterations = 100

        start = time.perf_counter()
        for i in range(iterations):
            manager.write_private(f"key_{i}", {"data": f"value_{i}" * 10})
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 50.0, f"私有记忆写入过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Private Write Latency: {elapsed_ms:.3f}ms/次")

    @pytest.mark.benchmark
    def test_private_read_latency(self, manager):
        """私有记忆读取延迟 < 10ms"""
        # 预热
        manager.write_private("key", {"data": "value" * 10})
        iterations = 100

        start = time.perf_counter()
        for _ in range(iterations):
            manager.read_private("key")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"私有记忆读取过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Private Read Latency: {elapsed_ms:.3f}ms/次")

    @pytest.mark.benchmark
    def test_shared_write_latency(self, manager):
        """共享记忆写入延迟 < 50ms"""
        iterations = 100

        start = time.perf_counter()
        for i in range(iterations):
            manager.write_shared(f"key_{i}", f"value_{i}")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 50.0, f"共享记忆写入过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Shared Write Latency: {elapsed_ms:.3f}ms/次")

    @pytest.mark.benchmark
    def test_consensus_write_latency(self, manager):
        """共识记忆写入延迟 < 100ms"""
        iterations = 50

        start = time.perf_counter()
        for i in range(iterations):
            manager.write_consensus(f"key_{i}", {"rule": f"rule_{i}"})
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 100.0, f"共识记忆写入过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Consensus Write Latency: {elapsed_ms:.3f}ms/次")


# ════════════════════════════════════════════════════════════════
# ArchetypeLoader 性能基准
# ════════════════════════════════════════════════════════════════


class TestArchetypeLoaderBenchmark:
    """ArchetypeLoader 性能基准测试"""

    @pytest.mark.benchmark
    def test_load_agents_cold_cache(self, loader):
        """加载 Agent 原型 (冷缓存) < 100ms"""
        # 清除缓存
        loader.invalidate_cache()

        start = time.perf_counter()
        agents = loader.get_agent_archetypes()
        elapsed_ms = (time.perf_counter() - start) * 1000

        assert elapsed_ms < 100.0, f"加载 Agent 原型过慢：{elapsed_ms:.3f}ms"
        assert isinstance(agents, dict)
        print(f"\n📊 Load Agents (Cold): {elapsed_ms:.3f}ms")

    @pytest.mark.benchmark
    def test_load_agents_hot_cache(self, loader):
        """加载 Agent 原型 (热缓存) < 1ms"""
        # 预热缓存
        loader.get_agent_archetypes()
        iterations = 100

        start = time.perf_counter()
        for _ in range(iterations):
            loader.get_agent_archetypes()
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 1.0, f"加载 Agent 原型 (缓存) 过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Load Agents (Hot): {elapsed_ms:.3f}ms/次")

    @pytest.mark.benchmark
    def test_load_tools_cold_cache(self, loader):
        """加载 Tool 原型 (冷缓存) < 100ms"""
        loader.invalidate_cache()

        start = time.perf_counter()
        loader.get_tool_archetypes()
        elapsed_ms = (time.perf_counter() - start) * 1000

        assert elapsed_ms < 100.0, f"加载 Tool 原型过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Load Tools (Cold): {elapsed_ms:.3f}ms")

    @pytest.mark.benchmark
    def test_get_agent_by_id(self, loader):
        """按 ID 获取 Agent < 1ms"""
        iterations = 100

        start = time.perf_counter()
        for _ in range(iterations):
            loader.get_agent("test-agent")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 1.0, f"获取 Agent 过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Get Agent by ID: {elapsed_ms:.3f}ms/次")


# ════════════════════════════════════════════════════════════════
# 并发性能基准
# ════════════════════════════════════════════════════════════════


class TestConcurrencyBenchmark:
    """并发性能基准测试"""

    @pytest.mark.benchmark
    def test_concurrent_transient_writes(self, manager):
        """并发临时记忆写入 < 10ms/操作"""
        import threading

        errors = []
        write_times = []
        lock = threading.Lock()

        def write_many(thread_id: int):
            try:
                for i in range(50):
                    start = time.perf_counter()
                    manager.write_transient(f"t{thread_id}_{i}", i)
                    elapsed = (time.perf_counter() - start) * 1000
                    with lock:
                        write_times.append(elapsed)
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=write_many, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0, f"并发错误：{errors}"
        avg_ms = sum(write_times) / len(write_times)
        assert avg_ms < 10.0, f"并发写入过慢：{avg_ms:.3f}ms"
        print(f"\n📊 Concurrent Write Latency: {avg_ms:.3f}ms/操作")

    @pytest.mark.benchmark
    def test_concurrent_private_writes(self, manager):
        """并发私有记忆写入 < 50ms/操作"""
        import threading

        errors = []
        write_times = []
        lock = threading.Lock()

        def write_many(thread_id: int):
            try:
                for i in range(20):
                    start = time.perf_counter()
                    manager.write_private(f"t{thread_id}_{i}", {"data": i})
                    elapsed = (time.perf_counter() - start) * 1000
                    with lock:
                        write_times.append(elapsed)
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=write_many, args=(i,)) for i in range(3)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0, f"并发错误：{errors}"
        avg_ms = sum(write_times) / len(write_times)
        assert avg_ms < 50.0, f"并发写入过慢：{avg_ms:.3f}ms"
        print(f"\n📊 Concurrent Private Write Latency: {avg_ms:.3f}ms/操作")


# ════════════════════════════════════════════════════════════════
# 内存使用基准
# ════════════════════════════════════════════════════════════════


class TestMemoryUsageBenchmark:
    """内存使用基准测试"""

    @pytest.mark.benchmark
    def test_memory_manager_footprint(self, loader, mem_dir):
        """MemoryManager 内存占用 < 50MB"""
        import tracemalloc

        tracemalloc.start()

        # 创建多个 MemoryManager 实例
        managers = []
        for i in range(10):
            mgr = MemoryManager(
                agent_id=f"agent-{i}",
                task_id=f"task-{i}",
                archetype_loader=loader,
                base_dir=mem_dir,
            )
            managers.append(mgr)

            # 写入一些数据
            for j in range(100):
                mgr.write_transient(f"key_{j}", "value" * 100)

        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        peak_mb = peak / 1024 / 1024
        assert peak_mb < 50.0, f"内存占用过高：{peak_mb:.2f}MB"
        print(f"\n📊 Memory Footprint: {peak_mb:.2f}MB (peak)")

        # 清理
        for mgr in managers:
            mgr.close()


# ════════════════════════════════════════════════════════════════
# 性能回归检测
# ════════════════════════════════════════════════════════════════


class TestRegressionDetection:
    """性能回归检测"""

    @pytest.mark.benchmark
    def test_no_regression_transient_write(self, manager):
        """无临时记忆写入性能回归"""
        iterations = 100

        start = time.perf_counter()
        for i in range(iterations):
            manager.write_transient(f"regression_{i}", "value")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        # 基准线：0.5ms，允许 20% 回归
        baseline_ms = 0.5
        threshold_ms = baseline_ms * 1.2

        assert elapsed_ms < threshold_ms, f"性能回归：{elapsed_ms:.3f}ms > {threshold_ms:.3f}ms"
        print(
            f"\n📊 Regression Check (Transient Write): {elapsed_ms:.3f}ms < {threshold_ms:.3f}ms ✅"
        )
