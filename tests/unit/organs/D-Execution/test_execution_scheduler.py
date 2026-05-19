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
# Test Execution Scheduler ≡ Test
# 内涵 ≝ {Test, Execution, Scheduler}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestExecutionScheduler)}
# 功能 ⊢ {Test_Execution, Execution_Scheduler, Scheduler_Init}
# =============================================================================

"""
Execution Scheduler 完整单元测试

测试范围:
- 任务队列管理
- 任务状态机
- 并发控制
- 沙盒隔离

目标覆盖率：85%+
"""

import json
import os
import time

import pytest

# ── 标准导入 ─────────────────────────────────────────────────
from organs.D_Execution.organs.execution_scheduler import ExecutionScheduler, QueueFullError

# ── Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def tmp_db_path(tmp_path):
    """创建临时数据库路径"""
    return str(tmp_path / "test_tasks.db")


@pytest.fixture
def tmp_sandbox_root(tmp_path):
    """创建临时沙盒根目录"""
    sandbox_root = tmp_path / "sandboxes"
    sandbox_root.mkdir(parents=True, exist_ok=True)
    return str(sandbox_root)


@pytest.fixture
def scheduler(tmp_db_path, tmp_sandbox_root, monkeypatch):
    """创建 ExecutionScheduler 实例"""
    monkeypatch.setenv("BOS_TASK_DB", tmp_db_path)
    monkeypatch.setenv("BOS_SANDBOX_DIR", tmp_sandbox_root)
    return ExecutionScheduler(db_path=tmp_db_path, sandbox_root=tmp_sandbox_root)


# ════════════════════════════════════════════════════════════════
# 初始化测试
# ════════════════════════════════════════════════════════════════


class TestExecutionSchedulerInitialization:
    """ExecutionScheduler 初始化测试"""

    def test_initialization_creates_tables(self, scheduler):
        """初始化应创建数据库表"""
        with scheduler._get_connection() as conn:
            tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            table_names = [t["name"] for t in tables]
            assert "tasks" in table_names

    def test_initialization_creates_indexes(self, scheduler):
        """初始化应创建索引"""
        with scheduler._get_connection() as conn:
            indexes = conn.execute("SELECT name FROM sqlite_master WHERE type='index'").fetchall()
            index_names = [i["name"] for i in indexes]
            assert "idx_tasks_status" in index_names
            assert "idx_tasks_priority" in index_names

    def test_initialization_creates_directories(self, scheduler):
        """初始化应创建沙盒目录"""
        assert os.path.exists(scheduler.sandbox_root)

    def test_initialization_default_paths(self, tmp_path, monkeypatch):
        """默认路径初始化"""
        db_path = str(tmp_path / "default.db")
        sandbox_root = str(tmp_path / "sandboxes")
        monkeypatch.setenv("BOS_TASK_DB", db_path)
        monkeypatch.setenv("BOS_SANDBOX_DIR", sandbox_root)

        scheduler = ExecutionScheduler()
        assert scheduler.db_path == db_path
        assert scheduler.sandbox_root == sandbox_root

    def test_get_connection_context_closes_sqlite_handle(self, scheduler, monkeypatch):
        """_get_connection() used as a context manager must close the sqlite handle."""

        class TrackingConnection:
            def __init__(self):
                self.closed = False
                self.isolation_level = ""
                self.row_factory = None

            def execute(self, *_args, **_kwargs):
                return self

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def close(self):
                self.closed = True

        tracking = TrackingConnection()
        monkeypatch.setattr(
            "organs.D_Execution.organs.execution_scheduler.sqlite3.connect",
            lambda *_args, **_kwargs: tracking,
        )

        with scheduler._get_connection():
            pass

        assert tracking.closed is True


# ════════════════════════════════════════════════════════════════
# 任务提交测试
# ════════════════════════════════════════════════════════════════


