from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for validator.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Validator ≡ Validator
# 内涵 ≝ {Validator}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Validator)}
# 功能 ⊢ {Init_Validator, Execute_Validator, Validate_Validator}
# =============================================================================


"""URI Schema 验证器"""

import logging
import re
from pathlib import Path

import yaml

_log = logging.getLogger(__name__)


class SchemaValidator:
    """
    URI Schema 验证器

    支持从 YAML 文件加载 Schema，并进行动态验证。
    """

    DEFAULT_SCHEMA_PATH = "nucleus/Z-Microkernel/schema/uri_schema.yaml"

    def __init__(self, schema_path: str | None = None):
        self._schema_path = schema_path or self.DEFAULT_SCHEMA_PATH
        self._schema = self._load_schema()

    def _load_schema(self) -> dict:
        """加载 Schema 定义"""
        path = Path(self._schema_path)
        if not path.exists():
            return self._default_schema()

        with open(path) as f:
            return yaml.safe_load(f)

    def _default_schema(self) -> dict:
        """默认 Schema"""
        return {
            "pattern": r"^bos://(R[0-5])/(sys|l[0-4])/([a-z][a-z0-9_-]*)(:([a-z][a-z0-9_-]*))?$",
            "constraints": {
                "ring": {"enum": ["R0", "R1", "R2", "R3", "R4", "R5"]},
                "domain": {"enum": ["sys", "l0", "l1", "l2", "l3", "l4"]},
                "organ": {"pattern": r"^[a-z][a-z0-9_-]*$", "maxLength": 64},
                "interface": {"pattern": r"^[a-z][a-z0-9_-]*$", "maxLength": 64},
            },
        }

    def validate_uri(self, uri: str) -> tuple[bool, list[str]]:
        """
        验证 URI 是否符合 Schema

        Returns:
            tuple[bool, list[str]]: (是否有效，错误列表)
        """
        errors = []

        # 基础格式验证
        pattern = self._schema.get("pattern", "")
        if not re.match(pattern, uri):
            errors.append(f"URI 不符合基础模式：{pattern}")
            return False, errors

        # 约束验证
        constraints = self._schema.get("constraints", {})
        parsed = self._parse_uri(uri)

        for field, value in parsed.items():
            if field in constraints:
                field_errors = self._validate_field(field, value, constraints[field])
                errors.extend(field_errors)

        return len(errors) == 0, errors

    def _parse_uri(self, uri: str) -> dict:
        """解析 URI 为字典"""
        pattern = r"^bos://(?P<ring>R[0-5])/(?P<domain>sys|l[0-4])/(?P<organ>[a-z][a-z0-9_-]*)(?::(?P<interface>[a-z][a-z0-9_-]*))?$"
        match = re.match(pattern, uri)
        if not match:
            return {}
        return {k: v for k, v in match.groupdict().items() if v is not None}

    def _validate_field(self, field: str, value: str, constraints: dict) -> list[str]:
        """验证单个字段"""
        errors = []

        # 枚举约束
        if "enum" in constraints:
            if value not in constraints["enum"]:
                errors.append(f"{field} 必须是以下值之一：{constraints['enum']}")

        # 模式约束
        if "pattern" in constraints:
            if not re.match(constraints["pattern"], value):
                errors.append(f"{field} 不符合模式：{constraints['pattern']}")

        # 长度约束
        if "maxLength" in constraints:
            if len(value) > constraints["maxLength"]:
                errors.append(f"{field} 长度不能超过 {constraints['maxLength']}")

        if "minLength" in constraints:
            if len(value) < constraints["minLength"]:
                errors.append(f"{field} 长度不能小于 {constraints['minLength']}")

        return errors
