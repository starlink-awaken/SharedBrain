from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for error_handler.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Error Handler ≡ Handler
# 内涵 ≝ {Error, Handler}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ErrorHandler)}
# 功能 ⊢ {Error_Handler, Init_Error, Validate_Handler}
# =============================================================================


"""错误处理器核心实现"""

import logging
import traceback
import uuid
from collections import defaultdict
from collections.abc import Callable
from datetime import datetime

from .exceptions import (
    ErrorCategory,
    ErrorSeverity,
    InsufficientEnergyError,
    OptimisticLockError,
    QueueFullError,
    SharedBrainException,
)


class RecoveryStatus:
    """恢复状态"""

    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"
    NOT_ATTEMPTED = "not_attempted"


class RecoveryResult:
    """
    恢复操作结果
    """

    def __init__(
        self,
        status: str,
        message: str,
        actions_taken: list = None,
        remaining_issues: list = None,
        retry_after: float | None = None,
    ):
        self.status = status
        self.message = message
        self.actions_taken = actions_taken or []
        self.remaining_issues = remaining_issues or []
        self.retry_after = retry_after

    @property
    def is_success(self) -> bool:
        return self.status == RecoveryStatus.SUCCESS

    @property
    def can_retry(self) -> bool:
        return self.status == RecoveryStatus.FAILED and self.retry_after is not None


class ErrorResponse:
    """
    标准化错误响应

    用于 API 返回和错误日志记录。
    """

    def __init__(
        self,
        error_id: str,
        error_code: str,
        error_type: str,
        message: str,
        timestamp: datetime,
        severity: ErrorSeverity,
        category: ErrorCategory,
        component: str,
        operation: str,
        details: dict = None,
        recovery_suggestions: list = None,
        correlation_id: str = None,
        stack_trace: str = None,
    ):
        self.error_id = error_id
        self.error_code = error_code
        self.error_type = error_type
        self.message = message
        self.timestamp = timestamp
        self.severity = severity
        self.category = category
        self.component = component
        self.operation = operation
        self.details = details or {}
        self.recovery_suggestions = recovery_suggestions or []
        self.correlation_id = correlation_id
        self.stack_trace = stack_trace

    def to_dict(self, *, include_stack_trace: bool = False) -> dict:
        """Serialize to a dictionary for API responses or logging.

        Args:
            include_stack_trace: Whether to include the raw stack trace.
                Set to True only for internal logging, never for external APIs.
        """
        result = {
            "error_id": self.error_id,
            "error_code": self.error_code,
            "error_type": self.error_type,
            "message": self.message,
            "timestamp": self.timestamp.isoformat(),
            "severity": self.severity.value,
            "category": self.category.value,
            "component": self.component,
            "operation": self.operation,
            "details": self.details,
            "recovery_suggestions": self.recovery_suggestions,
            "correlation_id": self.correlation_id,
        }
        if include_stack_trace:
            result["stack_trace"] = self.stack_trace
        return result

    def to_json(self, **kwargs) -> str:
        import json

        return json.dumps(self.to_dict(**kwargs), indent=2)


