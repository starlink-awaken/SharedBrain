from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""


import importlib
import json
import logging
import os
import sqlite3
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 2.0.0
Owner: '@Sage'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
Layer: L4
---
"""
# 📋 任务管理器 (Task Manager)
# 目的: 管理任务的创建、变更和生命周期，实现任务的物理化追踪
# 存储: SQLite WAL 模式 — 并发安全，替代原有 JSON 文件

_log = logging.getLogger(__name__)


class TaskManager(BaseMembrane):
    """[!!] B-OS 任务载体与生命周期管理器 (Task Carrier)"""

    def __init__(self, root: str = "{{BOS_ROOT}}/") -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/task_manager.py")
        config = importlib.import_module("nucleus.Z_Spore.engine.env_resolver").Config
        self.db_path = os.path.join(root, str(config.resolve("TASK_REGISTRY")))
        self._local = threading.local()
        self._init_registry()

    def _get_conn(self) -> sqlite3.Connection:
        if not hasattr(self._local, "conn") or self._local.conn is None:
            conn = sqlite3.connect(self.db_path, timeout=10.0)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            self._local.conn = conn
        return self._local.conn

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        conn = self._get_conn()
        try:
            yield conn
            conn.commit()
        except (sqlite3.Error, OSError):
            conn.rollback()
            raise

    def _init_registry(self) -> None:
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        is_new = not os.path.exists(self.db_path)
        conn = self._get_conn()
        conn.execute(
            """CREATE TABLE IF NOT EXISTS active_tasks (
                task_id     TEXT PRIMARY KEY,
                name        TEXT NOT NULL,
                intent      TEXT NOT NULL,
                status      TEXT NOT NULL DEFAULT 'IN_PROGRESS',
                assigned_to TEXT NOT NULL DEFAULT '@Prime',
                created_at  REAL NOT NULL,
                commits     TEXT NOT NULL DEFAULT '[]',
                reflection  TEXT
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS archived_tasks (
                task_id      TEXT PRIMARY KEY,
                name         TEXT NOT NULL,
                intent       TEXT NOT NULL,
                status       TEXT NOT NULL,
                assigned_to  TEXT NOT NULL,
                created_at   REAL NOT NULL,
                commits      TEXT NOT NULL,
                reflection   TEXT,
                archived_at  REAL NOT NULL
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS registry_meta (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )"""
        )
        if is_new:
            conn.execute(
                "INSERT OR IGNORE INTO registry_meta (key, value) VALUES ('version', '2.0')"
            )
            conn.commit()
        else:
            self._json_to_sqlite()

    def _json_to_sqlite(self) -> None:
        """一次性迁移: 从遗留 JSON 文件读取并批量写入 SQLite, 然后删除 JSON."""
        json_path = self.db_path + ".json"
        try:
            with open(json_path, encoding="utf-8") as f:
                reg = json.load(f)
        except (OSError, json.JSONDecodeError):
            return
        conn = self._get_conn()
        for task_id, task in reg.get("active_tasks", {}).items():
            conn.execute(
                """INSERT OR REPLACE INTO active_tasks
                   (task_id, name, intent, status, assigned_to, created_at, commits, reflection)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    task_id,
                    task["name"],
                    task["intent"],
                    task.get("status", "IN_PROGRESS"),
                    task.get("assigned_to", "@Prime"),
                    task["created_at"],
                    json.dumps(task.get("commits", [])),
                    json.dumps(task.get("reflection")),
                ),
            )
        for task in reg.get("archived_tasks", []):
            conn.execute(
                """INSERT OR REPLACE INTO archived_tasks
                   (task_id, name, intent, status, assigned_to, created_at, commits, reflection, archived_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    task["task_id"],
                    task["name"],
                    task["intent"],
                    task.get("status", "DONE"),
                    task.get("assigned_to", "@Prime"),
                    task["created_at"],
                    json.dumps(task.get("commits", [])),
                    json.dumps(task.get("reflection")),
                    task.get("archived_at", task["created_at"]),
                ),
            )
        conn.commit()
        try:
            os.remove(json_path)
        except OSError:
            pass

    def create_task(self, task_name: str, intent: str, assigned_to: str = "@Prime") -> str:
        """[!] 物理生成一个新任务"""
        task_id = f"TASK_{int(time.time())}"
        with self._transaction() as conn:
            conn.execute(
                """INSERT INTO active_tasks
                   (task_id, name, intent, status, assigned_to, created_at, commits, reflection)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (task_id, task_name, intent, "IN_PROGRESS", assigned_to, time.time(), "[]", None),
            )
        _log.info("📋 [Task Manager] 任务已创建: %s - %s", task_id, task_name)
        return task_id

    def commit_task_change(self, task_id: str, causality_id: str, description: str) -> bool:
        """[!!] 记录任务的一次重大变更 (对应 Rule-E 的提交要求)"""
        conn = self._get_conn()
        row = conn.execute(
            "SELECT commits FROM active_tasks WHERE task_id = ?", (task_id,)
        ).fetchone()
        if not row:
            return False
        commits = json.loads(row[0])
        commits.append({"causality_id": causality_id, "description": description, "timestamp": time.time()})
        with self._transaction() as conn:
            conn.execute(
                "UPDATE active_tasks SET commits = ? WHERE task_id = ?",
                (json.dumps(commits), task_id),
            )
        _log.info("✅ [Task Manager] 任务 %s 追加 Commit: %s", task_id, description)
        return True

    def finish_and_reflect(self, task_id: str, reflection_summary: str, next_iteration_proposal: str) -> bool:
        """[!!] 闭环任务并强制复盘 (Rule-E)"""
        conn = self._get_conn()
        row = conn.execute(
            "SELECT * FROM active_tasks WHERE task_id = ?", (task_id,)
        ).fetchone()
        if not row:
            return False
        task = dict(row)
        task["status"] = "DONE"
        task["reflection"] = {
            "summary": reflection_summary,
            "proposal": next_iteration_proposal,
            "timestamp": time.time(),
        }
        task["archived_at"] = time.time()
        with self._transaction() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO archived_tasks
                   (task_id, name, intent, status, assigned_to, created_at, commits, reflection, archived_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    task["task_id"],
                    task["name"],
                    task["intent"],
                    task["status"],
                    task["assigned_to"],
                    task["created_at"],
                    task["commits"],
                    json.dumps(task["reflection"]),
                    task["archived_at"],
                ),
            )
            conn.execute("DELETE FROM active_tasks WHERE task_id = ?", (task_id,))
            self._prune_context(conn)

        _log.info("🧠 [Task Manager] 任务 %s 已闭环。", task_id)
        _log.info("   复盘结论: %s", reflection_summary)
        _log.info("   迭代建议: %s", next_iteration_proposal)

        try:
            RE = importlib.import_module("organs.D_Immunity.organs.reflection_engine").RE
            RE.process_reflection(task_id, reflection_summary, next_iteration_proposal)
        except (ImportError, AttributeError):
            _log.debug("[TaskManager] reflection_engine unavailable, skipping reflection")

        return True

    def _prune_context(self, conn: sqlite3.Connection) -> None:
        """[!!] 真实执行上下文裁剪 (Rule-R)"""
        max_archive = 100
        keep_recent = 50
        count_row = conn.execute("SELECT COUNT(*) FROM archived_tasks").fetchone()
        if count_row and count_row[0] > max_archive:
            pruned = count_row[0] - keep_recent
            conn.execute(
                """DELETE FROM archived_tasks WHERE task_id IN
                   (SELECT task_id FROM archived_tasks ORDER BY archived_at ASC LIMIT ?)""",
                (pruned,),
            )
            _log.info(
                "✂️ [Task Manager] 执行上下文裁剪，移除了 %s 个旧任务记录以释放资源。",
                pruned,
            )


try:
    TM = TaskManager()
except (OSError, ValueError, Exception):  # noqa: BLE001
    TM = None
