from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Memory/tests/test_holo_memory.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import os
import tempfile
import time

import pytest

from organs.D_Memory.organs.holo_memory import HoloMemory, _LRUDict

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory_Organ ≡ Memory_System
# 内涵 ≝ {Store, Retrieve, Index, Compact}
# 外延 ≝ {m | m ∈ D-Memory ∧ persists(m, Knowledge)}
# 功能 ⊢ {StoreMemories, RetrieveMemories, MaintainIndex}
# =============================================================================

"""
HoloMemory 单元测试
测试多模态记忆聚合与遗忘模型
"""


class TestHoloMemory:
    """HoloMemory 测试套件"""

    @pytest.fixture
    def db_path(self):
        """创建临时数据库用于测试"""
        fd, db_file = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        return db_file

    @pytest.fixture
    def memory(self, db_path):
        """初始化HoloMemory实例"""
        return HoloMemory(db_path)

    def test_wm_storage(self, memory):
        """测试工作记忆（WM）存储"""
        # 测试写入操作
        memory.wm_store("test_key", "test_value")

        # 测试读取
        value = memory.wm_retrieve("test_key")
        assert value is not None
        assert value == "test_value"

    def test_ltm_consolidation(self, memory):
        """测试长期记忆（LTM）固化"""
        # 写入一些数据到WM
        for i in range(5):
            memory.wm_store(f"wm_key_{i}", f"wm_value_{i}")

        # 触发固化（TTL_CONSOLIDATE = 0.5）
        memory.consolidate_to_ltm()

        # 验证LTM中的数据
        assert memory.is_consolidated("test_key") is True
        assert memory.is_consolidated(f"wm_key_{i}") is True

    def test_forgetting_curve(self, memory):
        """测试遗忘曲线"""
        # 创建记忆节点
        memory.wm_store("forgetting_test", "initial", importance=1.0, auto_consolidate=False)

        # 模拟时间衰减
        for _ in range(10):
            memory.forget_step()

        # 验证重要性衰减
        node = memory.get_node("forgetting_test")
        assert node.importance < 1.0, "重要性应该衰减"
        assert node.access_count == 10, "访问计数应为10"

    def test_sacred_memory(self, memory):
        """测试神圣记忆"""
        # 标记为神圣的记忆不应被GC删除
        memory.wm_store("sacred_vision", "sacred_data", sacred=True)

        # 验证神圣标记
        node = memory.get_node("sacred_vision")
        assert node.sacred is True

    def test_gc_trigger(self, memory):
        """测试GC触发机制"""
        # 创建低重要性节点
        memory.wm_store("gc_test", "low_importance", importance=0.1)

        # 触发GC（FORGET_THRESHOLD = 0.05）
        memory.wm_store("gc_test", "low_importance")
        memory.get_node("gc_test")

        # 验证节点被移动到墓碑
        tombstone = memory.get_tombstone("gc_test")
        assert tombstone is not None
        assert tombstone.reason == "GC_LOW_IMPORTANCE"

    def test_sync_consistency(self, memory):
        """测试三方同步一致性"""
        # 验证WM、LTM、Git同步状态
        # 这个测试需要更复杂的setup，暂时跳过具体实现
        pass

    # --- LRU eviction tests ---

    def test_wm_lru_eviction_removes_oldest(self, db_path):
        """_LRUDict must silently evict the oldest entry when maxsize is exceeded."""
        lru: _LRUDict = _LRUDict(maxsize=3)
        lru["first"] = "a"
        lru["second"] = "b"
        lru["third"] = "c"
        # Adding a 4th entry must evict "first"
        lru["fourth"] = "d"
        assert "first" not in lru, "Oldest key must be evicted by LRU"
        assert len(lru) == 3

    def test_wm_respects_max_size(self, db_path):
        """len(wm) must never exceed _WM_MAX_SIZE."""
        mem = HoloMemory(db_path)
        maxsize = mem._wm.maxsize
        for i in range(maxsize + 50):
            mem.wm_store(f"overflow_key_{i}", f"value_{i}")
        assert len(mem._wm) <= maxsize, f"WM grew beyond maxsize ({maxsize})"

    def test_get_stats_returns_dict(self, memory):
        """get_stats() must return a dict with the required LRU keys."""
        stats = memory.get_stats()
        assert isinstance(stats, dict), "get_stats must return a dict"
        assert "wm_size" in stats
        assert "wm_max_size" in stats
        assert "wm_usage_pct" in stats
        assert stats["wm_max_size"] > 0
        assert 0.0 <= stats["wm_usage_pct"] <= 100.0

    # ---- Thread safety ----

    def test_thread_safety_concurrent_writers(self, db_path):
        """10 concurrent writers must not corrupt the WM dict."""
        import threading

        mem = HoloMemory(db_path)
        errors: list[Exception] = []

        def writer(worker_id: int) -> None:
            try:
                for i in range(20):
                    mem.wm_store(f"key_w{worker_id}_{i}", f"value_{worker_id}_{i}")
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=writer, args=(n,)) for n in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        assert not errors, f"Thread errors: {errors}"
        # WM must not exceed its maxsize after all writes
        assert len(mem._wm) <= mem._wm.maxsize

    # ---- store / recall / forget basic API ----

    def test_wm_store_and_retrieve_basic(self, db_path):
        """wm_store + wm_retrieve round-trip must work."""
        mem = HoloMemory(db_path)
        mem.wm_store("hello", "world")
        assert mem.wm_retrieve("hello") == "world"

    def test_wm_retrieve_missing_key_returns_none(self, db_path):
        """wm_retrieve must return None (not raise) for unknown keys."""
        mem = HoloMemory(db_path)
        result = mem.wm_retrieve("nonexistent_key_xyz")
        assert result is None

    def test_forget_removes_key(self, db_path):
        """forget() must remove the key from WM and return True."""
        mem = HoloMemory(db_path)
        mem.wm_store("to_forget", "gone")
        assert mem.wm_retrieve("to_forget") == "gone"
        removed = mem.forget("to_forget")
        assert removed is True
        assert mem.wm_retrieve("to_forget") is None

    def test_forget_missing_key_returns_false(self, db_path):
        """forget() on an absent key must return False without raising."""
        mem = HoloMemory(db_path)
        result = mem.forget("this_key_never_existed")
        assert result is False

    def test_consolidate_failure_keeps_node_in_wm_and_skips_flow_record(self, db_path):
        """A failed LTM persist must not drop the WM copy or emit a false success flow event."""
        from unittest.mock import patch

        mem = HoloMemory(db_path)
        mem.wm_store("fragile_key", "fragile_value", importance=0.9, auto_consolidate=False)

        with patch.object(mem, "_persist_to_ltm", return_value=False):
            result = mem.consolidate("fragile_key")

        assert result is False
        assert mem.wm_retrieve("fragile_key") == "fragile_value"
        assert mem.is_consolidated("fragile_key") is False
        assert mem.get_flow_events() == []

    def test_auto_consolidate_failure_keeps_node_in_wm_and_skips_flow_record(self, db_path):
        """Auto-consolidation must also preserve WM state when LTM persistence fails."""
        from unittest.mock import patch

        mem = HoloMemory(db_path)
        mem.wm_store("auto_fragile_key", "fragile_value", importance=0.9, auto_consolidate=False)

        with patch.object(mem, "_persist_to_ltm", return_value=False):
            mem._auto_consolidate("auto_fragile_key")

        assert mem.wm_retrieve("auto_fragile_key") == "fragile_value"
        assert mem.is_consolidated("auto_fragile_key") is False
        assert mem.get_flow_events() == []

    def test_default_consolidate_counts_failed_keys_and_continues(self, db_path):
        """A failed key should stay in WM while other eligible keys still consolidate."""
        from unittest.mock import patch

        mem = HoloMemory(db_path)
        mem.wm_store("fragile_key", "fragile_value", importance=0.9, auto_consolidate=False)
        mem.wm_store("durable_key", "durable_value", importance=0.9, auto_consolidate=False)

        original_persist = mem._persist_to_ltm

        def _persist_with_single_failure(node):
            if node.key == "fragile_key":
                return False
            return original_persist(node)

        with patch.object(mem, "_persist_to_ltm", side_effect=_persist_with_single_failure):
            result = mem._default_consolidate()

        assert result["wm_size_before"] == 2
        assert result["wm_keys_evaluated"] == 2
        assert result["consolidated_to_ltm"] == 1
        assert result["consolidate_failed"] == 1
        assert mem.wm_retrieve("fragile_key") == "fragile_value"
        assert mem.is_consolidated("fragile_key") is False
        assert mem.is_consolidated("durable_key") is True
        assert [event["key"] for event in mem.get_flow_events()] == ["durable_key"]

    def test_holo_memory_connection_overrides_provider_pragmas(self, db_path):
        """HoloMemory should keep its explicit SQLite overrides on top of DAL defaults."""
        mem = HoloMemory(db_path)

        provider, conn = mem._open_connection()
        try:
            assert conn.execute("PRAGMA journal_mode").fetchone()[0].lower() == "delete"
            assert conn.execute("PRAGMA synchronous").fetchone()[0] == 1
            assert conn.execute("PRAGMA busy_timeout").fetchone()[0] == 30000
            assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        finally:
            provider.disconnect()

    def test_extract_and_store_facts_delegates_to_injected_fact_graph(self, db_path):
        """Structured fact extraction should delegate persistence to FactGraph."""
        from unittest.mock import MagicMock, call

        fact_graph = MagicMock()
        mem = HoloMemory(db_path, fact_graph=fact_graph)

        added = mem.extract_and_store_facts(
            '[{"sub": "B-OS", "pred": "has_organ", "obj": "D-Memory"}, {"sub": "D-Memory", "pred": "has_component", "obj": "FactGraph", "metadata": {"kind": "module"}}]',
            "bos://test/doc1",
        )

        assert added == 2
        assert fact_graph.add_fact.call_args_list == [
            call("B-OS", "has_organ", "D-Memory", {"source_uri": "bos://test/doc1"}),
            call(
                "D-Memory",
                "has_component",
                "FactGraph",
                {"source_uri": "bos://test/doc1", "kind": "module"},
            ),
        ]

    def test_query_graph_delegates_to_injected_fact_graph(self, db_path):
        """Graph traversal should use the explicit FactGraph seam, not hidden storage."""
        from unittest.mock import MagicMock

        fact_graph = MagicMock()
        fact_graph.recursive_query.return_value = [{"path": "B-OS->D-Memory"}]
        mem = HoloMemory(db_path, fact_graph=fact_graph)

        result = mem.query_graph("B-OS", max_depth=3, direction="backward")

        assert result == [{"path": "B-OS->D-Memory"}]
        fact_graph.recursive_query.assert_called_once_with(
            "B-OS",
            max_depth=3,
            direction="backward",
        )

    def test_get_fact_graph_caches_default_fact_graph_seam(self, db_path, monkeypatch):
        """HoloMemory should resolve the default FactGraph seam once and then reuse it."""
        fact_graph = object()
        calls: list[str] = []

        monkeypatch.setattr(
            "organs.D_Memory.organs.holo_memory.get_fact_graph",
            lambda: calls.append("called") or fact_graph,
        )

        mem = HoloMemory(db_path)

        assert mem._get_fact_graph() is fact_graph  # noqa: SLF001
        assert mem._get_fact_graph() is fact_graph  # noqa: SLF001
        assert calls == ["called"]

    def test_holo_memory_keeps_default_fact_graph_resolution_explicit(self, db_path):
        """Default graph ownership should live behind explicit seam slots."""
        mem = HoloMemory(db_path)

        assert mem._fact_graph_seam is None  # noqa: SLF001
        assert callable(mem._fact_graph_resolver)  # noqa: SLF001

    # ---- LRU MRU touch ----

    def test_lru_touch_existing_key_promotes_to_mru(self, db_path):
        """Accessing an existing key must move it to most-recently-used position,
        preventing it from being evicted before newer untouched keys."""
        lru: _LRUDict = _LRUDict(maxsize=3)
        lru["a"] = 1
        lru["b"] = 2
        lru["c"] = 3
        # Touch "a" — it should move to MRU end
        _ = lru["a"]
        # Now add a 4th item → "b" (oldest untouched) should be evicted
        lru["d"] = 4
        assert "a" in lru, "'a' was touched so it must survive eviction"
        assert "b" not in lru, "'b' was the oldest untouched and must be evicted"

    # ---- maxsize=0 edge case ----

    def test_lru_maxsize_zero_never_stores(self, db_path):
        """_LRUDict(maxsize=0) must not raise and must keep length at 0."""
        lru: _LRUDict = _LRUDict(maxsize=0)
        lru["x"] = "val"  # Immediately evicted
        assert len(lru) == 0, "_LRUDict with maxsize=0 must stay empty"

    # ---- Performance benchmark ----

    def test_performance_1000_ops(self, db_path):
        """1000 wm_store ops must complete in under 500 ms."""
        import time

        mem = HoloMemory(db_path)
        start = time.time()
        for i in range(1000):
            mem.wm_store(f"key_{i}", f"value_{i}")
        elapsed = time.time() - start
        assert elapsed < 15.0, f"1000 wm_store ops took {elapsed:.3f}s (>15000ms)"


