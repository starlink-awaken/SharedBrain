from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for exceptions.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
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
SharedBrain 统一异常体系

所有自定义异常必须继承自 SharedBrainException。
异常命名规则:
- 架构/协议/规则类违规使用 Exception 后缀
- 资源/操作类错误使用 Error 后缀
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

_log = logging.getLogger(__name__)


class ErrorSeverity(Enum):
    """错误严重程度"""

    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"
    FATAL = "fatal"


class ErrorCategory(Enum):
    """错误类别"""

    ARCHITECTURE = "architecture"
    RESOURCE = "resource"
    SECURITY = "security"
    VALIDATION = "validation"
    EXECUTION = "execution"
    COMMUNICATION = "communication"
    LIFECYCLE = "lifecycle"


@dataclass
class ErrorContext:
    """
    错误上下文信息

    所有异常必须携带结构化上下文。
    """

    timestamp: datetime
    component: str
    operation: str
    severity: ErrorSeverity
    category: ErrorCategory
    error_code: str
    details: dict[str, Any] = field(default_factory=dict)
    correlation_id: str | None = None
    causation_id: str | None = None

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp.isoformat(),
            "component": self.component,
            "operation": self.operation,
            "severity": self.severity.value,
            "category": self.category.value,
            "error_code": self.error_code,
            "details": self.details,
            "correlation_id": self.correlation_id,
            "causation_id": self.causation_id,
        }

    def with_context(self, **kwargs) -> ErrorContext:
        """链式添加上下文，返回新的 ErrorContext 实例"""
        new_details = {**self.details, **kwargs}
        return ErrorContext(
            timestamp=self.timestamp,
            component=self.component,
            operation=self.operation,
            severity=self.severity,
            category=self.category,
            error_code=self.error_code,
            details=new_details,
            correlation_id=self.correlation_id,
            causation_id=self.causation_id,
        )


class SharedBrainException(Exception):
    """
    SharedBrain 所有异常的基类

    所有自定义异常必须直接或间接继承此类。

    使用示例:
        >>> try:
        ...     validate_uri(uri)
        ... except SharedBrainException as e:
        ...     logger.error(f"Error: {e}", extra={'context': e.context})

    Attributes:
        message: 人类可读的错误消息
        context: 结构化错误上下文
        cause: 原始异常（如果有）
    """

    def __init__(self, message: str, context: ErrorContext = None, cause: Exception | None = None):
        super().__init__(message)
        self.message = message
        self.cause = cause
        self._error_code = self.__class__.__name__.upper()
        self.context = context or self._default_context()

    def _default_context(self) -> ErrorContext:
        """默认上下文 - 子类可重写"""
        return ErrorContext(
            timestamp=datetime.now(),
            component=self.__class__.__module__,
            operation="unknown",
            severity=ErrorSeverity.ERROR,
            category=ErrorCategory.ARCHITECTURE,
            error_code=self._error_code,
        )

    def with_context(self, **kwargs) -> SharedBrainException:
        """链式添加上下文"""
        for key, value in kwargs.items():
            self.context.details[key] = value
        return self

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "type": self.__class__.__name__,
            "message": self.message,
            "context": self.context.to_dict(),
            "cause": str(self.cause) if self.cause else None,
        }

    def __str__(self) -> str:
        return f"[{self.context.error_code}] {self.message}"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.message!r}, context={self.context})"


# =============================================================================
# Architecture Exceptions - 架构层异常
# =============================================================================


class ArchitectureException(SharedBrainException):
    """架构层异常基类"""

    def _default_context(self) -> ErrorContext:
        return ErrorContext(
            timestamp=datetime.now(),
            component=self.__class__.__module__,
            operation="architecture_check",
            severity=ErrorSeverity.ERROR,
            category=ErrorCategory.ARCHITECTURE,
            error_code=f"ARCH_{self.__class__.__name__.upper().replace('EXCEPTION', '')}",
        )


