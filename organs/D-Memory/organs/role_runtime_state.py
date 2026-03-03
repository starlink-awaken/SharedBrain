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
Status: EXPERIMENTAL
Version: 1.0.0
Owner: '@Devil'
Layer: L3
Constraint: "[!!] NEW_COMPONENT"
Summary: 'Role 运行时状态 - 独立存储角色运行时状态，支持故障转移'
Tags:
- role
- runtime
- state
- failover
---
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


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
    last_active: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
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
    def from_dict(cls, data: dict[str, Any]) -> "RoleRuntimeState":
        last_active = data["last_active"]
        if isinstance(last_active, str):
            if last_active.endswith("Z"):
                last_active = datetime.fromisoformat(last_active.replace("Z", "+00:00"))
            elif "+" in last_active or last_active.count("-") > 2:
                last_active = datetime.fromisoformat(last_active)
            else:
                last_active = datetime.fromisoformat(last_active).replace(tzinfo=timezone.utc)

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
        self.last_active = datetime.now(timezone.utc)
        self.version += 1


# =============================================================================
# 持久化接口
# =============================================================================


class RoleRuntimeStateStorage:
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
# 内存缓存实现（默认）
# =============================================================================


class InMemoryRoleRuntimeStateStorage(RoleRuntimeStateStorage):
    """内存版运行时状态存储"""

    def __init__(self):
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
