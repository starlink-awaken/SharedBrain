from __future__ import annotations

"""
---
Type: Gene
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L0
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for models.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Models ≡ Module
# 内涵 ≝ {Models}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Models)}
# 功能 ⊢ {Init_Models, Execute_Models, Validate_Models}
# =============================================================================


"""
Membrane 数据模型定义

本模块定义了 Membrane 运行时验证的核心数据模型：
- Constraint: 约束定义
- Trigger: 触发器定义
- MembraneSpec: 膜规范定义
- ValidationResult: 验证结果
- Operation: 操作定义
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

import yaml

_log = logging.getLogger(__name__)


class ConstraintType(Enum):
    """约束类型"""

    NAMING = "naming"  # 命名约束
    DEPENDENCY = "dependency"  # 依赖约束
    ACCESS_CONTROL = "access"  # 访问控制
    RESOURCE_LIMIT = "resource"  # 资源限制
    TEMPORAL = "temporal"  # 时间约束
    CUSTOM = "custom"  # 自定义约束


class TriggerType(Enum):
    """触发器类型"""

    ON_ACCESS = "on_access"  # 访问时触发
    PRE_WRITE = "pre_write"  # 写前触发
    POST_WRITE = "post_write"  # 写后触发
    ON_DEMAND = "on_demand"  # 按需触发


@dataclass
class Constraint:
    """约束定义"""

    id: str
    name: str
    constraint_type: ConstraintType
    rule: str  # 规则表达式或函数名
    severity: str = "error"  # error, warning, info
    message: str = ""
    enabled: bool = True

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "type": self.constraint_type.value,
            "rule": self.rule,
            "severity": self.severity,
            "message": self.message,
            "enabled": self.enabled,
        }


@dataclass
class Trigger:
    """触发器定义"""

    id: str
    name: str
    trigger_type: TriggerType
    condition: str  # 条件表达式
    action: str  # 触发的动作
    priority: int = 0  # 优先级，数字越大优先级越高
    enabled: bool = True

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "trigger_type": self.trigger_type.value,
            "condition": self.condition,
            "action": self.action,
            "priority": self.priority,
            "enabled": self.enabled,
        }


@dataclass
class MembraneSpec:
    """膜规范定义"""

    name: str
    version: str
    authority: str
    constraints: list[Constraint] = field(default_factory=list)
    triggers: list[Trigger] = field(default_factory=list)
    interfaces: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_yaml(cls, yaml_path: str) -> MembraneSpec:
        """从 YAML 文件加载规范"""
        with open(yaml_path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return cls._from_dict(data)

    @classmethod
    def from_dict(cls, data: dict) -> MembraneSpec:
        """从字典创建"""
        return cls._from_dict(data)

    @classmethod
    def _from_dict(cls, data: dict) -> MembraneSpec:
        """从字典创建内部实现"""
        constraints = [
            Constraint(
                id=c.get("id", ""),
                name=c.get("name", ""),
                constraint_type=ConstraintType(c.get("type", "custom")),
                rule=c.get("rule", ""),
                severity=c.get("severity", "error"),
                message=c.get("message", ""),
                enabled=c.get("enabled", True),
            )
            for c in data.get("constraints", [])
        ]

        triggers = [
            Trigger(
                id=t.get("id", ""),
                name=t.get("name", ""),
                trigger_type=TriggerType(t.get("trigger_type", "on_demand")),
                condition=t.get("condition", ""),
                action=t.get("action", ""),
                priority=t.get("priority", 0),
                enabled=t.get("enabled", True),
            )
            for t in data.get("triggers", [])
        ]

        return cls(
            name=data.get("name", "unknown"),
            version=data.get("version", "1.0.0"),
            authority=data.get("authority", ""),
            constraints=constraints,
            triggers=triggers,
            interfaces=data.get("interfaces", {}),
            metadata=data.get("metadata", {}),
        )

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "version": self.version,
            "authority": self.authority,
            "constraints": [c.to_dict() for c in self.constraints],
            "triggers": [t.to_dict() for t in self.triggers],
            "interfaces": self.interfaces,
            "metadata": self.metadata,
        }


@dataclass
class ValidationResult:
    """验证结果"""

    success: bool
    constraint_id: str | None = None
    message: str = ""
    severity: str = "info"
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "success": self.success,
            "constraint_id": self.constraint_id,
            "message": self.message,
            "severity": self.severity,
            "details": self.details,
        }


@dataclass
class Operation:
    """操作定义"""

    id: str
    source: str
    target: str
    operation_type: str
    payload: dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    context: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "source": self.source,
            "target": self.target,
            "operation_type": self.operation_type,
            "payload": self.payload,
            "timestamp": self.timestamp.isoformat(),
            "context": self.context,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Operation:
        """从字典创建"""
        timestamp = data.get("timestamp", datetime.now())
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)

        return cls(
            id=data.get("id", ""),
            source=data.get("source", ""),
            target=data.get("target", ""),
            operation_type=data.get("operation_type", ""),
            payload=data.get("payload", {}),
            timestamp=timestamp,
            context=data.get("context", {}),
        )
