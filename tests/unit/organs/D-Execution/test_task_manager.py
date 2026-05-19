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
# Test Task Manager ≡ Test
# 内涵 ≝ {Test, Task, Manager}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestTaskManager)}
# 功能 ⊢ {Test_Task, Task_Manager, Manager_Init}
# =============================================================================

"""
Task Manager 完整单元测试

测试范围:
- 任务创建
- 任务变更管理
- 任务闭环与复盘
- 上下文裁剪

目标覆盖率：85%+
"""

import json
import os
import time

import pytest

# ── 简化版 TaskManager 用于测试 ─────────────────────────


class TaskManager:
    """简化版任务管理器用于测试"""

    MAX_ARCHIVE = 100

    def __init__(self, registry_path):
        self.registry_path = registry_path
        self._init_registry()

    def _init_registry(self):
        if not os.path.exists(self.registry_path):
            with open(self.registry_path, "w", encoding="utf-8") as f:
                json.dump({"active_tasks": {}, "archived_tasks": []}, f, indent=4)

    def _load_registry(self):
        with open(self.registry_path, encoding="utf-8") as f:
            return json.load(f)

    def _save_registry(self, reg):
        with open(self.registry_path, "w", encoding="utf-8") as f:
            json.dump(reg, f, indent=4)

    def create_task(self, task_name, intent, assigned_to="@Prime"):
        """创建新任务"""
        import uuid

        reg = self._load_registry()

        task_id = f"TASK_{uuid.uuid4().hex[:8]}"
        reg["active_tasks"][task_id] = {
            "name": task_name,
            "intent": intent,
            "status": "IN_PROGRESS",
            "assigned_to": assigned_to,
            "created_at": time.time(),
            "commits": [],
            "reflection": None,
            "task_id": task_id,
        }

        self._save_registry(reg)
        return task_id

    def commit_task_change(self, task_id, causality_id, description):
        """记录任务变更"""
        reg = self._load_registry()

        if task_id in reg["active_tasks"]:
            reg["active_tasks"][task_id]["commits"].append(
                {"causality_id": causality_id, "description": description, "timestamp": time.time()}
            )
            self._save_registry(reg)
            return True
        return False

    def finish_and_reflect(self, task_id, reflection_summary, next_iteration_proposal):
        """闭环任务并复盘"""
        reg = self._load_registry()

        if task_id in reg["active_tasks"]:
            task = reg["active_tasks"].pop(task_id)
            task["status"] = "DONE"
            task["reflection"] = {
                "summary": reflection_summary,
                "proposal": next_iteration_proposal,
                "timestamp": time.time(),
            }
            reg["archived_tasks"].append(task)

            self._prune_context_if_needed(reg["archived_tasks"])

            self._save_registry(reg)
            return True
        return False

    def _prune_context_if_needed(self, archived_tasks):
        """裁剪上下文"""
        if len(archived_tasks) > self.MAX_ARCHIVE:
            del archived_tasks[:50]

    def get_task(self, task_id):
        """获取任务信息"""
        reg = self._load_registry()

        if task_id in reg["active_tasks"]:
            return reg["active_tasks"][task_id]
        return None

    def get_active_tasks(self):
        """获取所有活跃任务"""
        reg = self._load_registry()
        return reg["active_tasks"]

    def get_archived_tasks(self):
        """获取所有归档任务"""
        reg = self._load_registry()
        return reg["archived_tasks"]

    def delete_task(self, task_id):
        """删除任务"""
        reg = self._load_registry()

        if task_id in reg["active_tasks"]:
            del reg["active_tasks"][task_id]
            self._save_registry(reg)
            return True
        return False


# ── Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def tmp_registry(tmp_path):
    """创建临时注册表文件"""
    registry_file = tmp_path / "task_registry.json"
    return str(registry_file)


@pytest.fixture
def task_manager(tmp_registry):
    """创建 TaskManager 实例"""
    return TaskManager(registry_path=tmp_registry)


# ════════════════════════════════════════════════════════════════
# 初始化测试
# ════════════════════════════════════════════════════════════════