class LayerViolationException(ArchitectureException):
    """
    层级违规异常

    当操作违反 L0-L4 架构分层约束时抛出。

    使用示例:
        >>> if actor_layer > target_layer:
        ...     raise LayerViolationException(
        ...         f"Layer {actor_layer} cannot access Layer {target_layer}",
        ...         context=ErrorContext(...).with_context(
        ...             actor_layer=actor_layer,
        ...             target_layer=target_layer
        ...         )
        ...     )
    """

    pass


class MembraneException(ArchitectureException):
    """
    膜协议违规异常

    当操作违反 Membrane Protocol 时抛出。

    使用示例:
        >>> if not membrane.validate_crossing(entity):
        ...     raise MembraneException(
        ...         f"Entity {entity} cannot cross membrane",
        ...         context=ErrorContext(...).with_context(
        ...             entity=entity,
        ...             membrane=membrane.name
        ...         )
        ...     )
    """

    pass


class ProtocolException(ArchitectureException):
    """
    协议违规异常

    当操作违反系统协议（如 Symphony Protocol）时抛出。
    """

    pass


class RuleViolationException(ArchitectureException):
    """
    规则违规异常

    当操作违反 DNA 公理或治理规则时抛出。
    """

    def _default_context(self) -> ErrorContext:
        return ErrorContext(
            timestamp=datetime.now(),
            component=self.__class__.__module__,
            operation="rule_check",
            severity=ErrorSeverity.CRITICAL,
            category=ErrorCategory.ARCHITECTURE,
            error_code=f"RULE_{self.__class__.__name__.upper().replace('EXCEPTION', '')}",
        )


# =============================================================================
# Resource Exceptions - 资源层异常
# =============================================================================


class ResourceException(SharedBrainException):
    """资源层异常基类"""

    def _default_context(self) -> ErrorContext:
        return ErrorContext(
            timestamp=datetime.now(),
            component=self.__class__.__module__,
            operation="resource_operation",
            severity=ErrorSeverity.ERROR,
            category=ErrorCategory.RESOURCE,
            error_code=f"RES_{self.__class__.__name__.upper().replace('EXCEPTION', '')}",
        )


class InsufficientEnergyError(ResourceException):
    """
    能量不足错误

    当 EU 余额不足以执行操作时抛出。

    使用示例:
        >>> if balance < required:
        ...     raise InsufficientEnergyError(
        ...         f"Insufficient energy: {balance} < {required}",
        ...         context=ErrorContext(...).with_context(
        ...             balance=balance,
        ...             required=required,
        ...             operation=operation
        ...         )
        ...     )
    """

    pass


class QueueFullError(ResourceException):
    """
    队列满错误

    当队列达到容量上限时抛出。
    """

    pass


class StorageException(ResourceException):
    """存储异常基类"""

    pass


class DiskQuotaExceededError(StorageException):
    """磁盘配额超限错误"""

    pass


class SessionStorageError(StorageException):
    """会话存储错误"""

    pass


class LockException(ResourceException):
    """锁异常基类"""

    pass


class OptimisticLockError(LockException):
    """乐观锁错误"""

    pass


class WorkerLockError(LockException):
    """工作锁错误"""

    pass


class StarvationError(ResourceException):
    """
    资源饥饿错误

    当组件长时间无法获取所需资源时抛出。
    """

    pass


# =============================================================================
# Security Exceptions - 安全层异常
# =============================================================================


class SecurityException(SharedBrainException):
    """安全层异常基类"""

    def _default_context(self) -> ErrorContext:
        return ErrorContext(
            timestamp=datetime.now(),
            component=self.__class__.__module__,
            operation="security_check",
            severity=ErrorSeverity.CRITICAL,
            category=ErrorCategory.SECURITY,
            error_code=f"SEC_{self.__class__.__name__.upper().replace('EXCEPTION', '')}",
        )


class AuthorizationError(SecurityException):
    """
    授权失败错误

    当授权检查失败时抛出。

    使用示例:
        >>> if not authorize(actor, action, target):
        ...     raise AuthorizationError(
        ...         f"{actor} not authorized to {action} on {target}",
        ...         context=ErrorContext(...).with_context(
        ...             actor=actor,
        ...             action=action,
        ...             target=target
        ...         )
        ...     )
    """

    pass


