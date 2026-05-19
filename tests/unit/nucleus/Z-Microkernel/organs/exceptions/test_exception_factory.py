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
# Test Exception Factory ≡ Test
# 内涵 ≝ {Test, Exception, Factory}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestExceptionFactory)}
# 功能 ⊢ {Test_Exception, Exception_Factory, Factory_Init}
# =============================================================================

"""
测试异常工厂

测试 ExceptionFactory 的所有工厂方法。
"""

import pytest

from nucleus.Z_Microkernel.organs.exceptions import (
    A2AProtocolError,
    AuthorizationError,
    DiskQuotaExceededError,
    ExceptionFactory,
    InitializationError,
    InsufficientEnergyError,
    LayerViolationException,
    MembraneException,
    ProtocolException,
    QueueFullError,
    RuleViolationException,
    SandboxSecurityError,
    TaskException,
    URIFormatError,
    URISchemaViolation,
    ValidationError,
    WorkerException,
)


class TestExceptionFactory:
    """测试异常工厂"""

    def test_create_layer_violation(self):
        """测试创建层级违规异常"""
        exc = ExceptionFactory.layer_violation(
            "Layer {actor} cannot access {target}", actor=3, target=1
        )

        assert isinstance(exc, LayerViolationException)
        assert "Layer 3 cannot access 1" in exc.message
        assert exc.context.details["actor"] == 3
        assert exc.context.details["target"] == 1

    def test_create_membrane_violation(self):
        """测试创建膜协议异常"""
        exc = ExceptionFactory.membrane_violation(
            "Entity {entity} crossed membrane {name}", entity="user123", name="secure"
        )

        assert isinstance(exc, MembraneException)
        assert "user123" in exc.message
        assert exc.context.details["entity"] == "user123"

    def test_create_protocol_violation(self):
        """测试创建协议异常"""
        exc = ExceptionFactory.protocol_violation("Symphony protocol error")

        assert isinstance(exc, ProtocolException)
        assert "Symphony protocol error" in exc.message

    def test_create_rule_violation(self):
        """测试创建规则异常"""
        exc = ExceptionFactory.rule_violation("Rule {rule_id} violated", rule_id="R2-HER-001")

        assert isinstance(exc, RuleViolationException)
        assert exc.context.severity.value == "critical"

    def test_create_insufficient_energy(self):
        """测试创建能量不足异常"""
        exc = ExceptionFactory.insufficient_energy(
            "Need {need} EU, have {balance}", need=100, balance=50
        )

        assert isinstance(exc, InsufficientEnergyError)
        assert "Need 100 EU, have 50" in exc.message
        assert exc.context.details["need"] == 100

    def test_create_queue_full(self):
        """测试创建队列满异常"""
        exc = ExceptionFactory.queue_full("Queue {name} is full", name="task_queue")

        assert isinstance(exc, QueueFullError)
        assert exc.context.details["name"] == "task_queue"

    def test_create_disk_quota_exceeded(self):
        """测试创建磁盘配额超限异常"""
        exc = ExceptionFactory.disk_quota_exceeded("User {user} exceeded quota", user="user123")

        assert isinstance(exc, DiskQuotaExceededError)

    def test_create_authorization_failure(self):
        """测试创建授权失败异常"""
        exc = ExceptionFactory.authorization_failure("{actor} not authorized", actor="user456")

        assert isinstance(exc, AuthorizationError)
        assert exc.context.severity.value == "critical"

    def test_create_sandbox_violation(self):
        """测试创建沙盒违规异常"""
        exc = ExceptionFactory.sandbox_violation("Sandbox escape attempt")

        assert isinstance(exc, SandboxSecurityError)

    def test_create_uri_format_error(self):
        """测试创建 URI 格式错误"""
        exc = ExceptionFactory.uri_format("Invalid URI: {uri}", uri="invalid://uri")

        assert isinstance(exc, URIFormatError)
        assert exc.context.category.value == "validation"

    def test_create_uri_schema_violation(self):
        """测试创建 URI Schema 违规"""
        exc = ExceptionFactory.uri_schema_violation("URI violates schema")

        assert isinstance(exc, URISchemaViolation)

    def test_create_validation_error(self):
        """测试创建验证错误"""
        exc = ExceptionFactory.validation_error("Field {field} is invalid", field="email")

        assert isinstance(exc, ValidationError)

    def test_create_worker_error(self):
        """测试创建 Worker 错误"""
        exc = ExceptionFactory.worker_error("Worker {id} failed", id="worker-001")

        assert isinstance(exc, WorkerException)

    def test_create_task_error(self):
        """测试创建任务错误"""
        exc = ExceptionFactory.task_error("Task {task_id} failed", task_id="task-123")

        assert isinstance(exc, TaskException)

    def test_create_a2a_error(self):
        """测试创建 A2A 协议错误"""
        exc = ExceptionFactory.a2a_error("A2A message error")

        assert isinstance(exc, A2AProtocolError)

    def test_create_initialization_error(self):
        """测试创建初始化错误"""
        exc = ExceptionFactory.initialization_error("Component {name} init failed", name="database")

        assert isinstance(exc, InitializationError)

    def test_message_formatting_missing_key(self):
        """测试消息格式化缺少键时的处理"""
        exc = ExceptionFactory.insufficient_energy(
            "Need {need} EU, have {balance}"
            # balance 参数缺失
        )

        # 应该使用原始消息，不抛出异常
        assert "Need {need} EU, have {balance}" in exc.message or "Need EU, have" in exc.message

    def test_context_chain_preservation(self):
        """测试上下文链保留"""
        exc = ExceptionFactory.insufficient_energy("Need {need} EU", need=100).with_context(
            extra_key="extra_value"
        )

        assert exc.context.details["need"] == 100
        assert exc.context.details["extra_key"] == "extra_value"

    def test_message_formatting_invalid_spec_fallback(self):
        """测试消息格式无效时回退到原始模板"""
        exc = ExceptionFactory.validation_error("Count {value:invalid}", value=10)

        assert exc.message == "Count {value:invalid}"

    def test_internal_create_rejects_non_sharedbrain_exception(self):
        """测试 _create 的异常类型契约"""
        with pytest.raises(TypeError, match="must inherit from SharedBrainException"):
            ExceptionFactory._create(ValueError, "invalid")

    def test_internal_create_rejects_non_string_message(self):
        """测试 _create 的消息类型契约"""
        with pytest.raises(TypeError, match="message must be a str"):
            ExceptionFactory._create(ValidationError, 123)  # type: ignore[arg-type]
