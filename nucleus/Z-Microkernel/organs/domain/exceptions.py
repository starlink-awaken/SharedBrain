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
Domain Exceptions

Exception classes for inter-domain communication.
"""


class DomainError(Exception):
    """
    域间通信基础异常类

    所有域间通信相关的异常都继承自此类。
    """

    def __init__(self, message: str, domain: str = None, details: dict = None):
        super().__init__(message)
        self.message = message
        self.domain = domain
        self.details = details or {}

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "error_type": self.__class__.__name__,
            "message": self.message,
            "domain": self.domain,
            "details": self.details,
        }


class DomainNotFoundError(DomainError):
    """
    域未找到异常

    当尝试与未注册的域通信时抛出。
    """

    def __init__(self, domain: str, available_domains: list = None):
        message = f"Domain '{domain}' not found"
        if available_domains:
            message += f". Available domains: {', '.join(available_domains)}"
        super().__init__(message, domain=domain)


class ServiceNotFoundError(DomainError):
    """
    服务未找到异常

    当请求的服务不存在时抛出。
    """

    def __init__(self, service_name: str, domain: str = None):
        message = f"Service '{service_name}' not found"
        if domain:
            message += f" in domain '{domain}'"
        super().__init__(message, domain=domain)


class TimeoutError(DomainError):
    """
    超时异常

    当域间调用超时时抛出。
    """

    def __init__(self, operation: str, timeout_seconds: float, domain: str = None):
        message = f"Operation '{operation}' timed out after {timeout_seconds}s"
        super().__init__(message, domain=domain, details={"timeout_seconds": timeout_seconds})


class AuthenticationError(DomainError):
    """
    认证失败异常

    当域间认证失败时抛出。
    """

    def __init__(self, reason: str, domain: str = None):
        message = f"Authentication failed: {reason}"
        super().__init__(message, domain=domain, details={"reason": reason})


class AuthorizationError(DomainError):
    """
    授权失败异常

    当域没有权限执行操作时抛出。
    """

    def __init__(self, operation: str, domain: str = None):
        message = f"Domain not authorized for operation: {operation}"
        super().__init__(message, domain=domain, details={"operation": operation})


class SerializationError(DomainError):
    """
    序列化异常

    当消息序列化/反序列化失败时抛出。
    """

    def __init__(self, message: str, data: any = None):
        super().__init__(message, details={"data_type": type(data).__name__ if data else None})


class CircuitBreakerError(DomainError):
    """
    熔断器异常

    当熔断器打开，拒绝请求时抛出。
    """

    def __init__(self, domain: str, failure_count: int = None):
        message = f"Circuit breaker is open for domain '{domain}'"
        details = {}
        if failure_count is not None:
            details["failure_count"] = failure_count
        super().__init__(message, domain=domain, details=details)


class MessageDeliveryError(DomainError):
    """
    消息投递异常

    当消息无法投递到目标域时抛出。
    """

    def __init__(self, message_id: str, domain: str, reason: str):
        super().__init__(
            f"Failed to deliver message '{message_id}' to domain '{domain}': {reason}",
            domain=domain,
            details={"message_id": message_id, "reason": reason},
        )


class InvalidMessageError(DomainError):
    """
    无效消息异常

    当消息格式或内容无效时抛出。
    """

    def __init__(self, reason: str, message_data: dict = None):
        super().__init__(f"Invalid message: {reason}", details={"message_data": message_data})
