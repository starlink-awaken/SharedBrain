from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for __init__.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================


"""
nucleus.exceptions - SharedBrain 统一异常体系

提供统一的异常层次结构、错误处理器和错误边界。

快速使用:
    >>> from nucleus.exceptions import (
    ...     InsufficientEnergyError,
    ...     AuthorizationError,
    ...     ExceptionFactory,
    ...     ErrorHandler,
    ...     ErrorBoundary,
    ...     boundary,
    ...     Result
    ... )
    >>>
    >>> # 使用工厂创建异常
    >>> raise ExceptionFactory.insufficient_energy("Need {need} EU", need=100)
    >>>
    >>> # 使用错误边界
    >>> @boundary("my_module")
    ... def my_function():
    ...     return "success"
"""

from .error_boundary import (
    ErrorBoundary,
    Result,
    boundary,
    error_from_exception,
    get_boundary,
)
from .error_handler import (
    ErrorHandler,
    ErrorResponse,
    RecoveryResult,
    RecoveryStatus,
)
from .exception_factory import (
    ExceptionFactory,
)
from .exceptions import (
    A2AProtocolError,
    # Architecture Exceptions
    ArchitectureException,
    AuthorizationError,
    # Communication Exceptions
    CommunicationException,
    DiskQuotaExceededError,
    ErrorCategory,
    ErrorContext,
    ErrorSeverity,
    # Execution Exceptions
    ExecutionException,
    InitializationError,
    InsufficientEnergyError,
    LayerViolationException,
    # Lifecycle Exceptions
    LifecycleException,
    LockException,
    MappingError,
    MembraneException,
    MessageDeliveryError,
    OptimisticLockError,
    PermissionException,
    ProtocolException,
    QueueFullError,
    # Resource Exceptions
    ResourceException,
    RoutingException,
    RuleViolationException,
    SandboxSecurityError,
    SchedulerException,
    SchemaViolationException,
    # Security Exceptions
    SecurityException,
    SessionStorageError,
    # 基础类型
    SharedBrainException,
    ShutdownError,
    StarvationError,
    StateTransitionError,
    StorageException,
    TaskException,
    URIException,
    URIFormatError,
    URIParseError,
    URISchemaViolation,
    ValidationError,
    # Validation Exceptions
    ValidationException,
    WorkerException,
    WorkerLockError,
)

__all__ = [
    # 基础类型
    "SharedBrainException",
    "ErrorContext",
    "ErrorSeverity",
    "ErrorCategory",
    # Architecture Exceptions
    "ArchitectureException",
    "LayerViolationException",
    "MembraneException",
    "ProtocolException",
    "RuleViolationException",
    # Resource Exceptions
    "ResourceException",
    "InsufficientEnergyError",
    "QueueFullError",
    "StorageException",
    "DiskQuotaExceededError",
    "SessionStorageError",
    "LockException",
    "OptimisticLockError",
    "WorkerLockError",
    "StarvationError",
    # Security Exceptions
    "SecurityException",
    "AuthorizationError",
    "PermissionException",
    "SandboxSecurityError",
    # Validation Exceptions
    "ValidationException",
    "URIException",
    "URIFormatError",
    "URISchemaViolation",
    "URIParseError",
    "ValidationError",
    "SchemaViolationException",
    # Execution Exceptions
    "ExecutionException",
    "WorkerException",
    "TaskException",
    "SchedulerException",
    "MappingError",
    # Communication Exceptions
    "CommunicationException",
    "A2AProtocolError",
    "MessageDeliveryError",
    "RoutingException",
    # Lifecycle Exceptions
    "LifecycleException",
    "InitializationError",
    "ShutdownError",
    "StateTransitionError",
    # Error Handler
    "ErrorHandler",
    "ErrorResponse",
    "RecoveryStatus",
    "RecoveryResult",
    # Error Boundary
    "ErrorBoundary",
    "Result",
    "get_boundary",
    "boundary",
    "error_from_exception",
    # Exception Factory
    "ExceptionFactory",
]
