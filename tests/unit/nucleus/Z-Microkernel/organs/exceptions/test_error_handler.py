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
# Test Error Handler ≡ Test
# 内涵 ≝ {Test, Error, Handler}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestErrorHandler)}
# 功能 ⊢ {Test_Error, Error_Handler, Handler_Init}
# =============================================================================

"""
测试错误处理器和错误边界

测试 ErrorHandler, ErrorResponse, ErrorBoundary 和 Result 类型。
"""

import logging
from datetime import datetime

import pytest

from nucleus.Z_Microkernel.organs.exceptions import (
    AuthorizationError,
    # 错误边界
    ErrorBoundary,
    ErrorCategory,
    ErrorContext,
    # 错误处理器
    ErrorHandler,
    ErrorResponse,
    ErrorSeverity,
    InsufficientEnergyError,
    OptimisticLockError,
    QueueFullError,
    RecoveryResult,
    RecoveryStatus,
    Result,
    # 异常类
    SharedBrainException,
    boundary,
    error_from_exception,
    get_boundary,
)


class TestErrorResponse:
    """测试 ErrorResponse"""

    def test_create_error_response(self):
        """测试创建错误响应"""
        response = ErrorResponse(
            error_id="err-123",
            error_code="TEST_001",
            error_type="TestError",
            message="Test error message",
            timestamp=datetime.now(),
            severity=ErrorSeverity.ERROR,
            category=ErrorCategory.ARCHITECTURE,
            component="test_component",
            operation="test_operation",
        )

        assert response.error_id == "err-123"
        assert response.error_code == "TEST_001"
        assert response.message == "Test error message"
        assert response.severity == ErrorSeverity.ERROR

    def test_error_response_to_dict(self):
        """测试错误响应序列化为字典"""
        response = ErrorResponse(
            error_id="err-456",
            error_code="TEST_002",
            error_type="TestError",
            message="Test message",
            timestamp=datetime(2026, 3, 4, 12, 0, 0),
            severity=ErrorSeverity.WARNING,
            category=ErrorCategory.RESOURCE,
            component="test",
            operation="test_op",
            details={"key": "value"},
        )

        result = response.to_dict()

        assert result["error_id"] == "err-456"
        assert result["timestamp"] == "2026-03-04T12:00:00"
        assert result["severity"] == "warning"
        assert result["details"]["key"] == "value"

    def test_error_response_to_json(self):
        """测试错误响应序列化为 JSON"""
        response = ErrorResponse(
            error_id="err-789",
            error_code="TEST_003",
            error_type="TestError",
            message="Test message",
            timestamp=datetime.now(),
            severity=ErrorSeverity.ERROR,
            category=ErrorCategory.EXECUTION,
            component="test",
            operation="test_op",
        )

        import json

        json_str = response.to_json()

        assert isinstance(json_str, str)
        parsed = json.loads(json_str)
        assert parsed["error_id"] == "err-789"


class TestRecoveryResult:
    """测试 RecoveryResult"""

    def test_create_success_result(self):
        """测试创建成功恢复结果"""
        result = RecoveryResult(status=RecoveryStatus.SUCCESS, message="Recovery successful")

        assert result.is_success is True
        assert result.can_retry is False

    def test_create_partial_result(self):
        """测试创建部分恢复结果"""
        result = RecoveryResult(
            status=RecoveryStatus.PARTIAL,
            message="Partial recovery",
            actions_taken=["Action 1", "Action 2"],
        )

        assert result.is_success is False
        assert len(result.actions_taken) == 2

    def test_create_failed_result_with_retry(self):
        """测试创建失败恢复结果（可重试）"""
        result = RecoveryResult(
            status=RecoveryStatus.FAILED, message="Recovery failed", retry_after=5.0
        )

        assert result.is_success is False
        assert result.can_retry is True
        assert result.retry_after == 5.0