class ErrorHandler:
    """
    统一错误处理器

    职责:
    - 处理异常并生成标准化响应
    - 尝试自动恢复
    - 记录结构化日志
    - 触发告警（如需要）

    使用示例:
        >>> handler = ErrorHandler()
        >>> try:
        ...     risky_operation()
        ... except SharedBrainException as e:
        ...     response = handler.handle(e)
        ...     logger.error(response.message)
    """

    def __init__(self, logger: logging.Logger | None = None):
        self._logger = logger or logging.getLogger(__name__)
        self._recovery_strategies: dict[type, Callable] = {}
        self._error_counts: dict[str, int] = defaultdict(int)
        self._alert_threshold = 10  # 10 次错误后告警

        # 注册默认恢复策略
        self._register_default_strategies()

    def handle(self, exception: SharedBrainException) -> ErrorResponse:
        """
        处理异常并生成错误响应

        Args:
            exception: 待处理的异常

        Returns:
            ErrorResponse: 标准化错误响应
        """
        # 生成错误 ID
        error_id = str(uuid.uuid4())

        # 记录错误计数
        error_code = exception.context.error_code
        self._error_counts[error_code] += 1

        # 检查是否需要告警
        if self._error_counts[error_code] >= self._alert_threshold:
            self._trigger_alert(exception, error_code)
            self._error_counts[error_code] = 0  # 重置计数

        # 记录日志
        self._log_exception(exception, error_id)

        # 生成响应
        response = self._create_response(exception, error_id)

        # 尝试恢复
        recovery_result = self.recover(exception)
        if recovery_result.is_success:
            response.recovery_suggestions.append("Auto-recovery successful")

        return response

    def recover(self, exception: SharedBrainException) -> RecoveryResult:
        """
        尝试恢复异常

        Args:
            exception: 待恢复的异常

        Returns:
            RecoveryResult: 恢复结果
        """
        # 查找恢复策略
        exc_type = type(exception)
        strategy = self._recovery_strategies.get(exc_type)

        if not strategy:
            # 尝试查找父类策略
            for exc_class in exc_type.__mro__:
                if exc_class in self._recovery_strategies:
                    strategy = self._recovery_strategies[exc_class]
                    break

        if not strategy:
            return RecoveryResult(
                status=RecoveryStatus.NOT_ATTEMPTED,
                message=f"No recovery strategy for {exc_type.__name__}",
            )

        try:
            return strategy(exception)
        except Exception as recovery_error:  # noqa: BLE001
            return RecoveryResult(
                status=RecoveryStatus.FAILED,
                message=f"Recovery failed: {str(recovery_error)}",
                actions_taken=[],
                remaining_issues=[str(recovery_error)],
            )

    def log(self, exception: SharedBrainException, context: dict = None):
        """
        记录异常日志

        Args:
            exception: 待记录的异常
            context: 额外上下文
        """
        log_context = {
            "error_code": exception.context.error_code,
            "component": exception.context.component,
            "operation": exception.context.operation,
            "severity": exception.context.severity.value,
            **(context or {}),
        }

        log_method = self._get_log_method(exception.context.severity)
        log_method(f"[{exception.context.error_code}] {exception.message}", extra=log_context)

        if exception.cause:
            log_method(f"Caused by: {exception.cause}", extra=log_context)

    def register_recovery_strategy(
        self, exception_type: type, strategy: Callable[[SharedBrainException], RecoveryResult]
    ):
        """
        注册恢复策略

        Args:
            exception_type: 异常类型
            strategy: 恢复策略函数
        """
        self._recovery_strategies[exception_type] = strategy

    def _register_default_strategies(self):
        """注册默认恢复策略"""

        # QueueFullError 恢复策略 - 等待后重试
        def recover_queue_full(exc: SharedBrainException) -> RecoveryResult:
            return RecoveryResult(
                status=RecoveryStatus.PARTIAL,
                message="Queue is full, retry after delay",
                actions_taken=["Scheduled retry"],
                retry_after=5.0,  # 5 秒后重试
            )

        self.register_recovery_strategy(QueueFullError, recover_queue_full)

        # InsufficientEnergyError 恢复策略 - 触发能量补充
        def recover_insufficient_energy(exc: SharedBrainException) -> RecoveryResult:
            return RecoveryResult(
                status=RecoveryStatus.PARTIAL,
                message="Insufficient energy, requesting allocation",
                actions_taken=["Triggered energy allocation request"],
                retry_after=10.0,
            )

        self.register_recovery_strategy(InsufficientEnergyError, recover_insufficient_energy)

        # OptimisticLockError 恢复策略 - 重试获取最新状态
        def recover_optimistic_lock(exc: SharedBrainException) -> RecoveryResult:
            return RecoveryResult(
                status=RecoveryStatus.PARTIAL,
                message="Optimistic lock failed, retry with fresh state",
                actions_taken=["Refreshed state", "Scheduled retry"],
                retry_after=1.0,
            )

        self.register_recovery_strategy(OptimisticLockError, recover_optimistic_lock)

    def _create_response(self, exception: SharedBrainException, error_id: str) -> ErrorResponse:
        """创建错误响应"""
        return ErrorResponse(
            error_id=error_id,
            error_code=exception.context.error_code,
            error_type=exception.__class__.__name__,
            message=exception.message,
            timestamp=datetime.now(),
            severity=exception.context.severity,
            category=exception.context.category,
            component=exception.context.component,
            operation=exception.context.operation,
            details=exception.context.details,
            correlation_id=exception.context.correlation_id,
            stack_trace=traceback.format_exc() if exception.cause else None,
        )

    def _log_exception(self, exception: SharedBrainException, error_id: str):
        """记录异常"""
        extra = {
            "error_id": error_id,
            "error_code": exception.context.error_code,
            "component": exception.context.component,
            "operation": exception.context.operation,
            "severity": exception.context.severity.value,
        }

        if exception.context.severity == ErrorSeverity.CRITICAL:
            self._logger.critical(
                f"[{error_id}] {exception.context.error_code}: {exception.message}",
                extra=extra,
                exc_info=True,
            )
        elif exception.context.severity == ErrorSeverity.ERROR:
            self._logger.error(
                f"[{error_id}] {exception.context.error_code}: {exception.message}",
                extra=extra,
                exc_info=True,
            )
        else:
            self._logger.warning(
                f"[{error_id}] {exception.context.error_code}: {exception.message}", extra=extra
            )

    def _get_log_method(self, severity: ErrorSeverity) -> Callable:
        """获取日志方法"""
        methods = {
            ErrorSeverity.DEBUG: self._logger.debug,
            ErrorSeverity.INFO: self._logger.info,
            ErrorSeverity.WARNING: self._logger.warning,
            ErrorSeverity.ERROR: self._logger.error,
            ErrorSeverity.CRITICAL: self._logger.critical,
            ErrorSeverity.FATAL: getattr(self._logger, "fatal", self._logger.error),
        }
        return methods.get(severity, self._logger.error)

    def _trigger_alert(self, exception: SharedBrainException, error_code: str):
        """触发告警"""
        self._logger.critical(
            f"ALERT: Error threshold exceeded for {error_code}",
            extra={
                "alert_type": "error_threshold",
                "error_code": error_code,
                "exception_type": exception.__class__.__name__,
            },
        )
        # 这里可以集成外部告警系统（如 PagerDuty, Slack 等）
