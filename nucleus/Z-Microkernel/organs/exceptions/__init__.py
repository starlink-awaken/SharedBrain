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

from .exceptions import (
    # 基础类型
    SharedBrainException,
    ErrorContext,
    ErrorSeverity,
    ErrorCategory,

    # Architecture Exceptions
    ArchitectureException,
    LayerViolationException,
    MembraneException,
    ProtocolException,
    RuleViolationException,

    # Resource Exceptions
    ResourceException,
    InsufficientEnergyError,
    QueueFullError,
    StorageException,
    DiskQuotaExceededError,
    SessionStorageError,
    LockException,
    OptimisticLockError,
    WorkerLockError,
    StarvationError,

    # Security Exceptions
    SecurityException,
    AuthorizationError,
    PermissionException,
    SandboxSecurityError,

    # Validation Exceptions
    ValidationException,
    URIException,
    URIFormatError,
    URISchemaViolation,
    URIParseError,
    ValidationError,
    SchemaViolationException,

    # Execution Exceptions
    ExecutionException,
    WorkerException,
    TaskException,
    SchedulerException,
    MappingError,

    # Communication Exceptions
    CommunicationException,
    A2AProtocolError,
    MessageDeliveryError,
    RoutingException,

    # Lifecycle Exceptions
    LifecycleException,
    InitializationError,
    ShutdownError,
    StateTransitionError,
)

from .error_handler import (
    ErrorHandler,
    ErrorResponse,
    RecoveryStatus,
    RecoveryResult,
)

from .error_boundary import (
    ErrorBoundary,
    Result,
    get_boundary,
    boundary,
    error_from_exception,
)

from .exception_factory import (
    ExceptionFactory,
)

__all__ = [
    # 基础类型
    'SharedBrainException',
    'ErrorContext',
    'ErrorSeverity',
    'ErrorCategory',

    # Architecture Exceptions
    'ArchitectureException',
    'LayerViolationException',
    'MembraneException',
    'ProtocolException',
    'RuleViolationException',

    # Resource Exceptions
    'ResourceException',
    'InsufficientEnergyError',
    'QueueFullError',
    'StorageException',
    'DiskQuotaExceededError',
    'SessionStorageError',
    'LockException',
    'OptimisticLockError',
    'WorkerLockError',
    'StarvationError',

    # Security Exceptions
    'SecurityException',
    'AuthorizationError',
    'PermissionException',
    'SandboxSecurityError',

    # Validation Exceptions
    'ValidationException',
    'URIException',
    'URIFormatError',
    'URISchemaViolation',
    'URIParseError',
    'ValidationError',
    'SchemaViolationException',

    # Execution Exceptions
    'ExecutionException',
    'WorkerException',
    'TaskException',
    'SchedulerException',
    'MappingError',

    # Communication Exceptions
    'CommunicationException',
    'A2AProtocolError',
    'MessageDeliveryError',
    'RoutingException',

    # Lifecycle Exceptions
    'LifecycleException',
    'InitializationError',
    'ShutdownError',
    'StateTransitionError',

    # Error Handler
    'ErrorHandler',
    'ErrorResponse',
    'RecoveryStatus',
    'RecoveryResult',

    # Error Boundary
    'ErrorBoundary',
    'Result',
    'get_boundary',
    'boundary',
    'error_from_exception',

    # Exception Factory
    'ExceptionFactory',
]