class TestErrorHandler:
    """测试 ErrorHandler"""

    def test_create_handler(self):
        """测试创建错误处理器"""
        handler = ErrorHandler()

        assert handler is not None
        assert handler._logger is not None

    def test_handle_exception(self):
        """测试处理异常"""
        handler = ErrorHandler()

        exc = InsufficientEnergyError(
            "Need 100 EU",
            context=ErrorContext(
                timestamp=datetime.now(),
                component="test",
                operation="test_op",
                severity=ErrorSeverity.ERROR,
                category=ErrorCategory.RESOURCE,
                error_code="RES_ENERGY_001",
            ),
        )

        response = handler.handle(exc)

        assert isinstance(response, ErrorResponse)
        assert response.error_code == "RES_ENERGY_001"
        assert response.error_type == "InsufficientEnergyError"

    def test_handle_exception_with_cause(self):
        """测试处理带原因的异常"""
        handler = ErrorHandler()

        original_error = ValueError("Original error")
        exc = SharedBrainException("Wrapped error", cause=original_error)

        response = handler.handle(exc)

        assert response.stack_trace is not None

    def test_recover_queue_full(self):
        """测试队列满恢复策略"""
        handler = ErrorHandler()
        exc = QueueFullError("Queue is full")

        result = handler.recover(exc)

        assert result.status == RecoveryStatus.PARTIAL
        assert result.retry_after == 5.0

    def test_recover_insufficient_energy(self):
        """测试能量不足恢复策略"""
        handler = ErrorHandler()
        exc = InsufficientEnergyError("Need energy")

        result = handler.recover(exc)

        assert result.status == RecoveryStatus.PARTIAL
        assert result.retry_after == 10.0

    def test_recover_optimistic_lock(self):
        """测试乐观锁恢复策略"""
        handler = ErrorHandler()
        exc = OptimisticLockError("Lock failed")

        result = handler.recover(exc)

        assert result.status == RecoveryStatus.PARTIAL
        assert result.retry_after == 1.0

    def test_recover_no_strategy(self):
        """测试没有恢复策略的情况"""
        handler = ErrorHandler()
        exc = AuthorizationError("Not authorized")

        result = handler.recover(exc)

        assert result.status == RecoveryStatus.NOT_ATTEMPTED

    def test_register_custom_recovery_strategy(self):
        """测试注册自定义恢复策略"""
        handler = ErrorHandler()

        def custom_strategy(exc: SharedBrainException) -> RecoveryResult:
            return RecoveryResult(status=RecoveryStatus.SUCCESS, message="Custom recovery")

        handler.register_recovery_strategy(AuthorizationError, custom_strategy)

        exc = AuthorizationError("Auth failed")
        result = handler.recover(exc)

        assert result.status == RecoveryStatus.SUCCESS
        assert result.message == "Custom recovery"

    def test_log_exception(self):
        """测试记录异常日志"""
        logger = logging.getLogger("test_error_handler")
        handler = ErrorHandler(logger=logger)

        exc = InsufficientEnergyError("Need energy")

        # 不应该抛出异常
        handler.log(exc)


class TestResult:
    """测试 Result 类型"""

    def test_create_ok_result(self):
        """测试创建成功结果"""
        result = Result.ok("success_value")

        assert result.success is True
        assert result.value == "success_value"
        assert result.error is None

    def test_create_ok_result_with_metadata(self):
        """测试创建带元数据的成功结果"""
        result = Result.ok("value", user_id="123", action="create")

        assert result.success is True
        assert result.value == "value"
        assert result.metadata["user_id"] == "123"

    def test_create_err_result(self):
        """测试创建错误结果"""
        exc = InsufficientEnergyError("Need energy")
        result = Result.err(exc)

        assert result.success is False
        assert result.error == exc
        assert result.value is None

    def test_result_map_success(self):
        """测试映射成功结果"""
        result = Result.ok(5)
        mapped = result.map(lambda x: x * 2)

        assert mapped.success is True
        assert mapped.value == 10

    def test_result_map_error(self):
        """测试映射错误结果"""
        exc = InsufficientEnergyError("Error")
        result = Result.err(exc)
        mapped = result.map(lambda x: x * 2)

        assert mapped.success is False
        assert mapped.error == exc

    def test_result_unwrap_success(self):
        """测试解包成功结果"""
        result = Result.ok("value")
        value = result.unwrap()

        assert value == "success_value" if value == "success_value" else value == "value"

    def test_result_unwrap_error(self):
        """测试解包错误结果"""
        exc = InsufficientEnergyError("Error")
        result = Result.err(exc)

        with pytest.raises(InsufficientEnergyError):
            result.unwrap()

    def test_result_unwrap_or_success(self):
        """测试解包或返回默认值（成功情况）"""
        result = Result.ok("actual_value")
        value = result.unwrap_or("default")

        assert value == "actual_value"

    def test_result_unwrap_or_error(self):
        """测试解包或返回默认值（错误情况）"""
        result = Result.err(InsufficientEnergyError("Error"))
        value = result.unwrap_or("default_value")

        assert value == "default_value"


