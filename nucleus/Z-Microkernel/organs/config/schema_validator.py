"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for schema_validator.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Schema Validator ≡ Validator
# 内涵 ≝ {Schema, Validator}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SchemaValidator)}
# 功能 ⊢ {Schema_Validator, Init_Schema, Validate_Validator}
# =============================================================================


"""
配置 Schema 验证器 v1.0.0
负责验证 Worker 和 Tool 配置是否符合 Schema 定义
"""

import ast
import logging
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

import yaml

_log = logging.getLogger(__name__)


class ValidationSeverity(Enum):
    """验证结果严重程度"""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class ValidationError:
    """验证错误"""

    field: str
    message: str
    severity: ValidationSeverity
    rule: str | None = None
    value: Any = None

    def __str__(self) -> str:
        return f"[{self.severity.value}] {self.field}: {self.message}"


@dataclass
class ValidationResult:
    """验证结果"""

    valid: bool
    errors: list[ValidationError] = field(default_factory=list)
    warnings: list[ValidationError] = field(default_factory=list)

    def add_error(self, field: str, message: str, rule: str = None, value: Any = None) -> None:
        self.errors.append(ValidationError(field, message, ValidationSeverity.ERROR, rule, value))
        self.valid = False

    def add_warning(self, field: str, message: str, rule: str = None, value: Any = None) -> None:
        self.warnings.append(
            ValidationError(field, message, ValidationSeverity.WARNING, rule, value)
        )

    def merge(self, other: ValidationResult) -> None:
        """合并另一个验证结果"""
        self.errors.extend(other.errors)
        self.warnings.extend(other.warnings)
        if not other.valid:
            self.valid = False

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "valid": self.valid,
            "errors": [str(e) for e in self.errors],
            "warnings": [str(e) for e in self.warnings],
        }