class PermissionException(SecurityException):
    """权限异常"""

    pass


class SandboxSecurityError(SecurityException):
    """沙盒安全错误"""

    pass


# =============================================================================
# Validation Exceptions - 验证层异常
# =============================================================================


class ValidationException(SharedBrainException):
    """验证层异常基类"""

    def _default_context(self) -> ErrorContext:
        return ErrorContext(
            timestamp=datetime.now(),
            component=self.__class__.__module__,
            operation="validation",
            severity=ErrorSeverity.ERROR,
            category=ErrorCategory.VALIDATION,
            error_code=f"VAL_{self.__class__.__name__.upper().replace('EXCEPTION', '')}",
        )


class URIException(ValidationException):
    """URI 异常基类"""

    def _default_context(self) -> ErrorContext:
        return ErrorContext(
            timestamp=datetime.now(),
            component=self.__class__.__module__,
            operation="uri_validation",
            severity=ErrorSeverity.ERROR,
            category=ErrorCategory.VALIDATION,
            error_code=f"URI_{self.__class__.__name__.upper().replace('EXCEPTION', '')}",
        )


class URIFormatError(URIException):
    """URI 格式错误"""

    pass


class URISchemaViolation(URIException):
    """URI Schema 违规"""

    pass


class URIParseError(URIException):
    """URI 解析错误"""

    pass


class ValidationError(ValidationException):
    """内容验证错误"""

    pass


class SchemaViolationException(ValidationException):
    """Schema 违规"""

    pass


# =============================================================================
# Execution Exceptions - 执行层异常
# =============================================================================


class ExecutionException(SharedBrainException):
    """执行层异常基类"""

    def _default_context(self) -> ErrorContext:
        return ErrorContext(
            timestamp=datetime.now(),
            component=self.__class__.__module__,
            operation="execution",
            severity=ErrorSeverity.ERROR,
            category=ErrorCategory.EXECUTION,
            error_code=f"EXEC_{self.__class__.__name__.upper().replace('EXCEPTION', '')}",
        )


class WorkerException(ExecutionException):
    """Worker 异常"""

    pass


class TaskException(ExecutionException):
    """任务异常"""

    pass


class SchedulerException(ExecutionException):
    """调度异常"""

    pass


class MappingError(ExecutionException):
    """映射错误"""

    pass


# =============================================================================
# Communication Exceptions - 通讯层异常
# =============================================================================


class CommunicationException(SharedBrainException):
    """通讯层异常基类"""

    def _default_context(self) -> ErrorContext:
        return ErrorContext(
            timestamp=datetime.now(),
            component=self.__class__.__module__,
            operation="communication",
            severity=ErrorSeverity.ERROR,
            category=ErrorCategory.COMMUNICATION,
            error_code=f"COMM_{self.__class__.__name__.upper().replace('EXCEPTION', '')}",
        )


class A2AProtocolError(CommunicationException):
    """A2A 协议错误"""

    pass


class MessageDeliveryError(CommunicationException):
    """消息投递错误"""

    pass


class RoutingException(CommunicationException):
    """路由异常"""

    pass


# =============================================================================
# Lifecycle Exceptions - 生命周期异常
# =============================================================================


class LifecycleException(SharedBrainException):
    """生命周期异常基类"""

    def _default_context(self) -> ErrorContext:
        return ErrorContext(
            timestamp=datetime.now(),
            component=self.__class__.__module__,
            operation="lifecycle",
            severity=ErrorSeverity.ERROR,
            category=ErrorCategory.LIFECYCLE,
            error_code=f"LC_{self.__class__.__name__.upper().replace('EXCEPTION', '')}",
        )


class InitializationError(LifecycleException):
    """初始化错误"""

    pass


class ShutdownError(LifecycleException):
    """关闭错误"""

    pass


class StateTransitionError(LifecycleException):
    """状态转换错误"""

    pass