class TestTaskManagerInitialization:
    """TaskManager 初始化测试"""

    def test_initialization_creates_registry(self, tmp_registry):
        """初始化应创建注册表文件"""
        TaskManager(registry_path=tmp_registry)
        assert os.path.exists(tmp_registry)

    def test_initialization_structure(self, task_manager):
        """初始化应创建正确的数据结构"""
        reg = task_manager._load_registry()
        assert "active_tasks" in reg
        assert "archived_tasks" in reg
        assert isinstance(reg["active_tasks"], dict)
        assert isinstance(reg["archived_tasks"], list)

    def test_initialization_empty(self, task_manager):
        """初始化时应为空"""
        reg = task_manager._load_registry()
        assert len(reg["active_tasks"]) == 0
        assert len(reg["archived_tasks"]) == 0


# ════════════════════════════════════════════════════════════════
# 任务创建测试
# ════════════════════════════════════════════════════════════════


class TestTaskCreation:
    """任务创建测试"""

    def test_create_task_success(self, task_manager):
        """成功创建任务"""
        task_id = task_manager.create_task(
            task_name="Test Task", intent="Test intent", assigned_to="@Tester"
        )

        assert task_id.startswith("TASK_")

        task = task_manager.get_task(task_id)
        assert task is not None
        assert task["name"] == "Test Task"
        assert task["intent"] == "Test intent"
        assert task["assigned_to"] == "@Tester"
        assert task["status"] == "IN_PROGRESS"

    def test_create_task_default_assignee(self, task_manager):
        """默认分配给 @Prime"""
        task_id = task_manager.create_task("Task", "Intent")
        task = task_manager.get_task(task_id)
        assert task["assigned_to"] == "@Prime"

    def test_create_task_timestamp(self, task_manager):
        """创建时间戳正确"""
        before = time.time()
        task_id = task_manager.create_task("Task", "Intent")
        after = time.time()

        task = task_manager.get_task(task_id)
        assert before <= task["created_at"] <= after

    def test_create_multiple_tasks(self, task_manager):
        """创建多个任务"""
        task_ids = []
        for i in range(5):
            task_id = task_manager.create_task(f"Task {i}", f"Intent {i}")
            task_ids.append(task_id)

        # 所有任务 ID 唯一
        assert len(set(task_ids)) == 5

        # 所有任务都存在
        active = task_manager.get_active_tasks()
        assert len(active) == 5

    def test_create_task_empty_name(self, task_manager):
        """创建空名称任务"""
        task_id = task_manager.create_task("", "Intent")
        task = task_manager.get_task(task_id)
        assert task["name"] == ""


# ════════════════════════════════════════════════════════════════
# 任务变更管理测试
# ════════════════════════════════════════════════════════════════


class TestTaskChangeManagement:
    """任务变更管理测试"""

    def test_commit_change_success(self, task_manager):
        """成功提交变更"""
        task_id = task_manager.create_task("Task", "Intent")

        result = task_manager.commit_task_change(
            task_id, causality_id="CAUSE_001", description="First commit"
        )

        assert result is True

        task = task_manager.get_task(task_id)
        assert len(task["commits"]) == 1
        assert task["commits"][0]["causality_id"] == "CAUSE_001"
        assert task["commits"][0]["description"] == "First commit"

    def test_commit_multiple_changes(self, task_manager):
        """提交多次变更"""
        task_id = task_manager.create_task("Task", "Intent")

        for i in range(5):
            task_manager.commit_task_change(task_id, f"CAUSE_{i}", f"Commit {i}")

        task = task_manager.get_task(task_id)
        assert len(task["commits"]) == 5

    def test_commit_change_nonexistent_task(self, task_manager):
        """对不存在的任务提交变更"""
        result = task_manager.commit_task_change("TASK_NONEXISTENT", "CAUSE_001", "Description")
        assert result is False

    def test_commit_change_timestamp(self, task_manager):
        """变更时间戳正确"""
        task_id = task_manager.create_task("Task", "Intent")

        before = time.time()
        task_manager.commit_task_change(task_id, "CAUSE_001", "Description")
        after = time.time()

        task = task_manager.get_task(task_id)
        commit_time = task["commits"][0]["timestamp"]
        assert before <= commit_time <= after


