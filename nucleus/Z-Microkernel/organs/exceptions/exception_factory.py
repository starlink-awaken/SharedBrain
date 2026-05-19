from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for exception_factory.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Exception Factory ≡ Module
# 内涵 ≝ {Exception, Factory}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ExceptionFactory)}
# 功能 ⊢ {Exception_Factory, Init_Exception, Validate_Factory}
# =============================================================================


"""异常工厂 - 简化异常创建"""

from typing import Any

from .exceptions import (
    A2AProtocolError,
    AuthorizationError,
    DiskQuotaExceededError,
    InitializationError,
    InsufficientEnergyError,
    LayerViolationException,
    MembraneException,
    ProtocolException,
    QueueFullError,
    RuleViolationException,
    SandboxSecurityError,
    SharedBrainException,
    TaskException,
    URIFormatError,
    URISchemaViolation,
    ValidationError,
    WorkerException,
)


class ExceptionFactory:
    """
    异常工厂

    提供便捷方法创建标准化的异常。

    使用示例:
        >>> from nucleus.exceptions import ExceptionFactory as EF
        >>> raise EF.uri_format("Invalid URI: {uri}", uri=uri)
        >>> raise EF.insufficient_energy("Need {need} EU", need=100, balance=50)
    """

    @staticmethod
    def _create(
        exception_class: type[SharedBrainException], message: str, **kwargs: Any
    ) -> SharedBrainException:
        """创建异常实例"""
        if not issubclass(exception_class, SharedBrainException):
            raise TypeError("exception_class must inherit from SharedBrainException")
        if not isinstance(message, str):
            raise TypeError("message must be a str")

        # 格式化消息
        try:
            formatted_message = message.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            formatted_message = message

        # 创建异常
        exc = exception_class(formatted_message)

        # 添加额外上下文
        if kwargs:
            exc.with_context(**kwargs)

        return exc

    # Architecture
    @staticmethod
    def layer_violation(message: str, **kwargs) -> LayerViolationException:
        return ExceptionFactory._create(LayerViolationException, message, **kwargs)

    @staticmethod
    def membrane_violation(message: str, **kwargs) -> MembraneException:
        return ExceptionFactory._create(MembraneException, message, **kwargs)

    @staticmethod
    def protocol_violation(message: str, **kwargs) -> ProtocolException:
        return ExceptionFactory._create(ProtocolException, message, **kwargs)

    @staticmethod
    def rule_violation(message: str, **kwargs) -> RuleViolationException:
        return ExceptionFactory._create(RuleViolationException, message, **kwargs)

    # Resource
    @staticmethod
    def insufficient_energy(message: str, **kwargs) -> InsufficientEnergyError:
        return ExceptionFactory._create(InsufficientEnergyError, message, **kwargs)

    @staticmethod
    def queue_full(message: str, **kwargs) -> QueueFullError:
        return ExceptionFactory._create(QueueFullError, message, **kwargs)

    @staticmethod
    def disk_quota_exceeded(message: str, **kwargs) -> DiskQuotaExceededError:
        return ExceptionFactory._create(DiskQuotaExceededError, message, **kwargs)

    # Security
    @staticmethod
    def authorization_failure(message: str, **kwargs) -> AuthorizationError:
        return ExceptionFactory._create(AuthorizationError, message, **kwargs)

    @staticmethod
    def sandbox_violation(message: str, **kwargs) -> SandboxSecurityError:
        return ExceptionFactory._create(SandboxSecurityError, message, **kwargs)

    # Validation
    @staticmethod
    def uri_format(message: str, **kwargs) -> URIFormatError:
        return ExceptionFactory._create(URIFormatError, message, **kwargs)

    @staticmethod
    def uri_schema_violation(message: str, **kwargs) -> URISchemaViolation:
        return ExceptionFactory._create(URISchemaViolation, message, **kwargs)

    @staticmethod
    def validation_error(message: str, **kwargs) -> ValidationError:
        return ExceptionFactory._create(ValidationError, message, **kwargs)

    # Execution
    @staticmethod
    def worker_error(message: str, **kwargs) -> WorkerException:
        return ExceptionFactory._create(WorkerException, message, **kwargs)

    @staticmethod
    def task_error(message: str, **kwargs) -> TaskException:
        return ExceptionFactory._create(TaskException, message, **kwargs)

    # Communication
    @staticmethod
    def a2a_error(message: str, **kwargs) -> A2AProtocolError:
        return ExceptionFactory._create(A2AProtocolError, message, **kwargs)

    # Lifecycle
    @staticmethod
    def initialization_error(message: str, **kwargs) -> InitializationError:
        return ExceptionFactory._create(InitializationError, message, **kwargs)