class SchemaValidator:
    """Schema 验证器"""

    def __init__(self, schema_path: Path):
        self.schema_path = schema_path
        self.schema = self._load_schema()

    def _load_schema(self) -> dict:
        """加载 Schema 定义"""
        if not self.schema_path.exists():
            raise FileNotFoundError(f"Schema not found: {self.schema_path}")
        with open(self.schema_path, encoding="utf-8") as f:
            return yaml.safe_load(f)

    def validate_config(self, config: dict, config_type: str) -> ValidationResult:
        """
        验证配置

        Args:
            config: 待验证的配置字典
            config_type: 配置类型 ('worker' 或 'tool')

        Returns:
            ValidationResult: 验证结果
        """
        result = ValidationResult(valid=True)

        # 获取对应类型的 schema
        if config_type == "worker":
            type_schema = self.schema.get("worker_config", {})
        elif config_type == "tool":
            type_schema = self.schema.get("tool_config", {})
        else:
            result.add_error("config_type", f"Unknown config type: {config_type}")
            return result

        # 验证必填字段
        required_fields = type_schema.get("required_fields", [])
        for field_name in required_fields:
            if field_name not in config:
                result.add_error(
                    field_name,
                    f"Required field '{field_name}' is missing",
                    rule="required_field_check",
                )

        # 验证字段规则
        validation_rules = type_schema.get("validation_rules", {})
        for field_name, rules in validation_rules.items():
            if field_name in config:
                self._validate_field(field_name, config[field_name], rules, result)

        # 验证顶层规则
        top_level_rules = type_schema.get("top_level_rules", [])
        for rule_def in top_level_rules:
            self._validate_top_level_rule(config, rule_def, result)

        return result

    def _validate_field(
        self, field_name: str, value: Any, rules: dict, result: ValidationResult
    ) -> None:
        """验证单个字段"""
        # 类型检查
        expected_type = rules.get("type")
        if expected_type:
            if not self._check_type(value, expected_type):
                result.add_error(
                    field_name,
                    f"Expected type '{expected_type}', got '{type(value).__name__}'",
                    rule="type_check",
                    value=value,
                )
                return  # 类型错误时不再继续验证

        # 字符串规则
        if expected_type == "string":
            pattern = rules.get("pattern")
            if pattern and isinstance(value, str):
                if not re.match(pattern, value):
                    result.add_error(
                        field_name,
                        f"Value '{value}' does not match pattern '{pattern}'",
                        rule="pattern_check",
                        value=value,
                    )

            min_len = rules.get("min_length")
            if min_len is not None and len(value) < min_len:
                result.add_error(
                    field_name,
                    f"String length {len(value)} < minimum {min_len}",
                    rule="min_length_check",
                    value=value,
                )

            max_len = rules.get("max_length")
            if max_len is not None and len(value) > max_len:
                result.add_error(
                    field_name,
                    f"String length {len(value)} > maximum {max_len}",
                    rule="max_length_check",
                    value=value,
                )

        # 数组规则
        if expected_type == "array":
            min_items = rules.get("min_items")
            if min_items is not None and len(value) < min_items:
                result.add_error(
                    field_name,
                    f"Array length {len(value)} < minimum {min_items}",
                    rule="min_items_check",
                    value=value,
                )

            # 验证数组项
            items_rules = rules.get("items", {})
            for i, item in enumerate(value):
                self._validate_field(f"{field_name}[{i}]", item, items_rules, result)

        # 对象规则
        if expected_type == "object":
            properties = rules.get("properties", {})
            for prop_name, prop_rules in properties.items():
                if prop_name in value:
                    self._validate_field(
                        f"{field_name}.{prop_name}", value[prop_name], prop_rules, result
                    )

        # 枚举规则
        enum_values = rules.get("enum")
        if enum_values and value not in enum_values:
            result.add_error(
                field_name,
                f"Value '{value}' not in allowed values: {enum_values}",
                rule="enum_check",
                value=value,
            )

    def _check_type(self, value: Any, expected_type: str) -> bool:
        """检查值是否为期望类型"""
        type_map = {
            "string": str,
            "integer": int,
            "number": (int, float),
            "boolean": bool,
            "array": list,
            "object": dict,
        }
        expected_python_type = type_map.get(expected_type)
        if expected_python_type is None:
            return True  # 未知类型时跳过检查
        return isinstance(value, expected_python_type)

    def _safe_eval_expression(self, expression: str, context: dict) -> Any:
        """
        安全地求值表达式 - 使用纯 AST 解释器，完全避免 eval()
        
        仅允许以下操作：
        - 基本运算: +, -, *, /, //, %, **
        - 比较: ==, !=, <, <=, >, >=, in, not in
        - 逻辑: and, or, not
        - 常量: True, False, None, 数字, 字符串
        - 安全的函数: len(), set()
        - 变量访问（来自 context）
        
        Args:
            expression: 要求值的表达式字符串
            context: 变量上下文
            
        Returns:
            表达式求值结果
            
        Raises:
            ValueError: 如果表达式包含不安全操作
        """
        import operator
        
        try:
            tree = ast.parse(expression.strip(), mode='eval')
        except SyntaxError as e:
            raise ValueError(f"Invalid expression syntax: {e}") from e

        # 二元操作符映射
        bin_ops = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.FloorDiv: operator.floordiv,
            ast.Mod: operator.mod,
            ast.Pow: operator.pow,
        }

        # 比较操作符映射
        compare_ops = {
            ast.Eq: operator.eq,
            ast.NotEq: operator.ne,
            ast.Lt: operator.lt,
            ast.LtE: operator.le,
            ast.Gt: operator.gt,
            ast.GtE: operator.ge,
        }

        def _eval_node(node):
            """递归求值 AST 节点"""
            if isinstance(node, ast.Constant):
                return node.value
            elif isinstance(node, ast.List):
                return [_eval_node(elt) for elt in node.elts]
            elif isinstance(node, ast.Tuple):
                return tuple(_eval_node(elt) for elt in node.elts)
            elif isinstance(node, ast.Name):
                if node.id in context:
                    return context[node.id]
                elif node.id == 'True':
                    return True
                elif node.id == 'False':
                    return False
                elif node.id == 'None':
                    return None
                elif node.id == 'ALLOWED_ROLE_CAPABILITY_MAP':
                    return self._get_role_capability_map()
                else:
                    raise NameError(f"Name '{node.id}' is not defined")
            elif isinstance(node, ast.BinOp):
                left = _eval_node(node.left)
                right = _eval_node(node.right)
                op_func = bin_ops.get(type(node.op))
                if op_func is None:
                    raise ValueError(f"Unsupported binary operator: {type(node.op).__name__}")
                return op_func(left, right)
            elif isinstance(node, ast.UnaryOp):
                operand = _eval_node(node.operand)
                if isinstance(node.op, ast.USub):
                    return -operand
                elif isinstance(node.op, ast.UAdd):
                    return +operand
                elif isinstance(node.op, ast.Not):
                    return not operand
                else:
                    raise ValueError(f"Unsupported unary operator: {type(node.op).__name__}")
            elif isinstance(node, ast.BoolOp):
                values = [_eval_node(v) for v in node.values]
                if isinstance(node.op, ast.And):
                    return all(values)
                elif isinstance(node.op, ast.Or):
                    return any(values)
                else:
                    raise ValueError(f"Unsupported boolean operator: {type(node.op).__name__}")
            elif isinstance(node, ast.Compare):
                left = _eval_node(node.left)
                for op, comparator in zip(node.ops, node.comparators):
                    right = _eval_node(comparator)
                    op_func = compare_ops.get(type(op))
                    if op_func is None:
                        if isinstance(op, ast.In):
                            if left not in right:
                                return False
                        elif isinstance(op, ast.NotIn):
                            if left in right:
                                return False
                        elif isinstance(op, ast.Is):
                            if left is not right:
                                return False
                        elif isinstance(op, ast.IsNot):
                            if left is right:
                                return False
                        else:
                            raise ValueError(f"Unsupported comparison: {type(op).__name__}")
                    else:
                        if not op_func(left, right):
                            return False
                    left = right
                return True
            elif isinstance(node, ast.Call):
                # 只允许 len() 和 set() 函数
                if isinstance(node.func, ast.Name):
                    if node.func.id == 'len':
                        if len(node.args) != 1:
                            raise ValueError("len() takes exactly one argument")
                        return len(_eval_node(node.args[0]))
                    elif node.func.id == 'set':
                        if len(node.args) == 0:
                            return set()
                        elif len(node.args) == 1:
                            return set(_eval_node(node.args[0]))
                        else:
                            raise ValueError("set() takes at most 1 argument")
                    else:
                        raise ValueError(f"Function '{node.func.id}' is not allowed")
                else:
                    raise ValueError("Complex function calls are not allowed")
            elif isinstance(node, ast.Attribute):
                raise ValueError("Attribute access is not allowed")
            elif isinstance(node, ast.Subscript):
                raise ValueError("Subscript access is not allowed")
            else:
                raise ValueError(f"Unsupported expression type: {type(node).__name__}")

        return _eval_node(tree.body)

    def _validate_top_level_rule(
        self, config: dict, rule_def: dict, result: ValidationResult
    ) -> None:
        """验证顶层规则"""
        rule_name = rule_def.get("name", "unknown")
        rule_check = rule_def.get("check")

        if not rule_check:
            return

        try:
            # 执行安全的规则检查
            context = config.copy()
            exec_result = self._safe_eval_expression(rule_check, context)

            if not exec_result:
                result.add_error(
                    "top_level",
                    rule_def.get("description", f"Rule '{rule_name}' violated"),
                    rule=rule_name,
                )
        except Exception as e:  # noqa: BLE001
            result.add_warning(
                "top_level", f"Rule '{rule_name}' evaluation failed: {e}", rule=rule_name
            )

    def _get_role_capability_map(self) -> dict:
        """获取角色 - 能力映射表"""
        return {
            ("llm.generate", "llm.local"): ["@Phantom", "@Prime", "@Gemini"],
            ("infra.container", "infra.sandbox"): ["@SandboxWarden", "@ResourceSculptor"],
        }
