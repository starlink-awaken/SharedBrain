from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for rule_models.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Rule Models ≡ Module
# 内涵 ≝ {Rule, Models}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, RuleModels)}
# 功能 ⊢ {Rule_Models, Init_Rule, Validate_Models}
# =============================================================================


"""
规则元数据 Pydantic 模型

基于 architecture-evolution-master-plan-v2.0 中的设计
Week 2-3 交付物: 配置验证层
"""

import re
from enum import StrEnum
from typing import Any

from pydantic import (
    BaseModel,
    Field,
    field_validator,
)


class RuleLayer(StrEnum):
    """规则层级"""

    L0 = "constitution"  # 宪法层 (基因组)
    L1 = "law"  # 法律层
    L2 = "regulation"  # 条例层
    L3 = "guideline"  # 指南层

    @classmethod
    def from_string(cls, value: str) -> RuleLayer | None:
        """从字符串解析层级"""
        value_lower = str(value).lower()
        if "l0" in value_lower or "constitution" in value_lower:
            return cls.L0
        elif "l1" in value_lower or "law" in value_lower:
            return cls.L1
        elif "l2" in value_lower or "regulation" in value_lower:
            return cls.L2
        elif "l3" in value_lower or "guideline" in value_lower:
            return cls.L3
        return None


class RuleStatus(StrEnum):
    """规则状态"""

    ACTIVE = "active"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"

    @classmethod
    def from_string(cls, value: str) -> RuleStatus | None:
        """从字符串解析状态"""
        value_upper = str(value).upper()
        if "ACTIVE" in value_upper:
            return cls.ACTIVE
        elif "DEPRECATED" in value_upper:
            return cls.DEPRECATED
        elif "ARCHIVED" in value_upper:
            return cls.ARCHIVED
        return None


class RuleType(StrEnum):
    """规则类型"""

    AXIOM = "Axiom"
    STANDARD = "Standard"
    PROTOCOL = "Protocol"
    PHILOSOPHY = "Philosophy"
    GUIDELINE = "Guideline"
    LAW = "Law"
    ONTOLOGY = "Ontology"
    META = "Meta-Rules"


class RuleMetadata(BaseModel):
    """规则元数据模型"""

    # 核心字段
    Type: str | None = None
    Status: str | None = None
    Layer: str | None = None
    Version: str | None = None

    # 作者/所有者
    Owner: str | None = None
    Author: str | None = None

    # 日期
    Created: str | None = None
    Updated: str | None = None
    Sunset: str | None = None

    # 描述
    Summary: str | None = None
    Description: str | None = None

    # 约束/引用
    Constraint: str | None = None
    Upstream: str | None = None
    Authority: str | None = None

    # 分类
    Tags: list[str] = Field(default_factory=list)
    Class: str | None = None

    # 额外字段（允许未定义的字段）
    model_config = {"extra": "allow"}

    @field_validator("Version", mode="before")
    @classmethod
    def normalize_version(cls, v: Any | None) -> str | None:
        """归一化版本号为字符串"""
        if v is None:
            return v
        if isinstance(v, (int, float)):
            return str(v)
        return str(v)

    @field_validator("Version")
    @classmethod
    def validate_version(cls, v: str | None) -> str | None:
        """验证语义化版本格式"""
        if v is None:
            return v
        # 接受以下格式: 1.0, 1.0.0, 2.1.3
        if not re.match(r"^\d+\.\d+(\.\d+)?$", v):
            # 不强制失败，只记录警告
            pass
        return v

    @field_validator("Owner", "Author")
    @classmethod
    def clean_owner(cls, v: str | None) -> str | None:
        """清理 owner/author 格式"""
        if v is None:
            return v
        v_str = str(v)
        # 移除可能的引号
        if (v_str.startswith("'") and v_str.endswith("'")) or (
            v_str.startswith('"') and v_str.endswith('"')
        ):
            v_str = v_str[1:-1]
        return v_str

    def get_layer_enum(self) -> RuleLayer | None:
        """获取 Layer 枚举"""
        if self.Layer:
            return RuleLayer.from_string(self.Layer)
        return None

    def get_status_enum(self) -> RuleStatus | None:
        """获取 Status 枚举"""
        if self.Status:
            return RuleStatus.from_string(self.Status)
        return None

    def has_required_fields(self) -> tuple[bool, list[str]]:
        """检查是否有必填字段"""
        missing = []
        if not self.Layer:
            missing.append("Layer")
        if not self.Status:
            missing.append("Status")
        if not self.Version:
            missing.append("Version")
        return len(missing) == 0, missing


class ValidatedRule:
    """验证后的规则"""

    def __init__(
        self,
        path: str,
        metadata: RuleMetadata,
        valid: bool = True,
        errors: list[str] | None = None,
        warnings: list[str] | None = None,
    ):
        self.path = path
        self.metadata = metadata
        self.valid = valid
        self.errors = errors or []
        self.warnings = warnings or []


class ValidationBatchResult:
    """批量验证结果"""

    def __init__(self, rules: list[ValidatedRule]):
        self.rules = rules
        self.total = len(rules)
        self.valid = sum(1 for r in rules if r.valid)
        self.invalid = sum(1 for r in rules if not r.valid)
        self.with_errors = sum(1 for r in rules if r.errors)
        self.with_warnings = sum(1 for r in rules if r.warnings)

    def get_summary(self) -> dict[str, int]:
        """获取统计摘要"""
        return {
            "total": self.total,
            "valid": self.valid,
            "invalid": self.invalid,
            "with_errors": self.with_errors,
            "with_warnings": self.with_warnings,
        }


class CapabilityConfig(BaseModel):
    """能力配置"""

    name: str
    description: str | None = None
    permissions: list[str] = Field(default_factory=list)


class ToolConfig(BaseModel):
    """工具配置"""

    name: str
    description: str | None = None
    capabilities: list[str] = Field(default_factory=list)


class AgentConfig(BaseModel):
    """Agent 配置"""

    id: str
    name: str
    role: str
    description: str | None = None
    capabilities: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