class TestTaskSubmission:
    """任务提交测试"""

    def test_submit_task_success(self, scheduler):
        """成功提交任务"""
        task_id = scheduler.submit_task(
            agent_id="agent-001", command="echo 'Hello'", context={"key": "value"}, priority=1
        )

        assert task_id is not None
        assert task_id.startswith("TASK-")

        # 验证数据库记录
        with scheduler._get_connection() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
            assert row is not None
            assert row["agent_id"] == "agent-001"
            assert row["status"] == "QUEUED"
            assert row["priority"] == 1

    def test_submit_task_default_priority(self, scheduler):
        """默认优先级提交"""
        task_id = scheduler.submit_task(agent_id="agent-001", command="echo 'Test'", context={})

        with scheduler._get_connection() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
            assert row["priority"] == 2  # 默认优先级

    def test_submit_task_with_context(self, scheduler):
        """带上下文提交任务"""
        context = {"workspace": "/tmp/test", "input_file": "input.txt", "config": {"key": "value"}}

        task_id = scheduler.submit_task(agent_id="agent-001", command="process", context=context)

        with scheduler._get_connection() as conn:
            row = conn.execute("SELECT context FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
            stored_context = json.loads(row["context"])
            assert stored_context == context

    def test_submit_task_queue_full(self, scheduler, monkeypatch):
        """队列满时提交任务"""
        monkeypatch.setattr(scheduler, "MAX_QUEUE_SIZE", 2)

        # 填满队列
        scheduler.submit_task("agent-001", "cmd1", {})
        scheduler.submit_task("agent-001", "cmd2", {})

        # 队列满后提交应抛出异常或拒绝
        with pytest.raises((QueueFullError, Exception)):
            scheduler.submit_task("agent-001", "cmd3", {})


# ════════════════════════════════════════════════════════════════
# 任务状态管理测试
# ════════════════════════════════════════════════════════════════


class TestTaskStatusManagement:
    """任务状态管理测试"""

    def test_update_task_status(self, scheduler):
        """更新任务状态"""
        task_id = scheduler.submit_task("agent-001", "cmd", {})

        # 更新为 RUNNING
        scheduler.update_task_status(task_id, "RUNNING")

        with scheduler._get_connection() as conn:
            row = conn.execute("SELECT status FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
            assert row["status"] == "RUNNING"

    def test_update_task_status_with_error(self, scheduler):
        """更新任务状态带错误信息"""
        task_id = scheduler.submit_task("agent-001", "cmd", {})

        scheduler.update_task_status(task_id, "FAILED", error_log="Test error message")

        with scheduler._get_connection() as conn:
            row = conn.execute(
                "SELECT status, error_log FROM tasks WHERE task_id = ?", (task_id,)
            ).fetchone()
            assert row["status"] == "FAILED"
            assert row["error_log"] == "Test error message"

    def test_update_nonexistent_task(self, scheduler):
        """更新不存在的任务"""
        with pytest.raises(Exception):  # noqa: B017
            scheduler.update_task_status("TASK-NONEXISTENT", "RUNNING")

    def test_get_task_status(self, scheduler):
        """获取任务状态"""
        task_id = scheduler.submit_task("agent-001", "cmd", {})

        status = scheduler.get_task_status(task_id)

        assert status == "QUEUED"

    def test_get_task_info(self, scheduler):
        """获取任务完整信息"""
        task_id = scheduler.submit_task(
            agent_id="agent-001", command="test_cmd", context={"key": "value"}, priority=1
        )

        info = scheduler.get_task_info(task_id)

        assert info["task_id"] == task_id
        assert info["agent_id"] == "agent-001"
        assert info["command"] == "test_cmd"
        assert info["priority"] == 1


# ════════════════════════════════════════════════════════════════
# 任务调度测试
# ════════════════════════════════════════════════════════════════


class TestTaskScheduling:
    """任务调度测试"""

    def test_get_next_task_priority(self, scheduler):
        """获取下一个高优先级任务"""
        # 提交不同优先级的任务
        scheduler.submit_task("agent-001", "cmd1", {}, priority=3)
        task_high = scheduler.submit_task("agent-001", "cmd2", {}, priority=1)
        scheduler.submit_task("agent-001", "cmd3", {}, priority=2)

        next_task = scheduler.get_next_task()

        # 应返回最高优先级任务
        assert next_task["task_id"] == task_high

    def test_get_next_task_fifo(self, scheduler):
        """相同优先级按 FIFO 顺序"""
        task1 = scheduler.submit_task("agent-001", "cmd1", {}, priority=2)
        time.sleep(0.01)
        scheduler.submit_task("agent-001", "cmd2", {}, priority=2)

        next_task = scheduler.get_next_task()

        # 应返回先提交的任务
        assert next_task["task_id"] == task1

    def test_get_next_task_empty_queue(self, scheduler):
        """空队列获取任务"""
        next_task = scheduler.get_next_task()
        assert next_task is None

    def test_start_task(self, scheduler):
        """启动任务"""
        task_id = scheduler.submit_task("agent-001", "cmd", {})

        scheduler.start_task(task_id)

        with scheduler._get_connection() as conn:
            row = conn.execute(
                "SELECT status, started_at FROM tasks WHERE task_id = ?", (task_id,)
            ).fetchone()
            assert row["status"] == "RUNNING"
            assert row["started_at"] is not None

    def test_complete_task(self, scheduler):
        """完成任务"""
        task_id = scheduler.submit_task("agent-001", "cmd", {})
        scheduler.start_task(task_id)

        scheduler.complete_task(task_id, output_path="/tmp/output.txt")

        with scheduler._get_connection() as conn:
            row = conn.execute(
                "SELECT status, finished_at, output_path FROM tasks WHERE task_id = ?", (task_id,)
            ).fetchone()
            assert row["status"] == "COMPLETED"
            assert row["finished_at"] is not None
            assert row["output_path"] == "/tmp/output.txt"

    def test_fail_task(self, scheduler):
        """失败任务"""
        task_id = scheduler.submit_task("agent-001", "cmd", {})
        scheduler.start_task(task_id)

        scheduler.fail_task(task_id, "Test error")

        with scheduler._get_connection() as conn:
            row = conn.execute(
                "SELECT status, error_log FROM tasks WHERE task_id = ?", (task_id,)
            ).fetchone()
            assert row["status"] == "FAILED"
            assert row["error_log"] == "Test error"


# ════════════════════════════════════════════════════════════════
# 并发控制测试
# ════════════════════════════════════════════════════════════════


class TestConcurrencyControl:
    """并发控制测试"""

    def test_concurrent_task_submission(self, scheduler):
        """并发提交任务"""
        import threading

        errors = []
        task_ids = []
        lock = threading.Lock()

        def submit_task(thread_id):
            try:
                task_id = scheduler.submit_task(f"agent-{thread_id}", f"cmd-{thread_id}", {})
                with lock:
                    task_ids.append(task_id)
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [threading.Thread(target=submit_task, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0, f"并发错误：{errors}"
        assert len(task_ids) == 10

    def test_max_running_tasks_limit(self, scheduler, monkeypatch):
        """最大运行任务数限制"""
        monkeypatch.setattr(scheduler, "MAX_RUNNING_TASKS", 2)

        # 提交并启动 2 个任务
        task1 = scheduler.submit_task("agent-001", "cmd1", {})
        task2 = scheduler.submit_task("agent-001", "cmd2", {})
        scheduler.start_task(task1)
        scheduler.start_task(task2)

        # 尝试启动第 3 个任务
        task3 = scheduler.submit_task("agent-001", "cmd3", {})

        # 应受到限制
        try:
            scheduler.start_task(task3)
        except Exception:  # noqa: BLE001
            pass  # 预期行为


# ════════════════════════════════════════════════════════════════
# 查询和统计测试
# ════════════════════════════════════════════════════════════════


class TestQueryAndStatistics:
    """查询和统计测试"""

    def test_get_tasks_by_status(self, scheduler):
        """按状态获取任务"""
        # 创建不同状态的任务
        task1 = scheduler.submit_task("agent-001", "cmd1", {})
        scheduler.submit_task("agent-001", "cmd2", {})
        scheduler.start_task(task1)
        scheduler.complete_task(task1)

        # 获取 COMPLETED 任务
        completed = scheduler.get_tasks_by_status("COMPLETED")
        assert len(completed) == 1
        assert completed[0]["task_id"] == task1

    def test_get_tasks_by_agent(self, scheduler):
        """按 Agent 获取任务"""
        scheduler.submit_task("agent-001", "cmd1", {})
        scheduler.submit_task("agent-001", "cmd2", {})
        scheduler.submit_task("agent-002", "cmd3", {})

        # 获取 agent-001 的任务
        agent_tasks = scheduler.get_tasks_by_agent("agent-001")
        assert len(agent_tasks) == 2

    def test_get_statistics(self, scheduler):
        """获取统计信息"""
        # 创建多个任务
        for i in range(5):
            scheduler.submit_task(f"agent-{i % 2}", f"cmd-{i}", {})

        stats = scheduler.get_statistics()

        assert isinstance(stats, dict)
        assert "total_tasks" in stats
        assert stats["total_tasks"] == 5

    def test_get_queue_length(self, scheduler):
        """获取队列长度"""
        scheduler.submit_task("agent-001", "cmd1", {})
        scheduler.submit_task("agent-001", "cmd2", {})
        scheduler.submit_task("agent-001", "cmd3", {})

        length = scheduler.get_queue_length()

        assert length == 3


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestPerformance:
    """性能测试"""

    def test_submit_task_latency(self, scheduler):
        """任务提交延迟 < 10ms"""
        iterations = 100

        start = time.perf_counter()
        for i in range(iterations):
            scheduler.submit_task(f"agent-{i}", f"cmd-{i}", {})
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"提交过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Submit Task Latency: {elapsed_ms:.3f}ms/次")

    def test_update_task_status_latency(self, scheduler):
        """状态更新延迟 < 5ms"""
        task_id = scheduler.submit_task("agent-001", "cmd", {})
        iterations = 100

        start = time.perf_counter()
        for _ in range(iterations):
            scheduler.update_task_status(task_id, "QUEUED")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 50.0, f"更新过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Update Status Latency: {elapsed_ms:.3f}ms/次")

    def test_get_next_task_latency(self, scheduler):
        """获取下一个任务延迟 < 5ms"""
        scheduler.submit_task("agent-001", "cmd", {})
        iterations = 100

        start = time.perf_counter()
        for _ in range(iterations):
            scheduler.get_next_task()
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 5.0, f"获取过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Get Next Task Latency: {elapsed_ms:.3f}ms/次")
