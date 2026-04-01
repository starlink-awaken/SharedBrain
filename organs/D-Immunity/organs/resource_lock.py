from __future__ import annotations

import asyncio
import json
import logging
import os
import sqlite3
import time
from contextlib import AbstractContextManager
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

"""
---
Type: Organ
Status: ALPHA
Version: 1.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] PESSIMISTIC_SEMANTIC_LOCK"
Summary: '资源锁注册表 (ResourceLockRegistry)：负责管理基于 BOS-URI 的语义锁，确保并发修改的一致性。'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Resource Lock ≡ Module
# 内涵 ≝ {Resource, Lock}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, ResourceLock)}
# 功能 ⊢ {Resource_Lock, Init_Resource, Validate_Lock}
# =============================================================================


_log = logging.getLogger(__name__)


class ResourceLockRegistry(BaseMembrane):
    """资源锁注册表 - 系统的并发冲突控制中心 (Async 增强版)"""

    def __init__(self, db_path: str | None = None) -> None:
        root = os.environ.get("BOS_ROOT", os.getcwd())
        self.db_path = db_path or os.path.join(
            root, str(ProjectPaths.get_core_db_path("resource_locks.db"))
        )
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/resource_lock.py")

        # 内存级协程锁 (Fast Path)
        self._memory_locks: dict[str, asyncio.Lock] = {}
        self._registry_lock = asyncio.Lock()

        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_connection(self) -> AbstractContextManager[sqlite3.Connection]:
        # 性能调优：使用 PersistenceProvider 推荐的 PRAGMA
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.row_factory = sqlite3.Row
        return managed_connection(conn)

    async def _get_uri_lock(self, uri: str) -> asyncio.Lock:
        """获取特定 URI 的内存锁"""
        async with self._registry_lock:
            if uri not in self._memory_locks:
                self._memory_locks[uri] = asyncio.Lock()
            return self._memory_locks[uri]

    def _init_db(self) -> None:
        """初始化锁表"""
        with self._get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS resource_locks (
                    uri TEXT PRIMARY KEY,
                    agent_id TEXT NOT NULL,
                    acquired_at REAL NOT NULL,
                    expires_at REAL NOT NULL,
                    metadata TEXT
                )
            """
            )
            conn.commit()

    async def acquire(
        self, uri: str, agent_id: str, lease_seconds: int = 300, metadata: dict | None = None
    ) -> bool:
        """
        (Async) 尝试获取资源的悲观锁。
        """
        # 1. 先通过内存锁
        mem_lock = await self._get_uri_lock(uri)

        # 2. 持久化层检查
        now = time.time()
        expires_at = now + lease_seconds
        meta_json = json.dumps(metadata) if metadata else None

        async with mem_lock:
            with self._get_connection() as conn:
                try:
                    cursor = conn.execute("SELECT * FROM resource_locks WHERE uri = ?", (uri,))
                    row = cursor.fetchone()

                    if row:
                        if row["expires_at"] > now:
                            if row["agent_id"] == agent_id:
                                conn.execute(
                                    "UPDATE resource_locks SET expires_at = ?, metadata = ? WHERE uri = ?",
                                    (expires_at, meta_json, uri),
                                )
                                conn.commit()
                                return True
                            else:
                                return False  # 锁已被占用
                        else:
                            # 锁已过期
                            conn.execute(
                                "UPDATE resource_locks SET agent_id = ?, acquired_at = ?, expires_at = ?, metadata = ? WHERE uri = ?",
                                (agent_id, now, expires_at, meta_json, uri),
                            )
                    else:
                        conn.execute(
                            "INSERT INTO resource_locks (uri, agent_id, acquired_at, expires_at, metadata) VALUES (?, ?, ?, ?, ?)",
                            (uri, agent_id, now, expires_at, meta_json),
                        )

                    conn.commit()
                    return True
                except sqlite3.Error as e:
                    _log.warning("ResourceLock acquisition error for %s: %s", uri, e)
                    return False

    async def release(self, uri: str, agent_id: str) -> bool:
        """
        (Async) 手动释放锁。
        """
        mem_lock = await self._get_uri_lock(uri)
        async with mem_lock:
            with self._get_connection() as conn:
                try:
                    cursor = conn.execute(
                        "SELECT agent_id FROM resource_locks WHERE uri = ?", (uri,)
                    )
                    row = cursor.fetchone()

                    if not row:
                        return True

                    if row["agent_id"] == agent_id:
                        conn.execute("DELETE FROM resource_locks WHERE uri = ?", (uri,))
                        conn.commit()
                        return True
                    return False
                except sqlite3.Error as e:
                    _log.warning("ResourceLock release error for %s: %s", uri, e)
                    return False

    def get_lock(self, uri: str) -> dict[str, Any] | None:
        """获取锁的详细信息 (同步，用于探测)"""
        now = time.time()
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("SELECT * FROM resource_locks WHERE uri = ?", (uri,))
                row = cursor.fetchone()
                if row and row["expires_at"] > now:
                    return dict(row)
        except sqlite3.Error as e:
            _log.debug("ResourceLock get_lock failed for %s: %s", uri, e)
        return None

    def validate_internal_state(self) -> bool:
        """自检：数据库是否可连接"""
        try:
            with self._get_connection() as conn:
                conn.execute("SELECT 1 FROM resource_locks LIMIT 1")
            return True
        except sqlite3.Error:
            return False
