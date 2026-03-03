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

import json
import os
import sqlite3
import time
from typing import Any

from base_membrane import BaseMembrane


class ResourceLockRegistry(BaseMembrane):
    """资源锁注册表 - 系统的并发冲突控制中心"""

    def __init__(self, db_path: str = None):
        # 默认使用微内核数据目录
        root = os.environ.get("BOS_ROOT", os.getcwd())
        self.db_path = db_path or os.path.join(root, "nucleus/Z-Microkernel/data/resource_locks.db")
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/resource_lock.py")

        # 确保目录存在
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=30)
        conn.execute("PRAGMA busy_timeout=30000")
        conn.isolation_level = None  # Set to None to execute PRAGMA
        try:
            conn.execute("PRAGMA journal_mode=DELETE")
        except sqlite3.OperationalError:
            pass  # Ignore if already in other mode
        conn.isolation_level = ""  # Restore autocommit
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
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

    def acquire(
        self, uri: str, agent_id: str, lease_seconds: int = 300, metadata: dict | None = None
    ) -> bool:
        """
        尝试获取资源的悲观锁。

        Args:
            uri: 资源的 BOS-URI (如 bos://execution/coordinator)
            agent_id: 申请锁的 Agent ID
            lease_seconds: 租约时长（秒），到期自动释放
            metadata: 可选的附加元数据

        Returns:
            是否成功获取锁
        """
        now = time.time()
        expires_at = now + lease_seconds
        meta_json = json.dumps(metadata) if metadata else None

        with self._get_connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                # 检查是否存在未过期的锁
                cursor = conn.execute("SELECT * FROM resource_locks WHERE uri = ?", (uri,))
                row = cursor.fetchone()

                if row:
                    # 如果已存在锁，检查是否已过期
                    if row["expires_at"] > now:
                        # 锁仍有效且未过期
                        if row["agent_id"] == agent_id:
                            # 如果是同一个 agent 申请重入或续约
                            conn.execute(
                                "UPDATE resource_locks SET expires_at = ?, metadata = ? WHERE uri = ?",
                                (expires_at, meta_json, uri),
                            )
                            conn.commit()
                            return True
                        else:
                            # 锁被其他 agent 持有
                            conn.rollback()
                            return False
                    else:
                        # 锁已过期，可以被接管
                        conn.execute(
                            "UPDATE resource_locks SET agent_id = ?, acquired_at = ?, expires_at = ?, metadata = ? WHERE uri = ?",
                            (agent_id, now, expires_at, meta_json, uri),
                        )
                else:
                    # 不存在锁，直接插入
                    conn.execute(
                        "INSERT INTO resource_locks (uri, agent_id, acquired_at, expires_at, metadata) VALUES (?, ?, ?, ?, ?)",
                        (uri, agent_id, now, expires_at, meta_json),
                    )

                conn.commit()
                return True
            except Exception as e:
                conn.rollback()
                print(f"⚠️ [ResourceLock] Acquisition error: {e}")
                return False

    def release(self, uri: str, agent_id: str) -> bool:
        """
        手动释放锁。

        Args:
            uri: 资源 URI
            agent_id: 持有锁的 Agent ID (必须匹配才能释放)

        Returns:
            是否成功释放
        """
        with self._get_connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                cursor = conn.execute("SELECT agent_id FROM resource_locks WHERE uri = ?", (uri,))
                row = cursor.fetchone()

                if not row:
                    conn.rollback()
                    return True  # 锁不存在，视为成功释放

                if row["agent_id"] == agent_id:
                    conn.execute("DELETE FROM resource_locks WHERE uri = ?", (uri,))
                    conn.commit()
                    return True
                else:
                    # 无权释放他人的锁
                    conn.rollback()
                    return False
            except Exception as e:
                conn.rollback()
                print(f"⚠️ [ResourceLock] Release error: {e}")
                return False

    def get_lock(self, uri: str) -> dict[str, Any] | None:
        """获取锁的详细信息"""
        now = time.time()
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT * FROM resource_locks WHERE uri = ?", (uri,))
            row = cursor.fetchone()
            if row and row["expires_at"] > now:
                return dict(row)
        return None

    def validate_internal_state(self) -> bool:
        """自检：数据库是否可连接"""
        try:
            with self._get_connection() as conn:
                conn.execute("SELECT 1 FROM resource_locks LIMIT 1")
            return True
        except Exception:
            return False