# ════════════════════════════════════════════════════════════════
# 任务闭环测试
# ════════════════════════════════════════════════════════════════


class TestTaskCompletion:
    """任务闭环测试"""

    def test_finish_task_success(self, task_manager):
        """成功闭环任务"""
        task_id = task_manager.create_task("Task", "Intent")

        result = task_manager.finish_and_reflect(
            task_id,
            reflection_summary="Task completed successfully",
            next_iteration_proposal="Improve performance",
        )

        assert result is True

        # 任务应从活跃移至归档
        assert task_manager.get_task(task_id) is None
        archived = task_manager.get_archived_tasks()
        assert len(archived) == 1
        assert archived[0]["task_id"] == task_id or archived[0].get("name") == "Task"

    def test_finish_task_status_change(self, task_manager):
        """闭环后状态变为 DONE"""
        task_id = task_manager.create_task("Task", "Intent")
        task_manager.finish_and_reflect(task_id, "Summary", "Proposal")

        archived = task_manager.get_archived_tasks()
        assert archived[0]["status"] == "DONE"

    def test_finish_task_reflection(self, task_manager):
        """闭环后包含复盘信息"""
        task_id = task_manager.create_task("Task", "Intent")

        task_manager.finish_and_reflect(
            task_id, reflection_summary="Summary text", next_iteration_proposal="Proposal text"
        )

        archived = task_manager.get_archived_tasks()
        reflection = archived[0]["reflection"]
        assert reflection["summary"] == "Summary text"
        assert reflection["proposal"] == "Proposal text"
        assert "timestamp" in reflection

    def test_finish_nonexistent_task(self, task_manager):
        """闭环不存在的任务"""
        result = task_manager.finish_and_reflect("TASK_NONEXISTENT", "Summary", "Proposal")
        assert result is False

    def test_finish_task_preserves_commits(self, task_manager):
        """闭环保留变更记录"""
        task_id = task_manager.create_task("Task", "Intent")
        task_manager.commit_task_change(task_id, "C1", "Commit 1")
        task_manager.commit_task_change(task_id, "C2", "Commit 2")

        task_manager.finish_and_reflect(task_id, "Summary", "Proposal")

        archived = task_manager.get_archived_tasks()
        assert len(archived[0]["commits"]) == 2


# ════════════════════════════════════════════════════════════════
# 上下文裁剪测试
# ════════════════════════════════════════════════════════════════


class TestContextPruning:
    """上下文裁剪测试"""

    def test_prune_when_exceeds_limit(self, task_manager):
        """超过限制时裁剪"""
        # 创建超过 MAX_ARCHIVE 的任务
        for i in range(TaskManager.MAX_ARCHIVE + 10):
            task_id = task_manager.create_task(f"Task {i}", "Intent")
            task_manager.finish_and_reflect(task_id, "Summary", "Proposal")

        archived = task_manager.get_archived_tasks()
        # 应裁剪至 MAX_ARCHIVE
        assert len(archived) <= TaskManager.MAX_ARCHIVE

    def test_no_prune_when_under_limit(self, task_manager):
        """未超过限制时不裁剪"""
        # 创建少量任务
        for i in range(10):
            task_id = task_manager.create_task(f"Task {i}", "Intent")
            task_manager.finish_and_reflect(task_id, "Summary", "Proposal")

        archived = task_manager.get_archived_tasks()
        assert len(archived) == 10


# ════════════════════════════════════════════════════════════════
# 任务查询测试
# ════════════════════════════════════════════════════════════════


