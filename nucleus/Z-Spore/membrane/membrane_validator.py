"""
---
Type: Gene
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L0
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for membrane_validator.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Membrane Validator ≡ Validator
# 内涵 ≝ {Membrane, Validator}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MembraneValidator)}
# 功能 ⊢ {Membrane_Validator, Init_Membrane, Validate_Validator}
# =============================================================================


"""
Membrane 验证器核心实现

本模块实现了 Membrane 协议验证器，负责：
1. 加载和解析膜规范 (YAML)
2. 验证操作是否符合约束
3. 检查触发器条件
4. 记录违规事件

线程安全：是
可扩展：支持自定义约束处理器
"""

import logging
import re
import threading
from collections.abc import Callable
from datetime import datetime
from typing import Any

from .exceptions import InvalidSpecError
from .models import (
    Constraint,
    ConstraintType,
    MembraneSpec,
    Operation,
    Trigger,
    ValidationResult,
)

_log = logging.getLogger(__name__)


class MembraneValidator:
    """
    膜协议验证器实现

    职责:
    1. 加载和解析膜规范 (YAML)
    2. 验证操作是否符合约束
    3. 检查触发器条件
    4. 记录违规事件

    线程安全：是
    可扩展：支持自定义约束处理器
    """

    def __init__(self):
        self._specs: dict[str, MembraneSpec] = {}
        self._constraint_handlers: dict[ConstraintType, Callable] = {}
        self._trigger_handlers: dict[str, Callable] = {}
        self._violations: list[ValidationResult] = []
        self._lock = threading.RLock()
        self._register_builtin_handlers()

    def load_membrane_spec(self, spec_path: str) -> MembraneSpec:
        """
        加载膜规范

        Args:
            spec_path: YAML 规范文件路径

        Returns:
            MembraneSpec: 解析后的规范

        Example:
            >>> validator = MembraneValidator()
            >>> spec = validator.load_membrane_spec(
            ...     "nucleus/Z-Spore/dna/membrane_spec.yaml"
            ... )
        """
        try:
            spec = MembraneSpec.from_yaml(spec_path)
        except Exception as e:
            raise InvalidSpecError(spec_path, str(e)) from e

        with self._lock:
            self._specs[spec.name] = spec

        _log.info(f"Loaded membrane spec: {spec.name} v{spec.version}")
        return spec

    def load_membrane_spec_from_dict(self, spec_data: dict) -> MembraneSpec:
        """
        从字典加载膜规范

        Args:
            spec_data: 规范数据字典

        Returns:
            MembraneSpec: 解析后的规范
        """
        spec = MembraneSpec.from_dict(spec_data)

        with self._lock:
            self._specs[spec.name] = spec

        _log.info(f"Loaded membrane spec from dict: {spec.name} v{spec.version}")
        return spec

    def validate_operation(self, op: Operation) -> ValidationResult:
        """
        验证操作合规性

        Args:
            op: 操作对象

        Returns:
            ValidationResult: 验证结果

        Example:
            >>> op = Operation(
            ...     id="op_001",
            ...     source="D_Execution/task_manager",
            ...     target="D_Memory/memory_manager",
            ...     operation_type="call",
            ...     payload={"action": "store"}
            ... )
            >>> result = validator.validate_operation(op)
            >>> if not result.success:
            ...     raise MembraneViolationError(result.message)
        """
        # 获取适用的规范
        applicable_specs = self._get_applicable_specs(op.source, op.target)

        if not applicable_specs:
            # 没有适用规范，默认放行
            return ValidationResult(success=True, message="No applicable membrane spec")

        # 验证所有适用约束
        for spec in applicable_specs:
            result = self._validate_constraints(spec, op)
            if not result.success:
                self._record_violation(result)
                return result

        return ValidationResult(success=True, message="Operation validated")

    def check_trigger_condition(self, trigger: str, context: dict) -> bool:
        """
        检查触发器条件

        Args:
            trigger: 触发器 ID 或条件表达式
            context: 上下文数据

        Returns:
            bool: 条件是否满足

        Example:
            >>> context = {
            ...     "source_layer": "L4",
            ...     "target_layer": "L4",
            ...     "operation": "direct_call"
            ... }
            >>> if validator.check_trigger_condition("cross_domain_call", context):
            ...     validator.execute_trigger("log_audit", context)
        """
        # 查找触发器
        trigger_obj = self._find_trigger(trigger)

        if trigger_obj is None:
            # 作为直接条件表达式处理
            return self._evaluate_condition(trigger, context)

        if not trigger_obj.enabled:
            return False

        return self._evaluate_condition(trigger_obj.condition, context)

    def get_violations(self, since: datetime | None = None) -> list[ValidationResult]:
        """
        获取违规记录

        Args:
            since: 可选，只返回此时间之后的违规记录

        Returns:
            List[ValidationResult]: 违规记录列表
        """
        with self._lock:
            if since is None:
                return list(self._violations)
            return [
                v for v in self._violations if v.details.get("timestamp", datetime.min) >= since
            ]

    def clear_violations(self) -> int:
        """
        清除所有违规记录

        Returns:
            int: 清除的记录数量
        """
        with self._lock:
            count = len(self._violations)
            self._violations.clear()
            return count

    def register_constraint_handler(
        self, constraint_type: ConstraintType, handler: Callable
    ) -> None:
        """
        注册自定义约束处理器

        Args:
            constraint_type: 约束类型
            handler: 处理函数
        """
        self._constraint_handlers[constraint_type] = handler
        _log.info(f"Registered handler for {constraint_type}")

    def register_trigger_handler(self, trigger_id: str, handler: Callable) -> None:
        """
        注册触发器处理器

        Args:
            trigger_id: 触发器 ID
            handler: 处理函数
        """
        self._trigger_handlers[trigger_id] = handler
        _log.info(f"Registered trigger handler for {trigger_id}")

    def execute_trigger(self, trigger_id: str, context: dict) -> Any:
        """
        执行触发器

        Args:
            trigger_id: 触发器 ID
            context: 上下文数据

        Returns:
            Any: 触发器执行结果
        """
        if trigger_id not in self._trigger_handlers:
            _log.warning(f"Trigger handler not found: {trigger_id}")
            return None

        handler = self._trigger_handlers[trigger_id]
        try:
            return handler(context)
        except Exception as e:  # noqa: BLE001 — calls user-registered trigger handler; handler implementations may raise any exception
            _log.error(f"Trigger {trigger_id} failed: {e}")
            return None

    def get_loaded_specs(self) -> list[str]:
        """返回已加载的规范名称列表"""
        with self._lock:
            return list(self._specs.keys())

    def get_spec(self, name: str) -> MembraneSpec | None:
        """
        获取指定名称的规范

        Args:
            name: 规范名称

        Returns:
            MembraneSpec: 规范对象，如果不存在则返回 None
        """
        with self._lock:
            return self._specs.get(name)

    def _register_builtin_handlers(self) -> None:
        """注册内置约束处理器"""
        self._constraint_handlers[ConstraintType.NAMING] = self._check_naming
        self._constraint_handlers[ConstraintType.DEPENDENCY] = self._check_dependency
        self._constraint_handlers[ConstraintType.ACCESS_CONTROL] = self._check_access
        self._constraint_handlers[ConstraintType.RESOURCE_LIMIT] = self._check_resource
        self._constraint_handlers[ConstraintType.TEMPORAL] = self._check_temporal

    def _get_applicable_specs(self, source: str, target: str) -> list[MembraneSpec]:
        """
        获取适用的膜规范

        简单实现：返回所有规范
        实际应该根据 source/target 的域和层进行匹配
        """
        with self._lock:
            return list(self._specs.values())

    def _validate_constraints(self, spec: MembraneSpec, op: Operation) -> ValidationResult:
        """验证操作是否符合规范约束"""
        for constraint in spec.constraints:
            if not constraint.enabled:
                continue

            handler = self._constraint_handlers.get(constraint.constraint_type)
            if handler is None:
                _log.warning(f"No handler for constraint type: {constraint.constraint_type}")
                continue

            result = handler(constraint, op)
            if not result.success:
                return result

        return ValidationResult(success=True)

    def _check_naming(self, constraint: Constraint, op: Operation) -> ValidationResult:
        """
        命名约束检查

        检查源/目标是否符合命名规范
        """
        pattern = constraint.rule
        if not re.match(pattern, op.source):
            return ValidationResult(
                success=False,
                constraint_id=constraint.id,
                message=f"Source '{op.source}' violates naming rule: {constraint.message}",
                severity=constraint.severity,
            )
        if not re.match(pattern, op.target):
            return ValidationResult(
                success=False,
                constraint_id=constraint.id,
                message=f"Target '{op.target}' violates naming rule: {constraint.message}",
                severity=constraint.severity,
            )
        return ValidationResult(success=True)

    def _extract_layer(self, component: str) -> str:
        """Extract architectural layer from a component identifier.

        D_* / D-* components are L4 (organ layer).
        Z_Microkernel / Z-Microkernel components are L3.
        Z_Core / Z-Core components are L2.
        Z_Spore / Z-Spore components are L1.
        """
        part = component.split("/")[0].split(".")[0]
        if part.startswith(("D_", "D-")):
            return "L4"
        if "Microkernel" in part or "microkernel" in part:
            return "L3"
        if "Core" in part or "core" in part:
            return "L2"
        if "Spore" in part or "spore" in part:
            return "L1"
        return "unknown"

    def _check_dependency(self, constraint: Constraint, op: Operation) -> ValidationResult:
        """
        依赖约束检查

        例如：禁止 L4 域之间直接调用
        """
        source_layer = self._extract_layer(op.source)
        target_layer = self._extract_layer(op.target)

        if constraint.rule == "no_direct_l4_call":
            if source_layer == "L4" and target_layer == "L4":
                return ValidationResult(
                    success=False,
                    constraint_id=constraint.id,
                    message="L4 域之间禁止直接调用，必须通过 DomainBus",
                    severity=constraint.severity,
                    details={"source": op.source, "target": op.target},
                )

        return ValidationResult(success=True)

    def _check_access(self, constraint: Constraint, op: Operation) -> ValidationResult:
        """
        访问控制检查

        检查是否有权限访问目标
        """
        # 基础实现：总是允许
        # 实际实现应该集成 RBAC 或 ACL 系统
        rule = constraint.rule

        # 支持简单的规则表达式
        if rule.startswith("deny_"):
            # 例如：deny_all - 拒绝所有
            target_suffix = rule[5:]
            if target_suffix == "all":
                return ValidationResult(
                    success=False,
                    constraint_id=constraint.id,
                    message=f"Access denied by rule: {constraint.message}",
                    severity=constraint.severity,
                    details={"target": op.target},
                )

        return ValidationResult(success=True)

    def _check_resource(self, constraint: Constraint, op: Operation) -> ValidationResult:
        """
        资源限制检查

        检查调用频率是否超限
        """
        # 基础实现：总是允许
        # 实际实现应该集成速率限制器
        rule = constraint.rule

        # 解析资源限制规则
        if "max_energy_per_call" in rule:
            # 提取限制值
            match = re.search(r"max_energy_per_call:\s*([\d.]+)", rule)
            if match:
                limit = float(match.group(1))
                current = op.payload.get("energy", 0)
                if current > limit:
                    return ValidationResult(
                        success=False,
                        constraint_id=constraint.id,
                        message=f"Resource limit exceeded: energy {current} > {limit}",
                        severity=constraint.severity,
                        details={"resource": "energy", "current": current, "limit": limit},
                    )

        return ValidationResult(success=True)

    def _check_temporal(self, constraint: Constraint, op: Operation) -> ValidationResult:
        """
        时间约束检查

        检查操作是否在允许的时间窗口内
        """
        # 基础实现：总是允许
        # 实际实现应该检查时间窗口
        return ValidationResult(success=True)

    def _find_trigger(self, trigger: str) -> Trigger | None:
        """查找触发器"""
        with self._lock:
            for spec in self._specs.values():
                for t in spec.triggers:
                    if t.id == trigger or t.name == trigger:
                        return t
        return None

    def _evaluate_condition(self, condition: str, context: dict) -> bool:
        """
        评估条件表达式

        使用纯 AST 解释器，完全避免 eval() 执行
        """
        try:
            import ast
            import operator

            # 解析表达式为AST
            try:
                tree = ast.parse(condition, mode="eval")
            except SyntaxError as e:
                _log.error(f"Invalid condition syntax: {condition} - {e}")
                return False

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
                    elif node.id in ('True', 'False', 'None'):
                        return {'True': True, 'False': False, 'None': None}[node.id]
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
                    for op, comparator in zip(node.ops, node.comparators, strict=False):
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
                    raise ValueError("Function calls are not allowed in conditions")
                elif isinstance(node, ast.Attribute):
                    raise ValueError("Attribute access is not allowed in conditions")
                elif isinstance(node, ast.Subscript):
                    raise ValueError("Subscript access is not allowed in conditions")
                else:
                    raise ValueError(f"Unsupported expression type: {type(node).__name__}")

            result = _eval_node(tree.body)
            return bool(result)

        except Exception as e:  # noqa: BLE001
            _log.error(f"Failed to evaluate condition: {e}")
            return False
        """
        从路径提取层级

        例如：D_Execution -> L4
        """
        if "Z-Microkernel" in path or "Z_Core" in path:
            return "L3"
        if "Z-Spore" in path:
            return "L1"
        if "D_" in path:
            return "L4"
        return "L4"

    def _record_violation(self, result: ValidationResult) -> None:
        """记录违规"""
        with self._lock:
            result.details["timestamp"] = datetime.now()
            self._violations.append(result)

            # 限制历史记录数量
            if len(self._violations) > 10000:
                self._violations = self._violations[-5000:]

            _log.warning(f"Membrane violation recorded: {result.constraint_id} - {result.message}")