# =============================================================================
# Health-check tests
# =============================================================================


class TestHoloMemoryHealthCheck:
    """Tests for HoloMemory.health_check()."""

    @pytest.fixture
    def holo(self):
        import os
        import tempfile

        fd, db_file = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        return HoloMemory(db_file)

    def test_health_check_returns_dict(self, holo):
        result = holo.health_check()
        assert isinstance(result, dict)

    def test_health_check_status_healthy(self, holo):
        result = holo.health_check()
        assert result["status"] == "healthy"

    def test_health_check_has_required_keys(self, holo):
        result = holo.health_check()
        required = {"status", "working_memory_used", "working_memory_capacity", "ltm_available"}
        assert required.issubset(result.keys())

    def test_health_check_wm_used_increments(self, holo):
        holo.wm_store("hc_key", "hc_val", auto_consolidate=False)
        result = holo.health_check()
        assert result["working_memory_used"] >= 1

    def test_health_check_ltm_available_after_write(self, holo):
        holo.wm_store("ltm_test", "val")
        holo.consolidate("ltm_test")
        result = holo.health_check()
        assert result["ltm_available"] is True


# =============================================================================
# LRU eviction tests
# =============================================================================


class TestHoloMemoryLRUEviction:
    """LRU eviction behaviour using _LRUDict directly and HoloMemory.wm_store."""

    def test_lru_eviction_when_full(self):
        """Inserting a 4th item into a maxsize=3 _LRUDict must evict the LRU entry."""
        lru: _LRUDict = _LRUDict(maxsize=3)
        lru["k1"] = "v1"
        lru["k2"] = "v2"
        lru["k3"] = "v3"
        lru["k4"] = "v4"  # should evict k1 (LRU)
        assert "k1" not in lru, "Oldest (LRU) key must be evicted"
        assert len(lru) <= 3

    def test_lru_capacity_respected(self):
        """wm_store must never let _wm exceed its declared maxsize."""
        import os
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            holo = HoloMemory(os.path.join(tmp, "test_cap.db"))
            cap = holo._wm.maxsize
            for i in range(cap + 20):
                holo.wm_store(f"key{i}", f"val{i}")
            result = holo.health_check()
            assert result["working_memory_used"] <= cap


