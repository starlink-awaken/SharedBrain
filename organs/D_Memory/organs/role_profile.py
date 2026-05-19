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
class LevelSystem:
    """角色等级和经验值系统"""

    current_level: int = 1  # 当前等级 (1-100)
    current_xp: int = 0  # 当前经验值
    xp_to_next_level: int = 1000  # 升级所需经验值
    total_xp_earned: int = 0  # 累计获得经验值
    title: str = "新手"  # 等级称号
    badge: str = ""  # 等级徽章

    # 升级历史
    level_up_history: list[dict[str, Any]] = field(default_factory=list)

    def add_xp(self, amount: int, reason: str = "") -> bool:
        """添加经验值，返回是否升级"""
        self.current_xp += amount
        self.total_xp_earned += amount

        # 检查是否升级
        if self.current_xp >= self.xp_to_next_level:
            self._level_up()
            return True
        return False

    def _level_up(self) -> None:
        """执行升级"""
        old_level = self.current_level
        self.current_level += 1

        # 计算新的升级所需经验值 (指数增长)
        self.xp_to_next_level = int(self.xp_to_next_level * 1.5)

        # 记录升级历史
        self.level_up_history.append(
            {
                "from_level": old_level,
                "to_level": self.current_level,
                "timestamp": datetime.now(UTC).isoformat(),
                "total_xp": self.total_xp_earned,
            }
        )

        # 更新称号
        self.title = self._compute_title()

    def _compute_title(self) -> str:
        """根据等级计算称号"""
        if self.current_level < 10:
            return "新手"
        elif self.current_level < 20:
            return "初级"
        elif self.current_level < 30:
            return "中级"
        elif self.current_level < 40:
            return "高级"
        elif self.current_level < 50:
            return "资深"
        elif self.current_level < 60:
            return "专家"
        elif self.current_level < 70:
            return "大师"
        elif self.current_level < 80:
            return "宗师"
        elif self.current_level < 90:
            return "传奇"
        else:
            return "神话"

    def to_dict(self) -> dict[str, Any]:
        return {
            "current_level": self.current_level,
            "current_xp": self.current_xp,
            "xp_to_next_level": self.xp_to_next_level,
            "total_xp_earned": self.total_xp_earned,
            "title": self.title,
            "badge": self.badge,
            "level_up_history": self.level_up_history,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> LevelSystem:
        return cls(
            current_level=data.get("current_level", 1),
            current_xp=data.get("current_xp", 0),
            xp_to_next_level=data.get("xp_to_next_level", 1000),
            total_xp_earned=data.get("total_xp_earned", 0),
            title=data.get("title", "新手"),
            badge=data.get("badge", ""),
            level_up_history=data.get("level_up_history", []),
        )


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

    # 装配信息
    capabilities: list[str] = field(default_factory=list)
    mounts: dict[str, Any] = field(default_factory=dict)
    governance: dict[str, Any] = field(default_factory=dict)

    # 等级系统
    level_system: LevelSystem = field(default_factory=LevelSystem)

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
            "capabilities": self.capabilities,
            "mounts": self.mounts,
            "governance": self.governance,
            "level_system": self.level_system.to_dict(),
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
            capabilities=data.get("capabilities", []),
            mounts=data.get("mounts", {}),
            governance=data.get("governance", {}),
            level_system=LevelSystem.from_dict(data.get("level_system", {})),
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

    def to_assembly_contract(self) -> dict[str, Any]:
        """Export a normalized assembly view for runtime composition."""
        return {
            "identity_profile": {
                "role_id": self.role_id,
                "name": self.name,
                "type": self.type.value,
            },
            "persona_profile": self.personality.to_dict(),
            "skill_bundle": self.capabilities,
            "tool_bundle": self.permissions.allowed_operations,
            "memory_mounts": self.mounts.get("memory", []),
            "governance": self.governance,
        }
