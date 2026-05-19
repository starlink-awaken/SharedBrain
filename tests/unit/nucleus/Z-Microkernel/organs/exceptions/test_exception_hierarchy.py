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
# Test Exception Hierarchy ≡ Test
# 内涵 ≝ {Test, Exception, Hierarchy}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestExceptionHierarchy)}
# 功能 ⊢ {Test_Exception, Exception_Hierarchy, Hierarchy_Init}
# =============================================================================

"""
测试 O10 异常层次结构

测试所有异常类的继承关系、上下文携带和序列化功能。
"""

from datetime import datetime

from nucleus.Z_Microkernel.organs.exceptions import (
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
    # 基类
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


class TestErrorContext:
    """测试 ErrorContext 数据类"""

    def test_create_basic_context(self):
        """测试创建基础上下文"""
        context = ErrorContext(
            timestamp=datetime.now(),
            component="test_component",
            operation="test_operation",
            severity=ErrorSeverity.ERROR,
            category=ErrorCategory.ARCHITECTURE,
            error_code="TEST_001",
        )

        assert context.component == "test_component"
        assert context.operation == "test_operation"
        assert context.severity == ErrorSeverity.ERROR
        assert context.category == ErrorCategory.ARCHITECTURE
        assert context.error_code == "TEST_001"
        assert context.details == {}

    def test_context_with_details(self):
        """测试带详细信息的上下文"""
        context = ErrorContext(
            timestamp=datetime.now(),
            component="test_component",
            operation="test_operation",
            severity=ErrorSeverity.CRITICAL,
            category=ErrorCategory.SECURITY,
            error_code="SEC_AUTH_001",
            details={"user_id": "user123", "action": "delete"},
            correlation_id="corr-123",
            causation_id="cause-456",
        )

        assert context.details["user_id"] == "user123"
        assert context.correlation_id == "corr-123"
        assert context.causation_id == "cause-456"

    def test_context_to_dict(self):
        """测试上下文序列化为字典"""
        context = ErrorContext(
            timestamp=datetime(2026, 3, 4, 12, 0, 0),
            component="test_component",
            operation="test_operation",
            severity=ErrorSeverity.WARNING,
            category=ErrorCategory.RESOURCE,
            error_code="RES_ENERGY_001",
            details={"balance": 50, "required": 100},
        )

        result = context.to_dict()

        assert result["timestamp"] == "2026-03-04T12:00:00"
        assert result["component"] == "test_component"
        assert result["severity"] == "warning"
        assert result["category"] == "resource"
        assert result["error_code"] == "RES_ENERGY_001"
        assert result["details"]["balance"] == 50


class TestSharedBrainException:
    """测试 SharedBrainException 基类"""

    def test_create_basic_exception(self):
        """测试创建基础异常"""
        exc = SharedBrainException("Test error message")

        assert exc.message == "Test error message"
        assert exc.context is not None
        assert exc.cause is None

    def test_exception_with_cause(self):
        """测试带原始原因的异常"""
        original_error = ValueError("Original error")
        exc = SharedBrainException("Wrapped error", cause=original_error)

        assert exc.cause == original_error
        assert "Original error" in str(exc.cause)

    def test_exception_with_context(self):
        """测试带上下文的异常"""
        context = ErrorContext(
            timestamp=datetime.now(),
            component="test",
            operation="test_op",
            severity=ErrorSeverity.ERROR,
            category=ErrorCategory.EXECUTION,
            error_code="TEST_001",
        )
        exc = SharedBrainException("Error with context", context=context)

        assert exc.context == context
        assert exc.context.component == "test"

    def test_exception_chain_context(self):
        """测试链式添加上下文"""
        exc = SharedBrainException("Error")
        exc.with_context(user_id="user123", action="delete")

        assert exc.context.details["user_id"] == "user123"
        assert exc.context.details["action"] == "delete"

    def test_exception_to_dict(self):
        """测试异常序列化为字典"""
        exc = SharedBrainException("Test error")
        exc.with_context(extra_info="test")

        result = exc.to_dict()

        assert result["type"] == "SharedBrainException"
        assert result["message"] == "Test error"
        assert result["context"] is not None
        assert result["cause"] is None

    def test_exception_str(self):
        """测试异常字符串表示"""
        exc = SharedBrainException("Test error")

        assert "[SHAREDBRAINEXCEPTION]" in str(exc) or "Test error" in str(exc)

    def test_exception_repr(self):
        """测试异常 repr 表示"""
        exc = SharedBrainException("Test error")

        assert "SharedBrainException" in repr(exc)


class TestArchitectureExceptions:
    """测试架构层异常"""

    def test_layer_violation_exception(self):
        """测试层级违规异常"""
        exc = LayerViolationException(
            "Layer 3 cannot access Layer 1",
            context=ErrorContext(
                timestamp=datetime.now(),
                component="test",
                operation="layer_check",
                severity=ErrorSeverity.CRITICAL,
                category=ErrorCategory.ARCHITECTURE,
                error_code="ARCH_LAYER_001",
            ).with_context(actor_layer=3, target_layer=1),
        )

        assert isinstance(exc, ArchitectureException)
        assert isinstance(exc, SharedBrainException)
        assert exc.context.details["actor_layer"] == 3

    def test_membrane_exception(self):
        """测试膜协议异常"""
        exc = MembraneException("Membrane crossing denied")

        assert isinstance(exc, ArchitectureException)
        assert exc.context.category == ErrorCategory.ARCHITECTURE

    def test_protocol_exception(self):
        """测试协议异常"""
        exc = ProtocolException("Symphony protocol violation")

        assert isinstance(exc, ArchitectureException)

    def test_rule_violation_exception(self):
        """测试规则违规异常"""
        exc = RuleViolationException("Violated R2-HER rule")

        assert isinstance(exc, ArchitectureException)
        assert exc.context.severity == ErrorSeverity.CRITICAL


class TestResourceExceptions:
    """测试资源层异常"""

    def test_insufficient_energy_error(self):
        """测试能量不足错误"""
        exc = InsufficientEnergyError(
            "Need 100 EU, have 50 EU",
            context=ErrorContext(
                timestamp=datetime.now(),
                component="energy_ledger",
                operation="consume",
                severity=ErrorSeverity.ERROR,
                category=ErrorCategory.RESOURCE,
                error_code="RES_ENERGY_001",
            ).with_context(balance=50, required=100),
        )

        assert isinstance(exc, ResourceException)
        assert exc.context.details["balance"] == 50
        assert exc.context.details["required"] == 100

    def test_queue_full_error(self):
        """测试队列满错误"""
        exc = QueueFullError("Task queue is full (max=100)")

        assert isinstance(exc, ResourceException)

    def test_storage_exceptions(self):
        """测试存储异常层次"""
        disk_exc = DiskQuotaExceededError("Disk quota exceeded")
        session_exc = SessionStorageError("Session storage failed")

        assert isinstance(disk_exc, StorageException)
        assert isinstance(session_exc, StorageException)
        assert isinstance(disk_exc, ResourceException)
        assert isinstance(session_exc, ResourceException)

    def test_lock_exceptions(self):
        """测试锁异常"""
        optimistic_exc = OptimisticLockError("Optimistic lock failed")
        worker_exc = WorkerLockError("Worker lock timeout")

        assert isinstance(optimistic_exc, LockException)
        assert isinstance(worker_exc, LockException)
        assert isinstance(optimistic_exc, ResourceException)

    def test_starvation_error(self):
        """测试资源饥饿错误"""
        exc = StarvationError("CPU starvation for 30s")

        assert isinstance(exc, ResourceException)


class TestSecurityExceptions:
    """测试安全层异常"""

    def test_authorization_error(self):
        """测试授权失败错误"""
        exc = AuthorizationError(
            "User not authorized",
            context=ErrorContext(
                timestamp=datetime.now(),
                component="auth",
                operation="authorize",
                severity=ErrorSeverity.CRITICAL,
                category=ErrorCategory.SECURITY,
                error_code="SEC_AUTH_001",
            ).with_context(user_id="user123", action="delete"),
        )

        assert isinstance(exc, SecurityException)
        assert exc.context.severity == ErrorSeverity.CRITICAL

    def test_permission_exception(self):
        """测试权限异常"""
        exc = PermissionException("Permission denied")

        assert isinstance(exc, SecurityException)

    def test_sandbox_security_error(self):
        """测试沙盒安全错误"""
        exc = SandboxSecurityError("Sandbox escape attempt detected")

        assert isinstance(exc, SecurityException)


class TestValidationExceptions:
    """测试验证层异常"""

    def test_uri_exception_hierarchy(self):
        """测试 URI 异常层次"""
        uri_exc = URIException("URI error")
        format_exc = URIFormatError("Invalid URI format")
        schema_exc = URISchemaViolation("URI violates schema")
        parse_exc = URIParseError("URI parse failed")

        for exc in [uri_exc, format_exc, schema_exc, parse_exc]:
            assert isinstance(exc, ValidationException)

        assert isinstance(format_exc, URIException)
        assert isinstance(schema_exc, URIException)
        assert isinstance(parse_exc, URIException)

    def test_validation_error(self):
        """测试内容验证错误"""
        exc = ValidationError("Input validation failed")

        assert isinstance(exc, ValidationException)

    def test_schema_violation_exception(self):
        """测试 Schema 违规异常"""
        exc = SchemaViolationException("Data violates schema")

        assert isinstance(exc, ValidationException)


class TestExecutionExceptions:
    """测试执行层异常"""

    def test_worker_exception(self):
        """测试 Worker 异常"""
        exc = WorkerException("Worker failed")

        assert isinstance(exc, ExecutionException)

    def test_task_exception(self):
        """测试任务异常"""
        exc = TaskException("Task execution failed")

        assert isinstance(exc, ExecutionException)

    def test_scheduler_exception(self):
        """测试调度异常"""
        exc = SchedulerException("Scheduling failed")

        assert isinstance(exc, ExecutionException)

    def test_mapping_error(self):
        """测试映射错误"""
        exc = MappingError("Role-worker mapping failed")

        assert isinstance(exc, ExecutionException)


class TestCommunicationExceptions:
    """测试通讯层异常"""

    def test_a2a_protocol_error(self):
        """测试 A2A 协议错误"""
        exc = A2AProtocolError("A2A message format error")

        assert isinstance(exc, CommunicationException)

    def test_message_delivery_error(self):
        """测试消息投递错误"""
        exc = MessageDeliveryError("Message delivery failed")

        assert isinstance(exc, CommunicationException)

    def test_routing_exception(self):
        """测试路由异常"""
        exc = RoutingException("Route not found")

        assert isinstance(exc, CommunicationException)


class TestLifecycleExceptions:
    """测试生命周期异常"""

    def test_initialization_error(self):
        """测试初始化错误"""
        exc = InitializationError("Component initialization failed")

        assert isinstance(exc, LifecycleException)

    def test_shutdown_error(self):
        """测试关闭错误"""
        exc = ShutdownError("Graceful shutdown failed")

        assert isinstance(exc, LifecycleException)

    def test_state_transition_error(self):
        """测试状态转换错误"""
        exc = StateTransitionError("Cannot transition from RUNNING to PENDING")

        assert isinstance(exc, LifecycleException)


class TestExceptionInheritance:
    """测试异常继承树完整性"""

    def test_all_exceptions_inherit_from_shared_brain(self):
        """测试所有异常都继承自 SharedBrainException"""
        all_exceptions = [
            # Architecture
            ArchitectureException,
            LayerViolationException,
            MembraneException,
            ProtocolException,
            RuleViolationException,
            # Resource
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
            # Security
            SecurityException,
            AuthorizationError,
            PermissionException,
            SandboxSecurityError,
            # Validation
            ValidationException,
            URIException,
            URIFormatError,
            URISchemaViolation,
            URIParseError,
            ValidationError,
            SchemaViolationException,
            # Execution
            ExecutionException,
            WorkerException,
            TaskException,
            SchedulerException,
            MappingError,
            # Communication
            CommunicationException,
            A2AProtocolError,
            MessageDeliveryError,
            RoutingException,
            # Lifecycle
            LifecycleException,
            InitializationError,
            ShutdownError,
            StateTransitionError,
        ]

        for exc_class in all_exceptions:
            assert issubclass(exc_class, SharedBrainException), (
                f"{exc_class.__name__} does not inherit from SharedBrainException"
            )

    def test_exception_categories_match_hierarchy(self):
        """测试异常类别与层次结构匹配"""
        # Architecture exceptions
        arch_exc = ArchitectureException("test")
        assert arch_exc.context.category == ErrorCategory.ARCHITECTURE

        # Resource exceptions
        res_exc = ResourceException("test")
        assert res_exc.context.category == ErrorCategory.RESOURCE

        # Security exceptions
        sec_exc = SecurityException("test")
        assert sec_exc.context.category == ErrorCategory.SECURITY

        # Validation exceptions
        val_exc = ValidationException("test")
        assert val_exc.context.category == ErrorCategory.VALIDATION

        # Execution exceptions
        exec_exc = ExecutionException("test")
        assert exec_exc.context.category == ErrorCategory.EXECUTION

        # Communication exceptions
        comm_exc = CommunicationException("test")
        assert comm_exc.context.category == ErrorCategory.COMMUNICATION

        # Lifecycle exceptions
        lc_exc = LifecycleException("test")
        assert lc_exc.context.category == ErrorCategory.LIFECYCLE