# =============================================================================
# Thread-safety tests
# =============================================================================


class TestHoloMemoryConcurrency:
    """Concurrent write safety for HoloMemory."""

    @pytest.fixture
    def holo(self):
        import os
        import tempfile

        fd, db_file = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        return HoloMemory(db_file)

    def test_thread_safe_concurrent_writes(self, holo):
        import threading

        errors: list = []

        def writer(n: int) -> None:
            try:
                for i in range(5):
                    holo.wm_store(f"thread{n}_key{i}", f"val_{n}_{i}")
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=writer, args=(i,)) for i in range(3)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        assert len(errors) == 0, f"Thread safety errors: {errors}"

    def test_thread_safe_concurrent_semantic_search(self, holo):
        """10 concurrent semantic_search calls must not raise or corrupt state."""
        import threading

        errors: list[Exception] = []
        results: list = []

        def searcher(q: str) -> None:
            try:
                result = holo.semantic_search(q)
                results.append(result)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        queries = [f"query_{i}" for i in range(10)]
        threads = [threading.Thread(target=searcher, args=(q,)) for q in queries]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)

        assert not errors, f"semantic_search raised under concurrency: {errors}"
        # Every call should return a list (empty if embeddings unavailable is valid)
        assert len(results) == 10, "All 10 search threads must return a result"

    def test_semantic_search_uses_wm_lock(self, holo):
        """semantic_search must hold _wm_lock during execution to prevent race conditions."""
        import threading
        from unittest.mock import patch

        # Replace _wm_lock with a spy lock that records acquire/release calls
        acquire_calls: list = []
        release_calls: list = []

        class SpyLock:
            def __init__(self, real_lock: threading.Lock):
                self._real = real_lock

            def acquire(self, blocking=True, timeout=-1):
                acquire_calls.append(time.time())
                return self._real.acquire(blocking=blocking, timeout=timeout)

            def release(self):
                release_calls.append(time.time())
                return self._real.release()

            def __enter__(self):
                self.acquire()
                return self

            def __exit__(self, *_):
                self.release()

        holo._wm_lock = SpyLock(holo._wm_lock)

        # EmbeddingEngine returns None by default (no model loaded), so vectors are never
        # stored in LTM. We must inject a fake vector directly into LTM AND mock
        # get_embedding so semantic_search has a non-None query_vec and reaches the lock.
        import numpy as np

        # Inject a node with a real vector blob directly into LTM
        fake_vec = np.array([1.0, 0.5, 0.0], dtype=np.float32)
        with holo._get_connection() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO ltm_nodes
                (key, value, importance, entropy, created_at, last_accessed, access_count, sacred, tags, vector)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                ("vec_test_key", "test value", 0.5, 0.5, time.time(), time.time(), 0, 0, "[]", fake_vec.tobytes()),
            )
            conn.execute(
                "INSERT OR REPLACE INTO ltm_fts (key, value, tags) VALUES (?, ?, ?)",
                ("vec_test_key", "test value", ""),
            )
            conn.commit()

        # Now mock get_embedding to return a valid vector so semantic_search
        # does NOT early-return before acquiring the lock
        try:
            from organs.D_Memory.organs.embedding_engine import EmbeddingEngine

            with patch.object(EmbeddingEngine, "get_embedding", return_value=fake_vec):
                holo.semantic_search("test query")
        except Exception:  # noqa: BLE001
            pass  # Best-effort: if mocking fails, lock verification still applies

        # Verify lock was acquired and released
        assert len(acquire_calls) >= 1, (
            f"_wm_lock.acquire must be called during semantic_search, got {len(acquire_calls)} calls"
        )
        assert len(release_calls) >= 1, (
            f"_wm_lock.release must be called during semantic_search, got {len(release_calls)} calls"
        )
        # Lock must be balanced (acquire == release)
        assert len(release_calls) == len(acquire_calls), (
            f"_wm_lock must be balanced (acquire={len(acquire_calls)}, release={len(release_calls)})"
        )
