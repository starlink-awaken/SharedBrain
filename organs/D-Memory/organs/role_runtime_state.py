"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# RoleRuntimeState ≡ Role_Runtime_State
# 内涵 ≝ {role_id, current_worker, task, status}
# 外延 ≝ {s | s ∈ D-Memory ∧ runtime_state(s, Role)}
# 功能 ⊢ {TrackRuntime, ManageState, EnableFailover}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.1.0
Owner: '@Devil'
Layer: L3
Constraint: "[!!] PERSISTENT_ROLE_STATE"
Summary: 'Role 运行时状态 - 独立存储角色运行时状态，支持故障转移与持久化'
Tags:
- role
- runtime
- state
- failover
Authority: organs/D-Memory/AGENTS.md
---
"""

_log = logging.getLogger(__name__)


@dataclass
class RoleRuntimeState:
    """
    Role 运行时状态 - 独立于 Role 定义

    与 RoleProfile 的区别：
    - RoleProfile: 静态定义（身份、权限、能力）
    - RoleRuntimeState: 动态状态（当前执行位置、任务）

    这样设计确保：
    1. 身份与执行解耦
    2. 支持故障转移
    3. 状态可持久化
    """

    role_id: str
    current_worker: str | None = None
    current_task_id: str | None = None
    session_id: str | None = None
    last_active: datetime = field(default_factory=lambda: datetime.now(UTC))
    binding_strategy: str = "on_demand"  # on_demand / long_term / hybrid
    accumulated_load: float = 0.0
    version: int = 1  # 用于乐观锁

    def to_dict(self) -> dict[str, Any]:
        return {
            "role_id": self.role_id,
            "current_worker": self.current_worker,
            "current_task_id": self.current_task_id,
            "session_id": self.session_id,
            "last_active": self.last_active.isoformat(),
            "binding_strategy": self.binding_strategy,
            "accumulated_load": self.accumulated_load,
            "version": self.version,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RoleRuntimeState:
        last_active = data["last_active"]
        if isinstance(last_active, str):
            if last_active.endswith("Z"):
                last_active = datetime.fromisoformat(last_active.replace("Z", "+00:00"))
            elif "+" in last_active or last_active.count("-") > 2:
                last_active = datetime.fromisoformat(last_active)
            else:
                last_active = datetime.fromisoformat(last_active).replace(tzinfo=UTC)

        return cls(
            role_id=data["role_id"],
            current_worker=data.get("current_worker"),
            current_task_id=data.get("current_task_id"),
            session_id=data.get("session_id"),
            last_active=last_active,
            binding_strategy=data.get("binding_strategy", "on_demand"),
            accumulated_load=data.get("accumulated_load", 0.0),
            version=data.get("version", 1),
        )

    def is_active(self) -> bool:
        """检查是否有活跃的会话"""
        return self.session_id is not None and self.current_worker is not None

    def clear(self):
        """清空运行时状态"""
        self.current_worker = None
        self.current_task_id = None
        self.session_id = None
        self.last_active = datetime.now(UTC)
        self.version += 1


# =============================================================================
# 持久化接口
# =============================================================================


class RoleRuntimeStateStorage(BaseMembrane):
    """Role 运行时状态存储接口"""

    def get(self, role_id: str) -> RoleRuntimeState | None:
        """获取运行时状态"""
        raise NotImplementedError

    def save(self, state: RoleRuntimeState) -> bool:
        """保存运行时状态"""
        raise NotImplementedError

    def delete(self, role_id: str) -> bool:
        """删除运行时状态"""
        raise NotImplementedError

    def get_version(self, role_id: str) -> int:
        """获取版本号（用于乐观锁）"""
        raise NotImplementedError


# =============================================================================
# 内存缓存实现
# =============================================================================


class InMemoryRoleRuntimeStateStorage(RoleRuntimeStateStorage, BaseMembrane):
    """内存版运行时状态存储"""

    def __init__(self):
        super().__init__()
        self._states: dict[str, RoleRuntimeState] = {}

    def get(self, role_id: str) -> RoleRuntimeState | None:
        return self._states.get(role_id)

    def save(self, state: RoleRuntimeState) -> bool:
        self._states[state.role_id] = state
        return True

    def delete(self, role_id: str) -> bool:
        if role_id in self._states:
            del self._states[role_id]
            return True
        return False

    def get_version(self, role_id: str) -> int:
        state = self._states.get(role_id)
        return state.version if state else 0


# =============================================================================
# SQLite 持久化实现
# =============================================================================


class SQLiteRoleRuntimeStateStorage(RoleRuntimeStateStorage, BaseMembrane):
    """基于 SQLite 的角色运行时状态持久化存储"""

    def __init__(self, db_path: str = "organs/D-Memory/data/role_state.db"):
        super().__init__()
        import os

        self.db_path = os.path.abspath(os.path.join(os.environ.get("BOS_ROOT", "."), db_path))
        self._init_db()

    def _init_db(self):
        from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
            PersistenceProvider,
        )

        schema = """
        CREATE TABLE IF NOT EXISTS role_runtime_state (
            role_id TEXT PRIMARY KEY,
            current_worker TEXT,
            current_task_id TEXT,
            session_id TEXT,
            last_active TEXT,
            binding_strategy TEXT,
            accumulated_load REAL,
            version INTEGER
        );
        """
        PersistenceProvider.initialize_db(self.db_path, schema)

    def get(self, role_id: str) -> RoleRuntimeState | None:
        from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
            PersistenceProvider,
        )

        conn = PersistenceProvider.get_connection(self.db_path)
        try:
            row = conn.execute(
                "SELECT * FROM role_runtime_state WHERE role_id = ?", (role_id,)
            ).fetchone()
            if not row:
                return None
            return RoleRuntimeState.from_dict(dict(row))
        finally:
            conn.close()

    def save(self, state: RoleRuntimeState) -> bool:
        from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
            PersistenceProvider,
        )

        conn = PersistenceProvider.get_connection(self.db_path)
        data = state.to_dict()
        try:
            with conn:
                conn.execute(
                    """
                    INSERT INTO role_runtime_state
                    (role_id, current_worker, current_task_id, session_id, last_active, binding_strategy, accumulated_load, version)
                    VALUES (:role_id, :current_worker, :current_task_id, :session_id, :last_active, :binding_strategy, :accumulated_load, :version)
                    ON CONFLICT(role_id) DO UPDATE SET
                        current_worker=excluded.current_worker,
                        current_task_id=excluded.current_task_id,
                        session_id=excluded.session_id,
                        last_active=excluded.last_active,
                        binding_strategy=excluded.binding_strategy,
                        accumulated_load=excluded.accumulated_load,
                        version=excluded.version
                    """,
                    data,
                )
            return True
        finally:
            conn.close()

    def delete(self, role_id: str) -> bool:
        from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
            PersistenceProvider,
        )

        conn = PersistenceProvider.get_connection(self.db_path)
        try:
            with conn:
                res = conn.execute("DELETE FROM role_runtime_state WHERE role_id = ?", (role_id,))
                return res.rowcount > 0
        finally:
            conn.close()

    def get_version(self, role_id: str) -> int:
        state = self.get(role_id)
        return state.version if state else 0


# =============================================================================
# Checkpoint 持久化实现（M2-T3）
# =============================================================================


class RoleCheckpointStorage(BaseMembrane):
    """
    Role 运行时状态快照（Checkpoint）持久化，基于 SQLite。

    表结构：
        role_checkpoints(id TEXT PK, role_id TEXT, state_json TEXT, created_at TEXT)
    """

    def __init__(self, db_path: str | None = None):
        super().__init__()
        import os
        import sqlite3

        if db_path is None:
            root = os.environ.get("BOS_ROOT", ".")
            db_path = os.path.join(root, "organs/D-Memory/data/checkpoints.db")

        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        self._db_path = db_path

        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS role_checkpoints (
                    id TEXT PRIMARY KEY,
                    role_id TEXT NOT NULL,
                    state_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )"""
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_cp_role_id ON role_checkpoints(role_id)")
            conn.commit()

    def save_checkpoint(self, state: RoleRuntimeState) -> str:
        """保存快照，返回 checkpoint_id（UUID）。"""
        import json
        import sqlite3
        import uuid
        from datetime import datetime

        checkpoint_id = str(uuid.uuid4())
        now = datetime.now(UTC).isoformat()

        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                "INSERT INTO role_checkpoints(id, role_id, state_json, created_at) VALUES(?,?,?,?)",
                (checkpoint_id, state.role_id, json.dumps(state.to_dict(), default=str), now),
            )
        return checkpoint_id

    def restore_from_checkpoint(self, checkpoint_id: str) -> RoleRuntimeState | None:
        """从快照 ID 恢复 RoleRuntimeState；找不到返回 None。"""
        import json
        import sqlite3

        with sqlite3.connect(self._db_path) as conn:
            row = conn.execute(
                "SELECT state_json FROM role_checkpoints WHERE id=?", (checkpoint_id,)
            ).fetchone()

        if row is None:
            return None
        return RoleRuntimeState.from_dict(json.loads(row[0]))

    def list_checkpoints(self, role_id: str) -> list[dict]:
        """列出某 role 的所有快照（按 created_at 倒序）。"""
        import sqlite3

        with sqlite3.connect(self._db_path) as conn:
            rows = conn.execute(
                "SELECT id, role_id, created_at FROM role_checkpoints "
                "WHERE role_id=? ORDER BY created_at DESC",
                (role_id,),
            ).fetchall()
        return [{"id": r[0], "role_id": r[1], "created_at": r[2]} for r in rows]

    def delete_checkpoint(self, checkpoint_id: str) -> bool:
        """删除快照；返回是否实际删除。"""
        import sqlite3

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

        with sqlite3.connect(self._db_path) as conn:
            res = conn.execute("DELETE FROM role_checkpoints WHERE id=?", (checkpoint_id,))
        return res.rowcount > 0
