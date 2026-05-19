from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TypedDict

from organs.D_Memory.organs.storage_dal import SQLiteRelationalProvider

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


class RoleRuntimeStatePayload(TypedDict):
    role_id: str
    current_worker: str | None
    current_task_id: str | None
    session_id: str | None
    last_active: str
    binding_strategy: str
    accumulated_load: float
    version: int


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

    def to_dict(self) -> RoleRuntimeStatePayload:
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
    def from_dict(cls, data: Mapping[str, object]) -> RoleRuntimeState:
        role_id_raw = data.get("role_id")
        if not isinstance(role_id_raw, str):
            raise TypeError("role_id must be a string")

        last_active_raw = data.get("last_active")
        if isinstance(last_active_raw, str):
            if last_active_raw.endswith("Z"):
                last_active = datetime.fromisoformat(last_active_raw.replace("Z", "+00:00"))
            elif "+" in last_active_raw or last_active_raw.count("-") > 2:
                last_active = datetime.fromisoformat(last_active_raw)
            else:
                last_active = datetime.fromisoformat(last_active_raw).replace(tzinfo=UTC)
        elif isinstance(last_active_raw, datetime):
            last_active = last_active_raw
        else:
            raise TypeError("last_active must be an ISO timestamp string or datetime")

        current_worker_raw = data.get("current_worker")
        current_task_id_raw = data.get("current_task_id")
        session_id_raw = data.get("session_id")
        binding_strategy_raw = data.get("binding_strategy", "on_demand")
        accumulated_load_raw = data.get("accumulated_load", 0.0)
        version_raw = data.get("version", 1)

        if current_worker_raw is not None and not isinstance(current_worker_raw, str):
            raise TypeError("current_worker must be a string or None")
        if current_task_id_raw is not None and not isinstance(current_task_id_raw, str):
            raise TypeError("current_task_id must be a string or None")
        if session_id_raw is not None and not isinstance(session_id_raw, str):
            raise TypeError("session_id must be a string or None")
        if not isinstance(binding_strategy_raw, str):
            raise TypeError("binding_strategy must be a string")
        if not isinstance(accumulated_load_raw, int | float):
            raise TypeError("accumulated_load must be numeric")
        if not isinstance(version_raw, int):
            raise TypeError("version must be an int")

        return cls(
            role_id=role_id_raw,
            current_worker=current_worker_raw,
            current_task_id=current_task_id_raw,
            session_id=session_id_raw,
            last_active=last_active,
            binding_strategy=binding_strategy_raw,
            accumulated_load=float(accumulated_load_raw),
            version=version_raw,
        )

    def is_active(self) -> bool:
        """检查是否有活跃的会话"""
        return self.session_id is not None and self.current_worker is not None

    def clear(self) -> None:
        """清空运行时状态"""
        self.current_worker = None
        self.current_task_id = None
        self.session_id = None
        self.last_active = datetime.now(UTC)
        self.version += 1


# =============================================================================
# 持久化接口
# =============================================================================


class RoleRuntimeStateStorage(ABC):
    """Role 运行时状态存储接口"""

    @abstractmethod
    def get(self, role_id: str) -> RoleRuntimeState | None:
        """获取运行时状态"""
        pass

    @abstractmethod
    def save(self, state: RoleRuntimeState) -> bool:
        """保存运行时状态"""
        pass

    @abstractmethod
    def delete(self, role_id: str) -> bool:
        """删除运行时状态"""
        pass

    @abstractmethod
    def get_version(self, role_id: str) -> int:
        """获取版本号（用于乐观锁）"""
        pass


# =============================================================================
# 内存缓存实现
# =============================================================================


class InMemoryRoleRuntimeStateStorage(RoleRuntimeStateStorage):
    """内存版运行时状态存储"""

    def __init__(self) -> None:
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


class SQLiteRoleRuntimeStateStorage(RoleRuntimeStateStorage):
    """基于 SQLite 的角色运行时状态持久化存储"""

    def __init__(self, db_path: str = "data/db/organs/memory/role_state.db") -> None:
        import os

        self.db_path = os.path.abspath(os.path.join(os.environ.get("BOS_ROOT", "."), db_path))
        self._init_db()

    def _init_db(self) -> None:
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


class RoleCheckpointStorage:
    """
    Role 运行时状态快照（Checkpoint）持久化，基于 SQLite。

    表结构：
        role_checkpoints(id TEXT PK, role_id TEXT, state_json TEXT, created_at TEXT)
    """

    def __init__(self, db_path: str | None = None) -> None:
        import os

        if db_path is None:
            root = os.environ.get("BOS_ROOT", ".")
            db_path = os.path.join(root, "data/db/organs/memory/checkpoints.db")

        self._db_path = db_path
        self._provider = SQLiteRelationalProvider(db_path)

        self._provider.execute(
            """CREATE TABLE IF NOT EXISTS role_checkpoints (
                id TEXT PRIMARY KEY,
                role_id TEXT NOT NULL,
                state_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )
        self._provider.execute(
            "CREATE INDEX IF NOT EXISTS idx_cp_role_id ON role_checkpoints(role_id)"
        )

    def save_checkpoint(self, state: RoleRuntimeState) -> str:
        """保存快照，返回 checkpoint_id（UUID）。"""
        import json
        import uuid
        from datetime import datetime

        checkpoint_id = str(uuid.uuid4())
        now = datetime.now(UTC).isoformat()

        self._provider.execute(
            "INSERT INTO role_checkpoints(id, role_id, state_json, created_at) VALUES(?,?,?,?)",
            (checkpoint_id, state.role_id, json.dumps(state.to_dict(), default=str), now),
        )
        return checkpoint_id

    def restore_from_checkpoint(self, checkpoint_id: str) -> RoleRuntimeState | None:
        """从快照 ID 恢复 RoleRuntimeState；找不到返回 None。"""
        import json

        row = self._provider.fetch_one(
            "SELECT state_json FROM role_checkpoints WHERE id=?", (checkpoint_id,)
        )

        if row is None:
            return None
        return RoleRuntimeState.from_dict(json.loads(row["state_json"]))

    def list_checkpoints(self, role_id: str) -> list[dict[str, str]]:
        """列出某 role 的所有快照（按 created_at 倒序）。"""
        rows = self._provider.fetch_all(
            "SELECT id, role_id, created_at FROM role_checkpoints "
            "WHERE role_id=? ORDER BY created_at DESC",
            (role_id,),
        )
        return [
            {"id": r["id"], "role_id": r["role_id"], "created_at": r["created_at"]} for r in rows
        ]

    def delete_checkpoint(self, checkpoint_id: str) -> bool:
        """删除快照；返回是否实际删除。"""
        res = self._provider.execute("DELETE FROM role_checkpoints WHERE id=?", (checkpoint_id,))
        rowcount = getattr(res, "rowcount", 0)
        return isinstance(rowcount, int) and rowcount > 0
