"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import logging
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory_Organ ≡ Memory_System
# 内涵 ≝ {Store, Retrieve, Index, Compact}
# 外延 ≝ {m | m ∈ D-Memory ∧ persists(m, Knowledge)}
# 功能 ⊢ {StoreMemories, RetrieveMemories, MaintainIndex}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# 👤 角色配置 (Role Profile)
# 目的: 定义角色类型、人格特征、权限和状态的数据结构

_log = logging.getLogger(__name__)

class RoleType(Enum):
    """角色类型枚举"""

    ARCHITECT = "architect"  # 架构师
    DEVELOPER = "developer"  # 开发者
    ANALYST = "analyst"  # 分析师
    TESTER = "tester"  # 测试工程师
    OPERATOR = "operator"  # 运维工程师
    MANAGER = "manager"  # 项目经理
    CUSTOM = "custom"  # 自定义角色


@dataclass
class Personality:
    """人格特征"""

    traits: list[str]  # 特质列表
    communication_style: str  # 沟通风格
    decision_making: str  # 决策风格
    expertise_areas: list[str]  # 专长领域
    work_style: str  # 工作风格

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Permissions:
    """权限配置"""

    access_level: int  # 访问级别 (1-10)
    allowed_operations: list[str]  # 允许的操作
    resource_quota: dict[str, int]  # 资源配额
    domain_access: list[str]  # 可访问的域

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RoleState:
    """角色状态"""

    current_task: str | None  # 当前任务
    active_worker: str | None  # 当前 Worker
    last_active: datetime  # 最后活跃时间（应该是 UTC）
    session_count: int  # 会话计数
    status: str  # 状态: active/idle/hibernated

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        # 确保使用 UTC 时间
        if self.last_active.tzinfo is None:
            last_active = self.last_active.replace(tzinfo=UTC)
        else:
            last_active = self.last_active.astimezone(UTC)
        data["last_active"] = last_active.isoformat()
        return data


@dataclass
class RoleProfile:
    """角色档案完整定义"""

    # 基本信息
    role_id: str  # 唯一标识
    name: str  # 显示名称
    type: RoleType  # 角色类型
    version: str  # 版本号
    created_at: datetime  # 创建时间
    updated_at: datetime  # 更新时间

    # 人格与能力
    personality: Personality  # 人格特征
    permissions: Permissions  # 权限配置

    # 状态信息
    state: RoleState  # 当前状态

    # 元数据
    metadata: dict[str, Any] = field(default_factory=dict)  # 扩展元数据

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "role_id": self.role_id,
            "name": self.name,
            "type": self.type.value,
            "version": self.version,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "personality": self.personality.to_dict(),
            "permissions": self.permissions.to_dict(),
            "state": self.state.to_dict(),
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RoleProfile:
        """从字典创建"""
        # Parse nested objects
        personality = Personality(**data["personality"])
        permissions = Permissions(**data["permissions"])

        state_data = data["state"]
        # 解析为 UTC 时间
        last_active_str = state_data["last_active"]
        if last_active_str.endswith("Z"):
            last_active = datetime.fromisoformat(last_active_str.replace("Z", "+00:00"))
        elif "+" in last_active_str or last_active_str.count("-") > 2:
            # 已包含时区信息
            last_active = datetime.fromisoformat(last_active_str)
        else:
            # 无时区信息，假设为 UTC
            last_active = datetime.fromisoformat(last_active_str).replace(tzinfo=UTC)

        state = RoleState(
            current_task=state_data.get("current_task"),
            active_worker=state_data.get("active_worker"),
            last_active=last_active,
            session_count=state_data.get("session_count", 0),
            status=state_data.get("status", "idle"),
        )

        return cls(
            role_id=data["role_id"],
            name=data["name"],
            type=RoleType(data["type"]),
            version=data.get("version", "1.0.0"),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
            personality=personality,
            permissions=permissions,
            state=state,
            metadata=data.get("metadata", {}),
        )

    def validate(self) -> bool:
        """验证数据完整性"""
        if not self.role_id or not self.name:
            return False

        if not isinstance(self.type, RoleType):
            return False

        # Basic validation for nested objects
        if not self.personality.traits:
            return False

        if self.permissions.access_level < 1 or self.permissions.access_level > 10:
            return False

        return True
