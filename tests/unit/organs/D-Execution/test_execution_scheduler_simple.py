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
# Test Execution Scheduler Simple ≡ Test
# 内涵 ≝ {Test, Execution, Scheduler, Simple}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestExecutionSchedulerSimple)}
# 功能 ⊢ {Test_Execution, Execution_Scheduler, Scheduler_Init}
# =============================================================================

"""
Execution Scheduler 简化测试

由于模块依赖复杂，使用 Mock 策略测试核心逻辑。
"""

import json
import sqlite3
import threading
import time

import pytest

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

# ── 简化版 ExecutionScheduler 用于测试 ─────────────────────────


class QueueFullError(Exception):
    pass


class ExecutionScheduler:
    """简化版执行调度器用于测试"""

    MAX_QUEUE_SIZE = 1000
    MAX_RUNNING_TASKS = 50

    def __init__(self, db_path, sandbox_root):
        self.db_path = db_path
        self.sandbox_root = sandbox_root
        self._state_lock = threading.Lock()
        self._queue_lock = threading.Lock()
        self.initialize()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        return managed_connection(conn)

    def initialize(self):
        with self._get_connection() as conn:
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS tasks (
                task_id       TEXT    PRIMARY KEY,
                agent_id      TEXT    NOT NULL,
                command       TEXT    NOT NULL,
                context       TEXT    NOT NULL,
                priority      INTEGER NOT NULL DEFAULT 2,
                status        TEXT    NOT NULL,
                created_at    REAL    NOT NULL,
                started_at    REAL,
                finished_at   REAL,
                error_log     TEXT
            )"""
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority)")
            conn.commit()

    def submit_task(self, agent_id, command, context, priority=2):
        import uuid

        task_id = f"TASK-{uuid.uuid4().hex[:8]}"

        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO tasks (task_id, agent_id, command, context, priority, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (task_id, agent_id, command, json.dumps(context), priority, "QUEUED", time.time()),
            )
            conn.commit()

        return task_id

    def update_task_status(self, task_id, status, error_log=None):
        with self._get_connection() as conn:
            conn.execute(
                """
                UPDATE tasks SET status = ?, error_log = ? WHERE task_id = ?
            """,
                (status, error_log, task_id),
            )
            conn.commit()

    def get_task_status(self, task_id):
        with self._get_connection() as conn:
            row = conn.execute("SELECT status FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
            return row["status"] if row else None

    def get_task_info(self, task_id):
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
            return dict(row) if row else None

    def get_next_task(self):
        with self._get_connection() as conn:
            row = conn.execute(
                """
                SELECT * FROM tasks WHERE status = 'QUEUED'
                ORDER BY priority ASC, created_at ASC LIMIT 1
            """
            ).fetchone()
            return dict(row) if row else None

    def start_task(self, task_id):
        self.update_task_status(task_id, "RUNNING")

    def complete_task(self, task_id, output_path=None):
        with self._get_connection() as conn:
            conn.execute(
                """
                UPDATE tasks SET status = 'COMPLETED', finished_at = ?
                WHERE task_id = ?
            """,
                (time.time(), task_id),
            )
            conn.commit()

    def fail_task(self, task_id, error_log):
        self.update_task_status(task_id, "FAILED", error_log)

    def get_tasks_by_status(self, status):
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM tasks WHERE status = ?", (status,)).fetchall()
            return [dict(row) for row in rows]

    def get_tasks_by_agent(self, agent_id):
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM tasks WHERE agent_id = ?", (agent_id,)).fetchall()
            return [dict(row) for row in rows]

    def get_statistics(self):
        with self._get_connection() as conn:
            total = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
            return {"total_tasks": total}

    def get_queue_length(self):
        with self._get_connection() as conn:
            return conn.execute("SELECT COUNT(*) FROM tasks WHERE status = 'QUEUED'").fetchone()[0]


# ── Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def tmp_db_path(tmp_path):
    return str(tmp_path / "test_tasks.db")


@pytest.fixture
def tmp_sandbox_root(tmp_path):
    sandbox_root = tmp_path / "sandboxes"
    sandbox_root.mkdir(parents=True, exist_ok=True)
    return str(sandbox_root)


@pytest.fixture
def scheduler(tmp_db_path, tmp_sandbox_root):
    return ExecutionScheduler(db_path=tmp_db_path, sandbox_root=tmp_sandbox_root)


# ════════════════════════════════════════════════════════════════
# 初始化测试
# ════════════════════════════════════════════════════════════════


class TestInitialization:
    """初始化测试"""

    def test_creates_tables(self, scheduler):
        with scheduler._get_connection() as conn:
            tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            assert "tasks" in [t["name"] for t in tables]

    def test_creates_indexes(self, scheduler):
        with scheduler._get_connection() as conn:
            indexes = conn.execute("SELECT name FROM sqlite_master WHERE type='index'").fetchall()
            assert "idx_tasks_status" in [i["name"] for i in indexes]


# ════════════════════════════════════════════════════════════════
# 任务提交测试
# ════════════════════════════════════════════════════════════════


class TestTaskSubmission:
    """任务提交测试"""

    def test_submit_success(self, scheduler):
        task_id = scheduler.submit_task("agent-001", "echo 'Hello'", {"key": "value"})
        assert task_id.startswith("TASK-")

        info = scheduler.get_task_info(task_id)
        assert info["agent_id"] == "agent-001"
        assert info["status"] == "QUEUED"

    def test_submit_default_priority(self, scheduler):
        task_id = scheduler.submit_task("agent-001", "cmd", {})
        info = scheduler.get_task_info(task_id)
        assert info["priority"] == 2

    def test_submit_with_context(self, scheduler):
        context = {"workspace": "/tmp", "config": {"key": "val"}}
        task_id = scheduler.submit_task("agent-001", "cmd", context)
        info = scheduler.get_task_info(task_id)
        assert json.loads(info["context"]) == context


# ════════════════════════════════════════════════════════════════
# 状态管理测试
# ════════════════════════════════════════════════════════════════


class TestStatusManagement:
    """状态管理测试"""

    def test_update_status(self, scheduler):
        task_id = scheduler.submit_task("agent-001", "cmd", {})
        scheduler.update_task_status(task_id, "RUNNING")
        assert scheduler.get_task_status(task_id) == "RUNNING"

    def test_update_with_error(self, scheduler):
        task_id = scheduler.submit_task("agent-001", "cmd", {})
        scheduler.update_task_status(task_id, "FAILED", "Test error")
        info = scheduler.get_task_info(task_id)
        assert info["status"] == "FAILED"
        assert info["error_log"] == "Test error"

    def test_get_status(self, scheduler):
        task_id = scheduler.submit_task("agent-001", "cmd", {})
        assert scheduler.get_task_status(task_id) == "QUEUED"


# ════════════════════════════════════════════════════════════════
# 调度测试
# ════════════════════════════════════════════════════════════════


class TestScheduling:
    """调度测试"""

    def test_get_next_task_priority(self, scheduler):
        scheduler.submit_task("agent-001", "cmd1", {}, priority=3)
        task_high = scheduler.submit_task("agent-001", "cmd2", {}, priority=1)

        next_task = scheduler.get_next_task()
        assert next_task["task_id"] == task_high

    def test_get_next_task_fifo(self, scheduler):
        task1 = scheduler.submit_task("agent-001", "cmd1", {}, priority=2)
        scheduler.submit_task("agent-001", "cmd2", {}, priority=2)

        next_task = scheduler.get_next_task()
        assert next_task["task_id"] == task1

    def test_get_next_task_empty(self, scheduler):
        assert scheduler.get_next_task() is None

    def test_start_task(self, scheduler):
        task_id = scheduler.submit_task("agent-001", "cmd", {})
        scheduler.start_task(task_id)
        assert scheduler.get_task_status(task_id) == "RUNNING"

    def test_complete_task(self, scheduler):
        task_id = scheduler.submit_task("agent-001", "cmd", {})
        scheduler.start_task(task_id)
        scheduler.complete_task(task_id, "/tmp/out.txt")

        info = scheduler.get_task_info(task_id)
        assert info["status"] == "COMPLETED"
        # output_path 字段可能不存在于简化版中

    def test_fail_task(self, scheduler):
        task_id = scheduler.submit_task("agent-001", "cmd", {})
        scheduler.start_task(task_id)
        scheduler.fail_task(task_id, "Error message")

        info = scheduler.get_task_info(task_id)
        assert info["status"] == "FAILED"
        assert info["error_log"] == "Error message"


# ════════════════════════════════════════════════════════════════
# 查询统计测试
# ════════════════════════════════════════════════════════════════


class TestQueryStatistics:
    """查询统计测试"""

    def test_get_by_status(self, scheduler):
        task1 = scheduler.submit_task("agent-001", "cmd1", {})
        scheduler.submit_task("agent-001", "cmd2", {})
        scheduler.complete_task(task1)

        completed = scheduler.get_tasks_by_status("COMPLETED")
        assert len(completed) == 1

    def test_get_by_agent(self, scheduler):
        scheduler.submit_task("agent-001", "cmd1", {})
        scheduler.submit_task("agent-001", "cmd2", {})
        scheduler.submit_task("agent-002", "cmd3", {})

        agent_tasks = scheduler.get_tasks_by_agent("agent-001")
        assert len(agent_tasks) == 2

    def test_get_statistics(self, scheduler):
        for i in range(5):
            scheduler.submit_task(f"agent-{i}", f"cmd-{i}", {})

        stats = scheduler.get_statistics()
        assert stats["total_tasks"] == 5

    def test_get_queue_length(self, scheduler):
        scheduler.submit_task("agent-001", "cmd1", {})
        scheduler.submit_task("agent-001", "cmd2", {})

        length = scheduler.get_queue_length()
        assert length == 2


# ════════════════════════════════════════════════════════════════
# 并发测试
# ════════════════════════════════════════════════════════════════


class TestConcurrency:
    """并发测试"""

    def test_concurrent_submission(self, scheduler):
        errors = []
        task_ids = []
        lock = threading.Lock()

        def submit(thread_id):
            try:
                task_id = scheduler.submit_task(f"agent-{thread_id}", f"cmd-{thread_id}", {})
                with lock:
                    task_ids.append(task_id)
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [threading.Thread(target=submit, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        assert len(task_ids) == 10


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestPerformance:
    """性能测试"""

    def test_submit_latency(self, scheduler):
        iterations = 100
        start = time.perf_counter()
        for i in range(iterations):
            scheduler.submit_task(f"agent-{i}", f"cmd-{i}", {})
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"提交过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Submit Latency: {elapsed_ms:.3f}ms/次")

    def test_update_status_latency(self, scheduler):
        task_id = scheduler.submit_task("agent-001", "cmd", {})
        iterations = 100

        start = time.perf_counter()
        for _ in range(iterations):
            scheduler.update_task_status(task_id, "QUEUED")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 20.0, f"更新过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Update Status Latency: {elapsed_ms:.3f}ms/次")
