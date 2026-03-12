from __future__ import annotations

"""
---
Type: Gene
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L0
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for exceptions.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Exceptions ≡ Module
# 内涵 ≝ {Exceptions}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Exceptions)}
# 功能 ⊢ {Init_Exceptions, Execute_Exceptions, Validate_Exceptions}
# =============================================================================


"""
Membrane 异常定义

本模块定义了 Membrane 运行时验证相关的异常类：
- MembraneException: 基类异常
- MembraneViolationError: 违反膜规范异常
- ConstraintViolationError: 约束违反异常
- TriggerExecutionError: 触发器执行异常
- InvalidSpecError: 无效规范异常
"""


class MembraneException(Exception):
    """Membrane 相关异常的基类"""

    pass


class MembraneViolationError(MembraneException):
    """
    违反膜规范异常

    当操作违反 Membrane 约束时抛出此异常
    """

    def __init__(
        self, message: str, constraint_id: str = None, severity: str = "error", details: dict = None
    ):
        super().__init__(message)
        self.constraint_id = constraint_id
        self.severity = severity
        self.details = details or {}
        self.message = message  # 添加 message 属性以兼容 str() 方法

    def __str__(self) -> str:
        return f"MembraneViolationError: {self.message} (constraint: {self.constraint_id})"


class ConstraintViolationError(MembraneViolationError):
    """
    约束违反异常

    当特定约束检查失败时抛出此异常
    """

    def __init__(
        self, constraint_id: str, constraint_name: str, message: str, details: dict = None
    ):
        super().__init__(
            message=message, constraint_id=constraint_id, severity="error", details=details or {}
        )
        self.constraint_name = constraint_name

    def __str__(self) -> str:
        return (
            f"ConstraintViolationError: {self.constraint_name} "
            f"({self.constraint_id}): {self.message}"
        )


class TriggerExecutionError(MembraneException):
    """
    触发器执行异常

    当触发器执行失败时抛出此异常
    """

    def __init__(self, trigger_id: str, message: str, cause: Exception = None):
        super().__init__(f"Trigger {trigger_id} failed: {message}")
        self.trigger_id = trigger_id
        self.cause = cause

    def __str__(self) -> str:
        return f"TriggerExecutionError: {self.trigger_id}: {super().__str__()}"


class InvalidSpecError(MembraneException):
    """
    无效规范异常

    当 Membrane 规范文件格式不正确或内容无效时抛出此异常
    """

    def __init__(self, spec_path: str, message: str):
        super().__init__(f"Invalid spec at {spec_path}: {message}")
        self.spec_path = spec_path

    def __str__(self) -> str:
        return f"InvalidSpecError: {self.spec_path}: {super().__str__()}"


class AccessDeniedError(MembraneViolationError):
    """
    访问拒绝异常

    当操作被访问控制规则拒绝时抛出此异常
    """

    def __init__(self, source: str, target: str, reason: str):
        super().__init__(
            message=f"Access denied from {source} to {target}: {reason}",
            constraint_id="ACCESS_CONTROL",
            severity="error",
            details={"source": source, "target": target, "reason": reason},
        )


class ResourceLimitExceededError(MembraneViolationError):
    """
    资源超限异常

    当操作超出资源限制时抛出此异常
    """

    def __init__(self, resource_type: str, current_value: float, limit: float):
        super().__init__(
            message=f"Resource limit exceeded: {resource_type} " f"({current_value} > {limit})",
            constraint_id="RESOURCE_LIMIT",
            severity="error",
            details={
                "resource_type": resource_type,
                "current_value": current_value,
                "limit": limit,
            },
        )
