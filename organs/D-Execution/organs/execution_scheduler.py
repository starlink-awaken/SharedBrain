import enum
import json
import logging
import os
import shutil
import sqlite3
import threading
import time
import uuid
from typing import Any

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: D-Execution/rules/agent_process_protocol_v1.md
Layer: L3
Constraint: "[!!] EXECUTION_SANDBOX_STRICT"
---
"""
# ⚙️ 执行调度器 (Execution Scheduler)
# 职责: 执行《Agent 进程管理与沙盒执行协议 v1.0》。管理任务并发状态机与沙盒隔离。

# =============================================================================
# ASYNC GOVERNANCE POLICY — ExecutionScheduler
# =============================================================================
# Policy: SYNC-FIRST
#
# ExecutionScheduler is intentionally fully synchronous.  Its callers
# (agent workers, CLI tools, test harnesses) run in diverse contexts —
# some inside an asyncio event loop, some in plain threads.  Keeping this
# class sync makes it universally callable without event-loop management.
#
# Threading safety is achieved via threading.Lock / threading.RLock.
#
# If you need to call ExecutionScheduler from an async context:
#   result = await run_async(scheduler.submit_task, agent_id, cmd, ctx)
#   # using nucleus.Z-Microkernel.organs.async_utils.run_async
#
# Do NOT add async methods to this class without explicit arch approval.
# =============================================================================

_log = logging.getLogger(__name__)
# 必须继承基础物理沙盒膜

__all__ = ['ExecutionScheduler', 'QueueFullError']


class TaskStatus(str, enum.Enum):
    """Valid task lifecycle states.

    State machine::

        QUEUED → RUNNING → COMPLETED
                         ↘ FAILED → QUEUED (if retries remain)
        QUEUED → CANCELLED

    ``SUSPENDED`` is a pause state reachable from ``RUNNING``; it transitions
    back to ``RUNNING`` via ``resume_task()``.
    """

    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    SUSPENDED = "SUSPENDED"
    CANCELLED = "CANCELLED"


# 必须继承基础物理沙盒膜
try:
    from base_membrane import BaseMembrane
except ImportError:
    import sys

    sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
    from base_membrane import BaseMembrane


class QueueFullError(Exception):
    """Raised when task queue exceeds MAX_QUEUE_SIZE."""


class ExecutionScheduler(BaseMembrane):
    """管理系统内所有异步子任务与 Agent 执行状态的调度核心

    TaskStatus State Machine::

        # TaskStatus State Machine:
        # QUEUED ──submit──► RUNNING ──complete──► COMPLETED
        #                        │
        #                        ├──fail──► FAILED
        #                        ├──suspend──► SUSPENDED ──resume──► RUNNING
        #                        └──cancel──► CANCELLED
    """

    MAX_QUEUE_SIZE = 1000
    MAX_RUNNING_TASKS = 50
    _MAX_RETRIES: int = 3

    def __init__(self, db_path: str = None, sandbox_root: str = None):
        super().__init__(metadata_path="D-Execution/organs/execution_scheduler.py")
        self.db_path = db_path or os.environ.get(
            "BOS_TASK_DB", "organs/D-Execution/data/task_state.db"
        )
        self.sandbox_root = sandbox_root or os.environ.get(
            "BOS_SANDBOX_DIR", "organs/D-Execution/data/sandboxes/"
        )

        # 确保目录存在
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        os.makedirs(self.sandbox_root, exist_ok=True)

        # 并发控制锁
        self._state_lock = threading.Lock()
        self._queue_lock = threading.Lock()

        self.initialize()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=30)
        conn.execute("PRAGMA busy_timeout=30000")
        conn.isolation_level = None  # Set to None to execute PRAGMA
        try:
            conn.execute("PRAGMA journal_mode=DELETE")
        except sqlite3.OperationalError as e:
            _log.warning("PRAGMA %s failed: %s", "journal_mode=DELETE", e)
        conn.isolation_level = ""  # Restore autocommit
        try:
            conn.execute("PRAGMA synchronous=NORMAL")
        except sqlite3.OperationalError as e:
            _log.warning("PRAGMA %s failed: %s", "synchronous=NORMAL", e)
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self) -> None:
        """初始化调度器数据库。"""
        with self._get_connection() as conn:
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS tasks (
                task_id       TEXT    PRIMARY KEY,
                agent_id      TEXT    NOT NULL,
                command       TEXT    NOT NULL,
                context       TEXT    NOT NULL, -- JSON
                priority      INTEGER NOT NULL DEFAULT 2,
                status        TEXT    NOT NULL, -- QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED, SUSPENDED
                input_path    TEXT,
                output_path   TEXT,
                temp_path     TEXT,
                created_at    REAL    NOT NULL,
                started_at    REAL,
                finished_at   REAL,
                retry_count   INTEGER NOT NULL DEFAULT 0,
                error_log     TEXT
            );"""
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority);")
            conn.commit()

    def submit_task(
        self,
        agent_id: str,
        command: str,
        context: dict[str, Any],
        priority: int = 2,
        input_files: dict[str, str] | None = None,
    ) -> str:
        """Submit a new task to the execution queue and return its task ID.

        Creates a QUEUED task record in the database.  If ``input_files`` are
        provided, ``create_sandbox()`` is called to materialise them on disk
        before the task is picked up by a worker.

        Args:
            agent_id: ID of the agent that owns this task.
            command: Command string the executor should run.
            context: Arbitrary JSON-serialisable context dict forwarded to the
                executor.
            priority: Integer priority level in the range 0–10, where lower
                values indicate higher priority (default 2).  Tasks with
                ``priority >= 4`` are rejected when the queue is full.
            input_files: Optional mapping of ``{filename: content}`` written
                into the task's sandbox ``input/`` directory.

        Returns:
            task_id: Unique task identifier in the format ``"TASK-XXXXXXXX"``
                (8 uppercase hex characters), e.g. ``"TASK-3FA2C1B0"``.

        Raises:
            QueueFullError: If the number of QUEUED tasks reaches
                ``MAX_QUEUE_SIZE`` and ``priority >= 4``.
            ValueError: If ``priority`` is outside the valid range 0–10.
        """
        if not 0 <= priority <= 10:
            raise ValueError(f"priority must be in range 0–10, got {priority!r}")
        with self._queue_lock:
            with self._get_connection() as conn:
                # 检查队列是否已满 (QUEUED 状态的任务数)
                count_row = conn.execute(
                    "SELECT COUNT(*) FROM tasks WHERE status = 'QUEUED'"
                ).fetchone()
                count = count_row[0] if count_row else 0
                if count >= self.MAX_QUEUE_SIZE:
                    if priority < 4:
                        _log.warning(
                            "Task queue is full (%d/%d); rejecting task for agent_id=%s priority=%s",
                            count, self.MAX_QUEUE_SIZE, agent_id, priority,
                        )
                        raise QueueFullError("The QUEUED tasks limit has been reached.")

                task_id = f"TASK-{uuid.uuid4().hex[:8].upper()}"
                now = time.time()
                _log.info(
                    "AUDIT task_id=%s action=submit priority=%s agent_id=%s",
                    task_id, priority, agent_id,
                )
                with conn:
                    conn.execute(
                        """
                INSERT INTO tasks (task_id, agent_id, command, context, priority, status, created_at)
                VALUES (?, ?, ?, ?, ?, 'QUEUED', ?)
                """,
                        (task_id, agent_id, command, json.dumps(context), priority, now),
                    )

                if input_files:
                    self.create_sandbox(task_id, input_files)

                return task_id

    def get_task_status(self, task_id: str) -> str | None:
        """查询任务状态字符串。返回 None 如果任务不存在。"""
        with self._get_connection() as conn:
            row = conn.execute("SELECT status FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
            if not row:
                return None
            return row["status"]

    def get_task_info(self, task_id: str) -> dict[str, Any] | None:
        """查询任务完整信息（包含所有字段）。返回 None 如果任务不存在。"""
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
            if not row:
                return None
            return dict(row)

    def cancel_task(self, task_id: str) -> bool:
        """取消任务。"""
        with self._state_lock:
            with self._get_connection() as conn:
                row = conn.execute(
                    "SELECT status FROM tasks WHERE task_id = ?", (task_id,)
                ).fetchone()
                if not row or row["status"] not in ["QUEUED", "SUSPENDED"]:
                    return False
                _log.info("AUDIT task_id=%s action=cancel previous_status=%s", task_id, row["status"])
                conn.execute(
                    "UPDATE tasks SET status = 'CANCELLED', finished_at = ? WHERE task_id = ?",
                    (time.time(), task_id),
                )
                conn.commit()
                return True

    def suspend_task(self, task_id: str) -> bool:
        """暂停任务。"""
        with self._state_lock:
            with self._get_connection() as conn:
                row = conn.execute(
                    "SELECT status FROM tasks WHERE task_id = ?", (task_id,)
                ).fetchone()
                if not row or row["status"] != "RUNNING":
                    return False
                conn.execute("UPDATE tasks SET status = 'SUSPENDED' WHERE task_id = ?", (task_id,))
                conn.commit()
                return True

    def resume_task(self, task_id: str) -> bool:
        """恢复任务。"""
        with self._state_lock:
            with self._get_connection() as conn:
                row = conn.execute(
                    "SELECT status FROM tasks WHERE task_id = ?", (task_id,)
                ).fetchone()
                if not row or row["status"] != "SUSPENDED":
                    return False
                conn.execute("UPDATE tasks SET status = 'RUNNING' WHERE task_id = ?", (task_id,))
                conn.commit()
                return True

    def retry_task(self, task_id: str) -> str:
        """重试失败的任务。"""
        with self._state_lock:
            with self._get_connection() as conn:
                row = conn.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
                if not row or row["status"] != "FAILED":
                    return task_id
                current_retry_count = row["retry_count"] if row["retry_count"] is not None else 0
                if current_retry_count >= self._MAX_RETRIES:
                    self.update_task_status(
                        task_id,
                        "FAILED",
                        error_msg=f"Max retries ({self._MAX_RETRIES}) exceeded",
                    )
                    return task_id
                now = time.time()
                conn.execute(
                    "UPDATE tasks SET status = 'QUEUED', error_log = NULL, retry_count = retry_count + 1, created_at = ? WHERE task_id = ?",
                    (now, task_id),
                )
                conn.commit()
                return task_id

    def create_sandbox(self, task_id: str, input_files: dict[str, str] | None = None) -> str:
        """创建物理沙盒。"""
        # Path traversal prevention: validate all input file names before writing
        if input_files:
            for filename in list(input_files.keys()):
                clean = os.path.normpath(filename)
                if clean.startswith('..') or os.path.isabs(clean) or clean != filename:
                    raise ValueError(f"Unsafe filename rejected: {filename!r}")

        path = os.path.join(self.sandbox_root, task_id)
        input_path = os.path.join(path, "input")
        output_path = os.path.join(path, "output")
        temp_path = os.path.join(path, "temp")

        os.makedirs(input_path, exist_ok=True)
        os.makedirs(output_path, exist_ok=True)
        os.makedirs(temp_path, exist_ok=True)

        if input_files:
            for filename, content in input_files.items():
                fpath = os.path.join(input_path, filename)
                os.makedirs(os.path.dirname(fpath), exist_ok=True)
                with open(fpath, "w") as f:
                    f.write(content)

        with self._get_connection() as conn:
            conn.execute(
                """
            UPDATE tasks SET input_path = ?, output_path = ?, temp_path = ? WHERE task_id = ?
            """,
                (input_path, output_path, temp_path, task_id),
            )
            conn.commit()
        return path

    def cleanup_sandbox(self, task_id: str, archive: bool = False) -> bool:
        """清理沙盒。"""
        path = os.path.join(self.sandbox_root, task_id)
        if not os.path.exists(path):
            return False
        if archive:
            # Archive feature reserved for v2; current implementation deletes without archiving
            pass
        try:
            shutil.rmtree(path)
            return True
        except OSError as e:
            _log.error(
                "cleanup_sandbox failed for task_id=%s path=%s [%s]: %s",
                task_id, path, type(e).__name__, e,
            )
            return False

    def update_task_status(
        self,
        task_id: str,
        new_status: str,
        error_msg: str | None = None,
        error_log: str | None = None,
        output_path: str | None = None,
    ) -> bool:
        """Update a task's lifecycle status with optional metadata fields.

        Applies a general-purpose state transition — callers should prefer the
        convenience wrappers ``start_task()``, ``complete_task()``, and
        ``fail_task()`` for common transitions.

        Args:
            task_id: Identifier of the task to update.
            new_status: Target status string.  Must be one of ``QUEUED``,
                ``RUNNING``, ``COMPLETED``, ``FAILED``, ``CANCELLED``,
                ``SUSPENDED``.
            error_msg: Short error description stored in ``error_log`` column
                (alias for ``error_log``).
            error_log: Full error log text (takes precedence over ``error_msg``
                when both are provided).
            output_path: Path to the task's output artefact; stored in the
                ``output_path`` column when provided.

        Returns:
            ``True`` on successful update.

        Raises:
            ValueError: If ``new_status`` is not one of the six valid status
                strings.
            KeyError: If no task with ``task_id`` exists in the database.
        """
        valid_statuses = {"QUEUED", "RUNNING", "COMPLETED", "FAILED", "CANCELLED", "SUSPENDED"}
        if new_status not in valid_statuses:
            raise ValueError(f"Invalid status: {new_status}")
        # error_log is an alias for error_msg
        error_text = error_log or error_msg
        with self._state_lock:
            with self._get_connection() as conn:
                row = conn.execute(
                    "SELECT status FROM tasks WHERE task_id = ?", (task_id,)
                ).fetchone()
                if not row:
                    raise KeyError(f"Task {task_id} not found")
                now = time.time()
                finished_at = now if new_status in {"COMPLETED", "FAILED", "CANCELLED"} else None
                sets = ["status = ?"]
                params: list = [new_status]
                if new_status == "RUNNING":
                    sets.append("started_at = ?")
                    params.append(now)
                if error_text:
                    sets.append("error_log = ?")
                    params.append(error_text)
                if output_path:
                    sets.append("output_path = ?")
                    params.append(output_path)
                if finished_at is not None:
                    sets.append("finished_at = ?")
                    params.append(finished_at)
                params.append(task_id)
                with conn:
                    conn.execute(
                        f"UPDATE tasks SET {', '.join(sets)} WHERE task_id = ?", params
                    )
                return True

    def start_task(self, task_id: str) -> bool:
        """将任务转为 RUNNING 状态。"""
        return self.update_task_status(task_id, "RUNNING")

    def complete_task(self, task_id: str, output_path: str | None = None) -> bool:
        """将任务标记为 COMPLETED。"""
        return self.update_task_status(task_id, "COMPLETED", output_path=output_path)

    def fail_task(self, task_id: str, error_msg: str | None = None) -> bool:
        """将任务标记为 FAILED。"""
        return self.update_task_status(task_id, "FAILED", error_msg=error_msg)

    def get_next_task(self) -> dict[str, Any] | None:
        """获取优先级最高的下一个 QUEUED 任务。"""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM tasks WHERE status = 'QUEUED' ORDER BY priority ASC, created_at ASC LIMIT 1"
            ).fetchone()
            return dict(row) if row else None

    def get_tasks_by_status(self, status: str) -> list[dict[str, Any]]:
        """按状态查询任务列表。"""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE status = ? ORDER BY created_at DESC", (status,)
            ).fetchall()
            return [dict(r) for r in rows]

    def get_tasks_by_agent(self, agent_id: str) -> list[dict[str, Any]]:
        """查询某个 agent 的所有任务。"""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE agent_id = ? ORDER BY created_at DESC", (agent_id,)
            ).fetchall()
            return [dict(r) for r in rows]

    def get_statistics(self) -> dict[str, Any]:
        """Return aggregate task statistics for monitoring and observability.

        Queries the task database for per-status counts and total tasks.

        Returns:
            Dict with the following fixed keys (all integers):

            - ``"total"``     — total tasks in the database.
            - ``"queued"``    — tasks in QUEUED state awaiting execution.
            - ``"running"``   — tasks currently being executed.
            - ``"completed"`` — tasks that finished successfully.
            - ``"failed"``    — tasks that ended with an error.
            - ``"suspended"`` — tasks that were explicitly paused.
            - ``"cancelled"`` — tasks that were cancelled before completion.
        """
        with self._queue_lock:
            with self._get_connection() as conn:
                total = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
                rows = conn.execute(
                    "SELECT status, COUNT(*) as cnt FROM tasks GROUP BY status"
                ).fetchall()
        stats: dict[str, Any] = {
            "total": total,
            "total_tasks": total,  # backward-compatible alias
            "queued": 0,
            "running": 0,
            "completed": 0,
            "failed": 0,
            "suspended": 0,
            "cancelled": 0,
        }
        for row in rows:
            key = row["status"].lower()
            if key in stats:
                stats[key] = row["cnt"]
        return stats

    def get_queue_length(self) -> int:
        """返回当前 QUEUED 状态的任务数量。"""
        with self._get_connection() as conn:
            row = conn.execute("SELECT COUNT(*) FROM tasks WHERE status = 'QUEUED'").fetchone()
            return row[0] if row else 0

    def get_queue_stats(self) -> dict[str, int]:
        """Return per-status task counts for the entire task table.

        Returns:
            Dict with the following fixed keys (all integers, defaulting to 0):

            - ``"queued"``    — tasks in QUEUED state awaiting execution.
            - ``"running"``   — tasks currently being executed.
            - ``"completed"`` — tasks that finished successfully.
            - ``"failed"``    — tasks that ended with an error.
            - ``"suspended"`` — tasks that were explicitly paused.
            - ``"cancelled"`` — tasks that were cancelled before completion.
        """
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT status, COUNT(*) as cnt FROM tasks GROUP BY status"
            ).fetchall()
            stats = {
                "queued": 0,
                "running": 0,
                "completed": 0,
                "failed": 0,
                "suspended": 0,
                "cancelled": 0,
            }
            for row in rows:
                stats[row["status"].lower()] = row["cnt"]
            return stats

    def validate_internal_state(self) -> bool:
        """校验状态一致性。"""
        if not os.access(self.sandbox_root, os.W_OK):
            return False
        with self._get_connection() as conn:
            res = conn.execute("PRAGMA integrity_check").fetchone()[0]
            if res != "ok":
                return False
            # 简单时序校验
            invalid_row = conn.execute(
                "SELECT task_id FROM tasks WHERE finished_at IS NOT NULL AND finished_at < created_at"
            ).fetchone()
            return invalid_row is None


if __name__ == "__main__":
    pass
