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
# Test Exception System ≡ Test
# 内涵 ≝ {Test, Exception, System}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestExceptionSystem)}
# 功能 ⊢ {Test_Exception, Exception_System, System_Init}
# =============================================================================

"""
O10 异常体系集成测试

测试异常体系在实际使用场景中的表现。
"""

import logging
from datetime import datetime

from nucleus.Z_Microkernel.organs.exceptions import (
    AuthorizationError,
    ErrorBoundary,
    ErrorCategory,
    ErrorContext,
    ErrorHandler,
    ErrorSeverity,
    ExceptionFactory,
    # 异常类
    InsufficientEnergyError,
    LayerViolationException,
    Result,
    # 基础类型
    SharedBrainException,
    URIFormatError,
    boundary,
    get_boundary,
)


class TestExceptionSystemIntegration:
    """异常体系集成测试"""

    def test_full_exception_workflow(self):
        """测试完整的异常工作流"""
        # 1. 创建异常
        exc = ExceptionFactory.insufficient_energy(
            "Operation {op} needs {need} EU", op="compute", need=100
        )

        # 2. 验证异常类型和上下文
        assert isinstance(exc, InsufficientEnergyError)
        assert isinstance(exc, ResourceException) if "ResourceException" in globals() else True
        assert exc.context.details["need"] == 100
        assert exc.context.details["op"] == "compute"

        # 3. 使用错误处理器处理
        handler = ErrorHandler()
        response = handler.handle(exc)

        assert response.error_code.startswith("RES_INSUFFICIENTENERGYERROR")
        assert response.severity == ErrorSeverity.ERROR

        # 4. 尝试恢复
        recovery = handler.recover(exc)
        assert recovery.status == "partial"
        assert recovery.retry_after == 10.0

    def test_error_boundary_isolation(self):
        """测试错误边界隔离"""
        boundary = ErrorBoundary("test_isolation")

        caught_exceptions = []

        def handler(exc):
            caught_exceptions.append(exc)

        boundary.on_error(handler)

        def risky_operation():
            raise ExceptionFactory.uri_format("Invalid URI: {uri}", uri="bad://uri")

        result = boundary.execute(risky_operation)

        assert result.success is False
        assert isinstance(result.error, URIFormatError)
        assert len(caught_exceptions) == 1

    def test_nested_boundary_handling(self):
        """测试嵌套错误边界处理"""
        outer_boundary = ErrorBoundary("outer")
        inner_boundary = ErrorBoundary("inner")

        def inner_operation():
            raise InsufficientEnergyError("Inner error")

        def outer_operation():
            inner_result = inner_boundary.execute(inner_operation)
            if not inner_result.success:
                raise AuthorizationError("Outer error due to inner failure")
            return "success"

        outer_result = outer_boundary.execute(outer_operation)

        assert outer_result.success is False
        assert isinstance(outer_result.error, AuthorizationError)

        # 验证两个边界都记录了异常
        assert len(inner_boundary.get_unhandled_exceptions()) == 1
        assert len(outer_boundary.get_unhandled_exceptions()) == 1

    def test_result_monadic_operations(self):
        """测试 Result 的 Monad 操作"""
        # 成功链
        result1 = Result.ok(5).map(lambda x: x * 2).map(lambda x: x + 1)
        assert result1.success is True
        assert result1.value == 11

        # 失败链
        exc = InsufficientEnergyError("Error")
        result2 = Result.err(exc).map(lambda x: x * 2)
        assert result2.success is False
        assert result2.error == exc

        # unwrap_or
        assert result1.unwrap_or(0) == 11
        assert result2.unwrap_or(42) == 42

    def test_global_boundary_singleton(self):
        """测试全局边界单例模式"""
        b1 = get_boundary("singleton_test")
        b2 = get_boundary("singleton_test")

        assert b1 is b2

    def test_boundary_decorator_integration(self):
        """测试边界装饰器集成"""

        @boundary("decorator_test")
        def successful_func(x, y):
            return x + y

        @boundary("decorator_test")
        def failing_func():
            raise ExceptionFactory.authorization_failure("User {id} denied", id="user123")

        # 测试成功情况
        result1 = successful_func(2, 3)
        assert result1.success is True
        assert result1.value == 5

        # 测试失败情况
        result2 = failing_func()
        assert result2.success is False
        assert isinstance(result2.error, AuthorizationError)
        assert result2.error.context.details["id"] == "user123"

    def test_exception_context_preservation(self):
        """测试异常上下文保留"""
        original_exc = ValueError("Original error")

        exc = SharedBrainException(
            "Wrapped exception",
            cause=original_exc,
            context=ErrorContext(
                timestamp=datetime(2026, 3, 4, 12, 0, 0),
                component="test_component",
                operation="test_operation",
                severity=ErrorSeverity.CRITICAL,
                category=ErrorCategory.SECURITY,
                error_code="TEST_001",
                details={"user_id": "123"},
                correlation_id="corr-abc",
            ),
        )

        context_dict = exc.context.to_dict()
        assert context_dict["timestamp"] == "2026-03-04T12:00:00"
        assert context_dict["component"] == "test_component"
        assert context_dict["severity"] == "critical"
        assert context_dict["category"] == "security"
        assert context_dict["error_code"] == "TEST_001"
        assert context_dict["details"]["user_id"] == "123"
        assert context_dict["correlation_id"] == "corr-abc"
        assert exc.cause == original_exc

    def test_exception_to_dict_serialization(self):
        """测试异常序列化"""
        exc = ExceptionFactory.insufficient_energy("Need {need} EU", need=100)

        exc_dict = exc.to_dict()

        assert exc_dict["type"] == "InsufficientEnergyError"
        assert exc_dict["message"] == "Need 100 EU"
        assert exc_dict["context"]["error_code"] == "INSUFFICIENCYENERGYERROR" or exc_dict[
            "context"
        ]["error_code"].startswith("RES_")
        assert exc_dict["cause"] is None

    def test_handler_logging_integration(self):
        """测试处理器日志集成"""
        logger = logging.getLogger("test_integration")
        handler = ErrorHandler(logger=logger)

        exc = ExceptionFactory.queue_full("Queue is full")

        # 不应该抛出异常
        response = handler.handle(exc)
        assert response is not None

    def test_complex_scenario_energy_allocation(self):
        """测试复杂场景：能量分配失败处理"""
        # 模拟能量分配场景
        handler = ErrorHandler()
        boundary = ErrorBoundary("energy_allocation")

        def allocate_energy(user_id: str, amount: int):
            balance = 50
            if balance < amount:
                raise ExceptionFactory.insufficient_energy(
                    "User {user} needs {need} EU, balance {balance}",
                    user=user_id,
                    need=amount,
                    balance=balance,
                )
            return "allocated"

        result = boundary.execute(allocate_energy, "user123", 100)

        assert result.success is False
        assert isinstance(result.error, InsufficientEnergyError)
        assert result.error.context.details["user"] == "user123"
        assert result.error.context.details["balance"] == 50

        # 尝试恢复
        recovery = handler.recover(result.error)
        assert recovery.status == "partial"
        assert recovery.retry_after == 10.0