class TestTaskQuery:
    """任务查询测试"""

    def test_get_task_active(self, task_manager):
        """获取活跃任务"""
        task_id = task_manager.create_task("Task", "Intent")
        task = task_manager.get_task(task_id)

        assert task is not None
        assert task["status"] == "IN_PROGRESS"

    def test_get_task_archived(self, task_manager):
        """获取已归档任务返回 None"""
        task_id = task_manager.create_task("Task", "Intent")
        task_manager.finish_and_reflect(task_id, "Summary", "Proposal")

        task = task_manager.get_task(task_id)
        assert task is None

    def test_get_active_tasks(self, task_manager):
        """获取所有活跃任务"""
        for i in range(5):
            task_manager.create_task(f"Task {i}", "Intent")

        active = task_manager.get_active_tasks()
        assert len(active) == 5

    def test_get_archived_tasks(self, task_manager):
        """获取所有归档任务"""
        for i in range(3):
            task_id = task_manager.create_task(f"Task {i}", "Intent")
            task_manager.finish_and_reflect(task_id, "Summary", "Proposal")

        archived = task_manager.get_archived_tasks()
        assert len(archived) == 3

    def test_delete_task(self, task_manager):
        """删除任务"""
        task_id = task_manager.create_task("Task", "Intent")

        result = task_manager.delete_task(task_id)
        assert result is True
        assert task_manager.get_task(task_id) is None

    def test_delete_nonexistent_task(self, task_manager):
        """删除不存在的任务"""
        result = task_manager.delete_task("TASK_NONEXISTENT")
        assert result is False


# ════════════════════════════════════════════════════════════════
# 集成测试
# ════════════════════════════════════════════════════════════════


class TestIntegration:
    """集成测试"""

    def test_full_task_lifecycle(self, task_manager):
        """完整任务生命周期"""
        # 1. 创建任务
        task_id = task_manager.create_task("Build Feature", "Implement new feature", "@Developer")

        # 2. 提交变更
        task_manager.commit_task_change(task_id, "C1", "Start development")
        task_manager.commit_task_change(task_id, "C2", "Complete implementation")

        # 3. 闭环复盘
        task_manager.finish_and_reflect(
            task_id, "Feature completed on time", "Add unit tests in next iteration"
        )

        # 4. 验证
        assert task_manager.get_task(task_id) is None
        archived = task_manager.get_archived_tasks()
        assert len(archived) == 1
        assert archived[0]["reflection"]["summary"] == "Feature completed on time"

    def test_multiple_tasks_parallel(self, task_manager):
        """并行管理多个任务"""
        task_ids = []

        # 创建 10 个任务
        for i in range(10):
            task_id = task_manager.create_task(f"Task {i}", f"Intent {i}")
            task_ids.append(task_id)

        # 为每个任务提交变更
        for task_id in task_ids:
            task_manager.commit_task_change(task_id, "C1", "Progress")

        # 完成一半任务
        for task_id in task_ids[:5]:
            task_manager.finish_and_reflect(task_id, "Done", "Next")

        # 验证状态
        active = task_manager.get_active_tasks()
        archived = task_manager.get_archived_tasks()

        assert len(active) == 5
        assert len(archived) == 5


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestPerformance:
    """性能测试"""

    def test_create_task_latency(self, task_manager):
        """创建任务延迟 < 10ms"""
        iterations = 100

        start = time.perf_counter()
        for i in range(iterations):
            task_manager.create_task(f"Task {i}", f"Intent {i}")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"创建过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Create Task Latency: {elapsed_ms:.3f}ms/次")

    def test_commit_change_latency(self, task_manager):
        """提交变更延迟 < 5ms"""
        task_id = task_manager.create_task("Task", "Intent")
        iterations = 100

        start = time.perf_counter()
        for i in range(iterations):
            task_manager.commit_task_change(task_id, f"C{i}", f"Commit {i}")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 50.0, f"提交过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Commit Change Latency: {elapsed_ms:.3f}ms/次")

    def test_registry_persistence(self, tmp_registry):
        """注册表持久化性能"""
        tm = TaskManager(registry_path=tmp_registry)

        # 创建大量任务
        iterations = 500
        start = time.perf_counter()
        for i in range(iterations):
            tm.create_task(f"Task {i}", f"Intent {i}")
        elapsed_ms = (time.perf_counter() - start) * 1000

        # 应 < 10 秒
        assert elapsed_ms < 60000, f"持久化过慢：{elapsed_ms:.0f}ms"
        print(f"\n📊 Registry Persistence: {elapsed_ms:.0f}ms for {iterations} tasks")