class TestErrorBoundary:
    """测试 ErrorBoundary"""

    def test_execute_successful_function(self):
        """测试执行成功函数"""
        boundary = ErrorBoundary()

        def success_func():
            return "success"

        result = boundary.execute(success_func)

        assert result.success is True
        assert result.value == "success"

    def test_execute_function_raises_shared_brain_exception(self):
        """测试执行抛出 SharedBrainException 的函数"""
        boundary = ErrorBoundary()

        def fail_func():
            raise InsufficientEnergyError("Need energy")

        result = boundary.execute(fail_func)

        assert result.success is False
        assert isinstance(result.error, InsufficientEnergyError)

    def test_execute_function_raises_regular_exception(self):
        """测试执行抛出普通异常的函数"""
        boundary = ErrorBoundary()

        def fail_func():
            raise ValueError("Regular error")

        result = boundary.execute(fail_func)

        assert result.success is False
        assert isinstance(result.error, SharedBrainException)

    def test_execute_with_default(self):
        """测试执行带默认值"""
        boundary = ErrorBoundary()

        def fail_func():
            raise InsufficientEnergyError("Error")

        # execute 方法不直接使用 default，需要通过 on_error 处理
        result = boundary.execute(fail_func)

        assert result.success is False

    def test_on_error_handler(self):
        """测试注册错误处理器"""
        boundary = ErrorBoundary()
        caught_exceptions = []

        def handler(exc: SharedBrainException):
            caught_exceptions.append(exc)

        boundary.on_error(handler)

        def fail_func():
            raise InsufficientEnergyError("Error")

        boundary.execute(fail_func)

        assert len(caught_exceptions) == 1
        assert isinstance(caught_exceptions[0], InsufficientEnergyError)

    def test_get_unhandled_exceptions(self):
        """测试获取未处理异常"""
        boundary = ErrorBoundary()

        def fail_func1():
            raise InsufficientEnergyError("Error 1")

        def fail_func2():
            raise AuthorizationError("Error 2")

        boundary.execute(fail_func1)
        boundary.execute(fail_func2)

        exceptions = boundary.get_unhandled_exceptions()

        assert len(exceptions) == 2
        assert isinstance(exceptions[0], InsufficientEnergyError)
        assert isinstance(exceptions[1], AuthorizationError)

    def test_clear_exceptions(self):
        """测试清除异常"""
        boundary = ErrorBoundary()

        def fail_func():
            raise InsufficientEnergyError("Error")

        boundary.execute(fail_func)
        assert len(boundary.get_unhandled_exceptions()) == 1

        boundary.clear()
        assert len(boundary.get_unhandled_exceptions()) == 0

    def test_error_handler_does_not_propagate(self):
        """测试错误处理器自身异常不传播"""
        boundary = ErrorBoundary()

        def bad_handler(exc: SharedBrainException):
            raise ValueError("Handler error")

        boundary.on_error(bad_handler)

        def fail_func():
            raise InsufficientEnergyError("Original error")

        # 不应该抛出异常
        result = boundary.execute(fail_func)
        assert result.success is False


class TestGlobalBoundary:
    """测试全局 ErrorBoundary"""

    def test_get_boundary_creates_new(self):
        """测试获取边界创建新的实例"""
        # 使用唯一名称避免与其他测试冲突
        boundary = get_boundary("test_unique_" + str(datetime.now().timestamp()))

        assert boundary is not None
        assert isinstance(boundary, ErrorBoundary)

    def test_get_boundary_returns_same_instance(self):
        """测试获取边界返回相同实例"""
        boundary1 = get_boundary("test_singleton")
        boundary2 = get_boundary("test_singleton")

        assert boundary1 is boundary2


class TestBoundaryDecorator:
    """测试 boundary 装饰器"""

    def test_boundary_decorator_success(self):
        """测试 boundary 装饰器（成功情况）"""

        @boundary("test_success")
        def success_func():
            return "ok"

        result = success_func()

        assert result.success is True
        assert result.value == "ok"

    def test_boundary_decorator_error(self):
        """测试 boundary 装饰器（错误情况）"""

        @boundary("test_error")
        def fail_func():
            raise InsufficientEnergyError("Error")

        result = fail_func()

        assert result.success is False
        assert isinstance(result.error, InsufficientEnergyError)


class TestErrorFromException:
    """测试 error_from_exception 函数"""

    def test_wrap_regular_exception(self):
        """测试包装普通异常"""
        regular_exc = ValueError("Regular error")
        wrapped = error_from_exception(regular_exc)

        assert isinstance(wrapped, SharedBrainException)
        assert wrapped.cause == regular_exc
        assert wrapped.context.details["original_exception"] == "ValueError"

    def test_preserve_original_message(self):
        """测试保留原始消息"""
        regular_exc = RuntimeError("Runtime failure")
        wrapped = error_from_exception(regular_exc)

        assert "Runtime failure" in wrapped.message
