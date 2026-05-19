from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Error Handler ≡ Handler
# 内涵 ≝ {Error, Handler}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ErrorHandler)}
# 功能 ⊢ {Error_Handler, Init_Error, Validate_Handler}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""
统一错误处理器 - 集成错误分类和结构化日志

提供标准化的错误处理流程，确保所有错误都被正确分类、记录和报告。
"""
import logging
from datetime import UTC, datetime
from types import TracebackType

from .error_classifier import ErrorCategory, ErrorClassifier
from .logging import get_logger

# 获取结构化日志记录器
_logger = get_logger(__name__)
ErrorContextData = dict[str, object]
ErrorResult = dict[str, object]


class ErrorHandler:
    """
    统一错误处理器

    集成错误分类和结构化日志，提供标准化的错误处理流程。
    确保所有错误都被正确分类、记录和报告。
    """

    def __init__(self, component_name: str) -> None:
        """
        初始化错误处理器

        Args:
            component_name: 组件名称（用于日志上下文）
        """
        self.component_name = component_name
        self.classifier = ErrorClassifier()
        self._error_counts: dict[ErrorCategory, int] = dict.fromkeys(ErrorCategory, 0)

    def handle_error(
        self,
        error: Exception,
        context: ErrorContextData | None = None,
        source_id: str | None = None,
        log_level: int = logging.ERROR,
    ) -> ErrorResult:
        """
        统一错误处理入口

        Args:
            error: 异常对象
            context: 额外上下文信息
            source_id: 数据源ID（如果有）
            log_level: 日志级别

        Returns:
            包含错误分类和处理建议的字典
        """
        # 分类错误
        category = self.classifier.classify(error)
        self._error_counts[category] += 1

        # 获取恢复建议
        recovery_action = self.classifier.get_recovery_action(category)
        is_retryable = self.classifier.should_retry(category)

        # 构建日志上下文
        log_context = {
            "component": self.component_name,
            "error_category": category.value,
            "error_type": type(error).__name__,
            "error_message": str(error),
            "retryable": is_retryable,
            "recovery_action": recovery_action,
            "timestamp": datetime.now(UTC).isoformat(),
        }

        if context:
            log_context.update(context)

        if source_id:
            log_context["source_id"] = source_id

        # 根据错误类型选择日志级别
        if category in (ErrorCategory.TRANSIENT, ErrorCategory.RATE_LIMIT):
            _logger.warning(
                f"Retryable error in {self.component_name}: {category.value} - {recovery_action}",
                context=log_context,
            )
        elif category == ErrorCategory.VALIDATION_ERROR:
            _logger.warning(
                f"Validation error in {self.component_name}: {type(error).__name__}", context=log_context
            )
        else:
            _logger.error(
                f"Non-retryable error in {self.component_name}: {category.value}",
                context=log_context,
                exc_info=error,
            )

        # 返回错误处理结果
        return {
            "category": category,
            "retryable": is_retryable,
            "action": recovery_action,
            "context": log_context,
        }

    def log_harvest_start(self, source_id: str, priority: str = "normal") -> None:
        """记录收割开始"""
        _logger.harvest_started(source_id, priority)

    def log_harvest_success(self, source_id: str, items_count: int, duration_ms: float) -> None:
        """记录收割成功"""
        _logger.harvest_completed(source_id, items_count, duration_ms)

    def log_harvest_failure(self, source_id: str, error: Exception) -> None:
        """记录收割失败"""
        result = self.handle_error(error, source_id=source_id)
        _logger.harvest_failed(source_id, str(error), result["category"].value)

    def log_quality_gate_rejection(self, source_id: str, score: float, reason: str) -> None:
        """记录质量门控拒绝"""
        _logger.quality_gate_rejected(source_id, score, reason)

    def log_checkpoint_saved(self, source_id: str, step: str) -> None:
        """记录检查点保存"""
        _logger.checkpoint_saved(source_id, step)

    def log_rate_limit_exceeded(self, source_id: str, retry_after: int | None = None) -> None:
        """记录速率限制"""
        _logger.rate_limit_exceeded(source_id, retry_after)

    def get_error_statistics(self) -> dict[str, int]:
        """获取错误统计"""
        return {category.value: count for category, count in self._error_counts.items()}

    def reset_error_statistics(self) -> None:
        """重置错误统计"""
        self._error_counts = dict.fromkeys(ErrorCategory, 0)


def create_error_handler(component_name: str) -> ErrorHandler:
    """
    创建错误处理器实例

    Args:
        component_name: 组件名称

    Returns:
        ErrorHandler实例
    """
    return ErrorHandler(component_name)


# 便捷函数：快速处理异常
def handle_exception(
    error: Exception,
    component: str,
    context: ErrorContextData | None = None,
    source_id: str | None = None,
) -> ErrorResult:
    """
    快速处理异常的便捷函数

    Args:
        error: 异常对象
        component: 组件名称
        context: 额外上下文
        source_id: 数据源ID

    Returns:
        错误处理结果字典
    """
    handler = create_error_handler(component)
    return handler.handle_error(error, context, source_id)


# 上下文管理器：自动处理异常
class ErrorContext:
    """
    错误上下文管理器

    自动捕获和处理异常，确保错误被正确记录和分类。
    """

    def __init__(
        self,
        component_name: str,
        context: ErrorContextData | None = None,
        source_id: str | None = None,
        reraise: bool = False,
    ) -> None:
        """
        初始化错误上下文

        Args:
            component_name: 组件名称
            context: 额外上下文
            source_id: 数据源ID
            reraise: 是否重新抛出异常
        """
        self.component_name = component_name
        self.context = context or {}
        self.source_id = source_id
        self.reraise = reraise
        self.handler = create_error_handler(component_name)
        self.error_occurred = False
        self.error_result = None

    def __enter__(self) -> ErrorContext:
        """进入上下文"""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> bool:
        """退出上下文"""
        if exc_type is not None:
            self.error_occurred = True
            error = exc_val

            # 处理错误
            self.error_result = self.handler.handle_error(
                error, context=self.context, source_id=self.source_id
            )

            # 根据配置决定是否重新抛出
            if not self.reraise:
                return True  # 抑制异常

        return False  # 不抑制异常

    def get_error_result(self) -> ErrorResult | None:
        """获取错误处理结果"""
        return self.error_result
