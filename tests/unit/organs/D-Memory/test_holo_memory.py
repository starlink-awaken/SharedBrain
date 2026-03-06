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
---
"""
import os
import sys

sys.path.insert(0, "organs/D-Memory/organs")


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

import tempfile

import pytest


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
        from holo_memory import HoloMemory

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
        memory.wm_store("forgetting_test", "initial", importance=1.0)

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
        from holo_memory import _LRUDict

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
        from holo_memory import HoloMemory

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
