"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
六层记忆管理系统单元测试
覆盖 ArchetypeLoader (Layer 0) 和 MemoryManager (Layer 1-5)
目标覆盖率: > 80%
"""

import json
import sys
import threading
import time
from pathlib import Path

import pytest

# ── 标准导入 ─────────────────────────────────────────────────

# 由于 conftest.py 已经配置了 sys.path，我们可以直接导入
try:
    from archetype_loader import ArchetypeLoader, get_archetype_loader  # noqa: F401
    from memory_manager import MemoryManager, _ConnectionPool  # noqa: F401
except ImportError:
    # 兼容性回退
    root_path = Path(__file__).parent.parent.parent.parent
    memory_path = root_path / "organs/D-Memory/organs"
    if str(memory_path) not in sys.path:
        sys.path.insert(0, str(memory_path))
    from archetype_loader import ArchetypeLoader
    from memory_manager import MemoryManager


# ── 共享 Fixture ─────────────────────────────────────────────────


@pytest.fixture
def tmp_archetypes(tmp_path):
    """创建最小化的临时原型目录结构"""
    # workers
    workers = tmp_path / "workers"
    workers.mkdir()
    (workers / "test_agent.yaml").write_text(
        "id: test-agent\npersona: Test Agent\ncapabilities:\n- test.*\n",
        encoding="utf-8",
    )
    (workers / "multi_agent.yaml").write_text(
        "id: agent-A\npersona: Agent A\n---\nid: agent-B\npersona: Agent B\n",
        encoding="utf-8",
    )

    # synapses
    synapses = tmp_path / "synapses"
    synapses.mkdir()
    (synapses / "test_tool.yaml").write_text(
        "tool_id: test-tool\nbinary_path: /usr/bin/test\ncapabilities: [test.run]\n",
        encoding="utf-8",
    )

    # cells (laws)
    cells = tmp_path / "cells"
    cells.mkdir()
    (cells / "law_01_test.md").write_text(
        "---\nType: Cell\nStatus: ACTIVE\nVersion: 1.0.0\n---\n# Test Law\nContent.",
        encoding="utf-8",
    )
    (cells / "no_frontmatter.md").write_text(
        "# No Frontmatter\nJust content.",
        encoding="utf-8",
    )

    # skills
    skills = tmp_path / "skills"
    skills.mkdir()
    (skills / "skill_test.md").write_text(
        "---\nType: Skill\nStatus: ACTIVE\n---\n# Test Skill",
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
        agent_id="agent-001",
        task_id="task-001",
        archetype_loader=loader,
        base_dir=mem_dir,
    )
    yield mgr
    mgr.close()


# ════════════════════════════════════════════════════════════════
# ArchetypeLoader 测试
# ════════════════════════════════════════════════════════════════


class TestArchetypeLoader:
    def test_load_agent_archetypes_returns_dict(self, loader):
        agents = loader.get_agent_archetypes()
        assert isinstance(agents, dict)
        assert "test_agent" in agents

    def test_agent_data_structure(self, loader):
        agents = loader.get_agent_archetypes()
        assert agents["test_agent"]["id"] == "test-agent"
        assert agents["test_agent"]["persona"] == "Test Agent"

    def test_load_tool_archetypes(self, loader):
        tools = loader.get_tool_archetypes()
        assert "test_tool" in tools
        assert tools["test_tool"]["tool_id"] == "test-tool"

    def test_load_law_archetypes(self, loader):
        laws = loader.get_law_archetypes()
        assert "law_01_test" in laws
        assert laws["law_01_test"]["Type"] == "Cell"
        assert laws["law_01_test"]["Status"] == "ACTIVE"

    def test_law_without_frontmatter_excluded(self, loader):
        """没有 frontmatter 的 MD 文件不应出现在结果中"""
        laws = loader.get_law_archetypes()
        assert "no_frontmatter" not in laws

    def test_load_skill_archetypes(self, loader):
        skills = loader.get_skill_archetypes()
        assert "skill_test" in skills
        assert skills["skill_test"]["Type"] == "Skill"

    def test_get_agent_by_id_found(self, loader):
        agent = loader.get_agent("test-agent")
        assert agent is not None
        assert agent["id"] == "test-agent"

    def test_get_agent_by_id_not_found(self, loader):
        assert loader.get_agent("nonexistent-agent") is None

    def test_get_tool_by_id_found(self, loader):
        tool = loader.get_tool("test-tool")
        assert tool is not None
        assert tool["tool_id"] == "test-tool"

    def test_get_tool_by_id_not_found(self, loader):
        assert loader.get_tool("nonexistent-tool") is None

    def test_get_law_by_stem(self, loader):
        law = loader.get_law("law_01_test")
        assert law is not None
        assert law["Version"] == "1.0.0"

    def test_list_agent_ids(self, loader):
        ids = loader.list_agent_ids()
        assert "test-agent" in ids

    def test_list_tool_ids(self, loader):
        ids = loader.list_tool_ids()
        assert "test-tool" in ids

    def test_caching_returns_same_object(self, loader):
        """缓存命中时返回同一对象（不重新读取文件）"""
        result1 = loader.get_agent_archetypes()
        result2 = loader.get_agent_archetypes()
        assert result1 is result2

    def test_invalidate_cache(self, loader):
        result1 = loader.get_agent_archetypes()
        loader.invalidate_cache()
        result2 = loader.get_agent_archetypes()
        # 缓存清除后重新加载，是新对象
        assert result1 is not result2

    def test_missing_directory_returns_empty(self, tmp_path):
        """不存在的子目录返回空字典"""
        loader = ArchetypeLoader(archetypes_root=tmp_path)
        assert loader.get_agent_archetypes() == {}
        assert loader.get_tool_archetypes() == {}

    def test_malformed_yaml_skipped(self, tmp_path):
        """格式错误的 YAML 文件被跳过，不影响其他文件"""
        workers = tmp_path / "workers"
        workers.mkdir()
        (workers / "bad.yaml").write_text("key: [unclosed bracket", encoding="utf-8")
        (workers / "good.yaml").write_text("id: good-agent\n", encoding="utf-8")
        loader = ArchetypeLoader(archetypes_root=tmp_path)
        agents = loader.get_agent_archetypes()
        assert "bad" not in agents
        assert "good" in agents

    def test_law_source_file_metadata(self, loader):
        """Law 原型包含 _source_file 元信息"""
        laws = loader.get_law_archetypes()
        assert "_source_file" in laws["law_01_test"]
        assert laws["law_01_test"]["_source_file"] == "law_01_test.md"

    def test_multi_document_yaml(self, loader):
        """多文档 YAML 返回列表"""
        agents = loader.get_agent_archetypes()
        # multi_agent.yaml 包含两个文档
        assert "multi_agent" in agents
        data = agents["multi_agent"]
        assert isinstance(data, list)
        assert len(data) == 2
        ids = [d["id"] for d in data]
        assert "agent-A" in ids
        assert "agent-B" in ids


# ════════════════════════════════════════════════════════════════
# MemoryManager - Layer 0 测试
# ════════════════════════════════════════════════════════════════


class TestMemoryManagerLayer0:
    def test_read_genetic_agents(self, manager):
        data = manager.read_genetic("agents")
        assert isinstance(data, dict)

    def test_read_genetic_tools(self, manager):
        data = manager.read_genetic("tools")
        assert isinstance(data, dict)

    def test_read_genetic_laws(self, manager):
        data = manager.read_genetic("laws")
        assert isinstance(data, dict)

    def test_read_genetic_skills(self, manager):
        data = manager.read_genetic("skills")
        assert isinstance(data, dict)

    def test_read_genetic_with_key(self, manager):
        data = manager.read_genetic("agents", key="test_agent")
        assert data is not None
        assert data["id"] == "test-agent"

    def test_read_genetic_invalid_category(self, manager):
        with pytest.raises(ValueError, match="未知基因记忆类别"):
            manager.read_genetic("invalid_category")

    def test_read_genetic_key_not_found(self, manager):
        result = manager.read_genetic("agents", key="nonexistent")
        assert result is None


# ════════════════════════════════════════════════════════════════
# MemoryManager - Layer 1 (临时记忆) 测试
# ════════════════════════════════════════════════════════════════


class TestMemoryManagerLayer1:
    def test_write_and_read_transient(self, manager):
        manager.write_transient("key1", {"data": 42})
        assert manager.read_transient("key1") == {"data": 42}

    def test_read_transient_default(self, manager):
        assert manager.read_transient("nonexistent", default="fallback") == "fallback"

    def test_read_transient_none_default(self, manager):
        assert manager.read_transient("nonexistent") is None

    def test_transient_overwrite(self, manager):
        manager.write_transient("k", "v1")
        manager.write_transient("k", "v2")
        assert manager.read_transient("k") == "v2"

    def test_clear_transient(self, manager):
        manager.write_transient("k1", "v1")
        manager.write_transient("k2", "v2")
        manager.clear_transient()
        assert manager.read_transient("k1") is None
        assert manager.read_transient("k2") is None

    def test_transient_thread_safety(self, manager):
        """并发写入临时记忆不应崩溃或数据损坏"""
        errors = []

        def write_many(thread_id: int):
            try:
                for i in range(200):
                    manager.write_transient(f"t{thread_id}_{i}", i)
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [threading.Thread(target=write_many, args=(tid,)) for tid in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0

    def test_transient_stores_complex_types(self, manager):
        """临时记忆支持复杂数据类型"""
        data = {"list": [1, 2, 3], "nested": {"a": True}}
        manager.write_transient("complex", data)
        assert manager.read_transient("complex") == data


# ════════════════════════════════════════════════════════════════
# MemoryManager - Layer 2 (私有记忆) 测试
# ════════════════════════════════════════════════════════════════


class TestMemoryManagerLayer2:
    def test_write_and_read_private(self, manager):
        manager.write_private("pkey", {"nested": [1, 2, 3]})
        assert manager.read_private("pkey") == {"nested": [1, 2, 3]}

    def test_read_private_default(self, manager):
        assert manager.read_private("missing", default="default_val") == "default_val"

    def test_private_overwrite(self, manager):
        manager.write_private("k", "v1")
        manager.write_private("k", "v2")
        assert manager.read_private("k") == "v2"

    def test_delete_private(self, manager):
        manager.write_private("del_key", "value")
        manager.delete_private("del_key")
        assert manager.read_private("del_key") is None

    def test_delete_nonexistent_private(self, manager):
        """删除不存在的 key 不应抛出异常"""
        manager.delete_private("nonexistent")  # 不应抛出

    def test_private_persistence_across_instances(self, tmp_archetypes, tmp_path):
        """私有记忆在 MemoryManager 重启后仍然存在"""
        loader = ArchetypeLoader(archetypes_root=tmp_archetypes)
        mem_dir = tmp_path / "memory_persist"
        mem_dir.mkdir()

        mgr1 = MemoryManager("agent-persist", "task-001", loader, mem_dir)
        mgr1.write_private("persist_key", "persist_value")
        mgr1.close()

        mgr2 = MemoryManager("agent-persist", "task-001", loader, mem_dir)
        result = mgr2.read_private("persist_key")
        mgr2.close()

        assert result == "persist_value"

    def test_private_access_count_increments(self, manager):
        """读取私有记忆时 access_count 递增"""
        import sqlite3

        manager.write_private("count_key", "val")
        manager.read_private("count_key")
        manager.read_private("count_key")

        # 直接查询数据库验证
        db_path = manager._base_dir / f"{manager.agent_id}.db"
        conn = sqlite3.connect(str(db_path))
        row = conn.execute(
            "SELECT access_count FROM private_memory WHERE key = ?", ("count_key",)
        ).fetchone()
        conn.close()
        assert row[0] == 2

    def test_private_stores_various_types(self, manager):
        """私有记忆支持各种 JSON 可序列化类型"""
        test_cases = [
            ("int", 42),
            ("float", 3.14),
            ("bool", True),
            ("none", None),
            ("list", [1, "a", True]),
            ("dict", {"key": "value"}),
            ("string", "hello world"),
        ]
        for key, value in test_cases:
            manager.write_private(key, value)
            assert manager.read_private(key) == value, f"类型 {key} 读写不一致"


# ════════════════════════════════════════════════════════════════
# MemoryManager - Layer 3 (共享记忆) 测试
# ════════════════════════════════════════════════════════════════


class TestMemoryManagerLayer3:
    def test_write_and_read_shared(self, manager):
        manager.write_shared("skey", "shared_value")
        assert manager.read_shared("skey") == "shared_value"

    def test_read_shared_default(self, manager):
        assert manager.read_shared("missing", default=99) == 99

    def test_clear_shared(self, manager):
        manager.write_shared("sk", "sv")
        manager.clear_shared()
        assert manager.read_shared("sk") is None

    def test_shared_multi_agent_same_task(self, tmp_archetypes, tmp_path):
        """同一任务的多个 Agent 共享同一共享记忆"""
        loader = ArchetypeLoader(archetypes_root=tmp_archetypes)
        mem_dir = tmp_path / "memory_shared"
        mem_dir.mkdir()

        mgr_a = MemoryManager("agent-A", "task-shared", loader, mem_dir)
        mgr_b = MemoryManager("agent-B", "task-shared", loader, mem_dir)

        mgr_a.write_shared("shared_data", "from_A")
        result = mgr_b.read_shared("shared_data")

        mgr_a.close()
        mgr_b.close()

        assert result == "from_A"

    def test_shared_isolated_by_task(self, tmp_archetypes, tmp_path):
        """不同任务的共享记忆相互隔离"""
        loader = ArchetypeLoader(archetypes_root=tmp_archetypes)
        mem_dir = tmp_path / "memory_isolated"
        mem_dir.mkdir()

        mgr1 = MemoryManager("agent-X", "task-001", loader, mem_dir)
        mgr2 = MemoryManager("agent-X", "task-002", loader, mem_dir)

        mgr1.write_shared("key", "task1_value")
        result = mgr2.read_shared("key")

        mgr1.close()
        mgr2.close()

        assert result is None


# ════════════════════════════════════════════════════════════════
# MemoryManager - Layer 4 (共识记忆) 测试
# ════════════════════════════════════════════════════════════════


class TestMemoryManagerLayer4:
    def test_write_and_read_consensus(self, manager):
        manager.write_consensus("ckey", {"rule": "no_delete"})
        assert manager.read_consensus("ckey") == {"rule": "no_delete"}

    def test_read_consensus_default(self, manager):
        assert manager.read_consensus("missing", default="fallback") == "fallback"

    def test_consensus_file_created(self, manager):
        """写入共识记忆后文件应存在"""
        manager.write_consensus("file_test", "value")
        file_path = manager._consensus_dir / "file_test.json"
        assert file_path.exists()

    def test_consensus_file_format(self, manager):
        """共识记忆文件包含正确的元数据"""
        manager.write_consensus("meta_test", "meta_value")
        file_path = manager._consensus_dir / "meta_test.json"
        payload = json.loads(file_path.read_text(encoding="utf-8"))
        assert payload["key"] == "meta_test"
        assert payload["value"] == "meta_value"
        assert payload["writer_agent"] == manager.agent_id
        assert payload["task_id"] == manager.task_id
        assert "updated_at" in payload

    def test_consensus_overwrite(self, manager):
        manager.write_consensus("ow_key", "v1")
        manager.write_consensus("ow_key", "v2")
        assert manager.read_consensus("ow_key") == "v2"


# ════════════════════════════════════════════════════════════════
# MemoryManager - Layer 5 (集体记忆) 测试
# ════════════════════════════════════════════════════════════════


class TestMemoryManagerLayer5:
    def test_read_collective_returns_dict(self, manager):
        result = manager.read_collective()
        assert isinstance(result, dict)

    def test_read_collective_laws_category(self, manager):
        result = manager.read_collective(category="laws")
        assert isinstance(result, dict)


# ════════════════════════════════════════════════════════════════
# MemoryManager - 统一读取接口测试
# ════════════════════════════════════════════════════════════════


class TestMemoryManagerUnifiedRead:
    def test_read_memory_from_transient(self, manager):
        manager.write_transient("unified_key", "transient_val")
        val, layer = manager.read_memory("unified_key")
        assert val == "transient_val"
        assert layer == 1

    def test_read_memory_from_private(self, manager):
        manager.write_private("priv_key", "priv_val")
        val, layer = manager.read_memory("priv_key")
        assert val == "priv_val"
        assert layer == 2

    def test_read_memory_from_shared(self, manager):
        manager.write_shared("shared_key", "shared_val")
        val, layer = manager.read_memory("shared_key")
        assert val == "shared_val"
        assert layer == 3

    def test_read_memory_from_consensus(self, manager):
        manager.write_consensus("cons_key", "cons_val")
        val, layer = manager.read_memory("cons_key")
        assert val == "cons_val"
        assert layer == 4

    def test_read_memory_not_found(self, manager):
        val, layer = manager.read_memory("nonexistent_key_xyz")
        assert val is None
        assert layer == -1

    def test_read_memory_with_default(self, manager):
        val, layer = manager.read_memory("nonexistent", default="fallback")
        assert val == "fallback"
        assert layer == -1

    def test_read_memory_l1_priority_over_l2(self, manager):
        """L1 临时记忆优先于 L2 私有记忆"""
        manager.write_private("overlap", "from_private")
        manager.write_transient("overlap", "from_transient")
        val, layer = manager.read_memory("overlap")
        assert val == "from_transient"
        assert layer == 1

    def test_read_memory_l2_priority_over_l3(self, manager):
        """L2 私有记忆优先于 L3 共享记忆"""
        manager.write_shared("overlap2", "from_shared")
        manager.write_private("overlap2", "from_private")
        val, layer = manager.read_memory("overlap2")
        assert val == "from_private"
        assert layer == 2


# ════════════════════════════════════════════════════════════════
# MemoryManager - 生命周期测试
# ════════════════════════════════════════════════════════════════


class TestMemoryManagerLifecycle:
    def test_cleanup_task_clears_transient_and_shared(self, manager):
        manager.write_transient("t", "tv")
        manager.write_shared("s", "sv")
        manager.write_private("p", "pv")  # 私有记忆不应被清除
        manager.cleanup_task()
        assert manager.read_transient("t") is None
        assert manager.read_shared("s") is None
        assert manager.read_private("p") == "pv"  # 私有记忆保留

    def test_context_manager_closes_pools(self, tmp_archetypes, tmp_path):
        """上下文管理器退出后连接池已关闭"""
        loader = ArchetypeLoader(archetypes_root=tmp_archetypes)
        mem_dir = tmp_path / "memory_ctx"
        mem_dir.mkdir()
        with MemoryManager("agent-ctx", "task-ctx", loader, mem_dir) as mgr:
            mgr.write_transient("k", "v")
            assert mgr.read_transient("k") == "v"
        # 退出后不应抛出异常（连接池已关闭）

    def test_close_idempotent(self, manager):
        """多次调用 close() 不应抛出异常"""
        manager.close()
        manager.close()  # 第二次调用不应崩溃


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestPerformance:
    @pytest.fixture
    def perf_manager(self, loader, tmp_path):
        mem_dir = tmp_path / "memory_perf"
        mem_dir.mkdir()
        mgr = MemoryManager("perf-agent", "perf-task", loader, mem_dir)
        yield mgr
        mgr.close()

    def test_transient_read_latency_under_1ms(self, perf_manager):
        """临时记忆读取平均延迟 < 1ms"""
        perf_manager.write_transient("perf_key", "value")
        start = time.perf_counter()
        for _ in range(1000):
            perf_manager.read_transient("perf_key")
        avg_ms = (time.perf_counter() - start) * 1000 / 1000
        assert avg_ms < 1.0, f"临时记忆读取过慢: {avg_ms:.3f}ms/次"

    def test_private_write_latency_under_50ms(self, perf_manager):
        """私有记忆单次写入 < 50ms"""
        start = time.perf_counter()
        perf_manager.write_private("perf_write", {"data": "x" * 100})
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert elapsed_ms < 50.0, f"私有记忆写入过慢: {elapsed_ms:.3f}ms"

    def test_private_read_latency_under_10ms(self, perf_manager):
        """私有记忆单次读取 < 10ms"""
        perf_manager.write_private("perf_read", "value")
        start = time.perf_counter()
        perf_manager.read_private("perf_read")
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert elapsed_ms < 10.0, f"私有记忆读取过慢: {elapsed_ms:.3f}ms"

    def test_archetype_loader_cache_performance(self, loader):
        """缓存命中时加载速度极快（< 0.1ms）"""
        loader.get_agent_archetypes()  # 预热缓存
        start = time.perf_counter()
        for _ in range(1000):
            loader.get_agent_archetypes()
        avg_ms = (time.perf_counter() - start) * 1000 / 1000
        assert avg_ms < 0.1, f"缓存读取过慢: {avg_ms:.4f}ms/次"
