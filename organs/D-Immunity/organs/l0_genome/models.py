from __future__ import annotations

import logging
import uuid
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Protocol

import yaml

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for models.py'
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Models ≡ Module
# 内涵 ≝ {Models}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, Models)}
# 功能 ⊢ {Init_Models, Execute_Models, Validate_Models}
# =============================================================================


"""
L0-Genome 规则数据模型

定义规则引擎使用的核心数据类：
- Rule: 规则定义
- RuleViolation: 违规记录
- ValidationResult: 验证结果
- Action: 动作定义
"""

_log = logging.getLogger(__name__)


class _RequestLike(Protocol):
    """Minimal request surface used to build an Action."""

    method: str
    path: str
    params: dict[str, object]
    body: dict[str, object] | None
    headers: Mapping[str, str]


class RuleLayer(Enum):
    """规则层级"""

    L0 = "L0"  # 公理层 - 不可变
    L1 = "L1"  # 宪法层 - 极少变更
    L2 = "L2"  # 架构层 - 版本化变更
    L3 = "L3"  # 协议层 - 可配置
    L4 = "L4"  # 实现层 - 动态调整


class ConstraintType(Enum):
    """约束类型"""

    IMMUTABLE = "immutable"  # 不可变约束
    FORBIDDEN = "forbidden"  # 禁止操作
    REQUIRED = "required"  # 必需操作
    CONDITIONAL = "conditional"  # 条件约束
    RESOURCE_LIMIT = "resource_limit"  # 资源限制
    ACCESS_CONTROL = "access_control"  # 访问控制


class ViolationSeverity(Enum):
    """违规严重程度"""

    CRITICAL = "critical"  # 严重违规，系统级威胁
    HIGH = "high"  # 高风险，需立即处理
    MEDIUM = "medium"  # 中等风险，需记录追踪
    LOW = "low"  # 低风险，可接受


@dataclass
class Action:
    """
    动作定义

    表示系统中执行的任何操作，用于规则验证

    Attributes:
        type: 动作类型 (HTTP 方法、操作类型等)
        path: 操作路径 (URI、资源路径等)
        params: 动作参数
        body: 动作内容
        actor: 执行者 (Agent/角色 ID)
        intent: 意图描述 (可选)
    """

    type: str = ""
    path: str = ""
    params: dict[str, Any] = field(default_factory=dict)
    body: dict[str, Any] | None = None
    actor: str = "unknown"
    intent: str | None = None

    @classmethod
    def from_request(cls, request: _RequestLike) -> Action:
        """从 HTTP 请求创建动作"""
        return cls(
            type=getattr(request, "method", "UNKNOWN"),
            path=getattr(request, "path", "/"),
            params=getattr(request, "params", {}),
            body=getattr(request, "body", None),
            actor=getattr(request, "headers", {}).get("X-Actor-ID", "unknown"),
            intent=getattr(request, "headers", {}).get("X-Intent", None),
        )


@dataclass
class Rule:
    """
    规则定义

    Attributes:
        id: 规则唯一标识
        name: 规则名称
        layer: 规则层级 (L0-L4)
        constraint_type: 约束类型
        condition: 条件表达式
        on_violation: 违规时的动作
        severity: 违规严重程度
        enabled: 是否启用
        signature: 数字签名
        created_at: 创建时间
        updated_at: 更新时间
        description: 规则描述
        forbidden_targets: 禁止的目标列表 (用于 FORBIDDEN 类型)
    """

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    layer: RuleLayer = RuleLayer.L4
    constraint_type: ConstraintType = ConstraintType.CONDITIONAL
    condition: str = ""  # 条件表达式或函数名
    on_violation: list[dict[str, Any]] = field(default_factory=list)
    severity: ViolationSeverity = ViolationSeverity.MEDIUM
    enabled: bool = True
    signature: str | None = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    description: str = ""
    forbidden_targets: list[str] = field(default_factory=list)

    @classmethod
    def from_yaml(cls, yaml_path: str) -> Rule:
        """从 YAML 文件加载规则"""
        path = Path(yaml_path)
        if not path.exists():
            raise FileNotFoundError(f"规则文件不存在：{yaml_path}")

        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f)

        # 解析元数据
        metadata = data.get("metadata", {})
        rule_data = data.get("rule", {})
        violation_handling = data.get("violation_handling", {})
        signature_data = data.get("signature", {})

        # 解析约束类型 - 从 metadata 或 rule 中读取
        # 支持大小写不敏感匹配（枚举名或枚举值）
        constraint_type_str = metadata.get("constraint_type") or rule_data.get(
            "constraint_type", "CONDITIONAL"
        )
        constraint_type = ConstraintType.CONDITIONAL
        for ct in ConstraintType:
            if (
                ct.name.upper() == constraint_type_str.upper()
                or ct.value.lower() == constraint_type_str.lower()
            ):
                constraint_type = ct
                break

        # 解析规则层级
        layer_str = metadata.get("layer", "L4")
        layer = RuleLayer.L4
        for rl in RuleLayer:
            if rl.name.upper() == layer_str.upper() or rl.value.upper() == layer_str.upper():
                layer = rl
                break

        # 解析违规严重程度
        severity_str = violation_handling.get("severity", "MEDIUM")
        severity = ViolationSeverity.MEDIUM
        for vs in ViolationSeverity:
            if vs.name.upper() == severity_str.upper() or vs.value.lower() == severity_str.lower():
                severity = vs
                break

        return cls(
            id=rule_data.get("id", str(uuid.uuid4())),
            name=metadata.get("name", ""),
            layer=layer,
            constraint_type=constraint_type,
            condition=rule_data.get("condition", ""),
            on_violation=rule_data.get("on_violation", []),
            severity=severity,
            enabled=True,
            signature=signature_data.get("value") if signature_data else None,
            description=rule_data.get("description", ""),
            forbidden_targets=rule_data.get("forbidden_targets", []),
        )

    def verify_signature(self, public_key: str) -> bool:
        """验证规则签名"""
        if not self.signature:
            return False

        from .signature_validator import SignatureValidator

        validator = SignatureValidator(public_key_path=public_key)

        # 构建待验证内容
        content = f"{self.id}:{self.name}:{self.layer.value}:{self.condition}"

        return validator.verify(content.encode("utf-8"), self.signature)


@dataclass
class RuleViolation:
    """
    规则违规记录

    Attributes:
        id: 违规记录 ID
        rule_id: 违反的规则 ID
        action: 触发的动作
        actor: 执行者 (Agent/角色)
        violation_time: 违规时间
        severity: 严重程度
        message: 违规详情
        context: 上下文信息
        handled: 是否已处理
    """

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    rule_id: str = ""
    action: Action | None = None
    actor: str = ""
    violation_time: datetime = field(default_factory=datetime.now)
    severity: ViolationSeverity = ViolationSeverity.MEDIUM
    message: str = ""
    context: dict[str, Any] = field(default_factory=dict)
    handled: bool = False


@dataclass
class ValidationResult:
    """
    验证结果

    Attributes:
        is_valid: 是否通过验证
        violations: 违规列表
        message: 验证消息
    """

    is_valid: bool = True
    violations: list[RuleViolation] = field(default_factory=list)
    message: str = ""

    def add_violation(self, violation: RuleViolation) -> None:
        """添加违规记录"""
        self.violations.append(violation)
        self.is_valid = False
        if not self.message:
            self.message = f"规则验证失败：{violation.message}"
        else:
            self.message += f"; {violation.message}"