class TestExceptionFactoryUsage:
    """测试异常工厂使用场景"""

    def test_factory_layer_violation(self):
        """测试工厂创建层级违规异常"""
        exc = ExceptionFactory.layer_violation(
            "Layer {from_layer} cannot access Layer {to_layer}", from_layer=3, to_layer=1
        )

        assert isinstance(exc, LayerViolationException)
        assert exc.context.severity == ErrorSeverity.ERROR
        assert exc.context.category == ErrorCategory.ARCHITECTURE

    def test_factory_authorization(self):
        """测试工厂创建授权异常"""
        exc = ExceptionFactory.authorization_failure(
            "User {user} not allowed to {action} resource {resource}",
            user="alice",
            action="delete",
            resource="document_123",
        )

        assert isinstance(exc, AuthorizationError)
        assert exc.context.severity == ErrorSeverity.CRITICAL
        assert exc.context.category == ErrorCategory.SECURITY

    def test_factory_uri_validation(self):
        """测试工厂创建 URI 验证异常"""
        exc = ExceptionFactory.uri_format(
            "URI '{uri}' has invalid format, expected {expected}",
            uri="invalid",
            expected="bos://R0/sys/organ:interface",
        )

        assert isinstance(exc, URIFormatError)
        assert exc.context.category == ErrorCategory.VALIDATION


# 导入 ResourceException 用于测试
from nucleus.Z_Microkernel.organs.exceptions import ResourceException
