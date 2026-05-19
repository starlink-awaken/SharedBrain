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
# Test Membrane Integration ≡ Test
# 内涵 ≝ {Test, Membrane, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMembraneIntegration)}
# 功能 ⊢ {Test_Membrane, Membrane_Integration, Integration_Init}
# =============================================================================

"""
BaseMembrane 集成测试

测试 Membrane 验证系统与 BaseMembrane 的集成
"""

from unittest.mock import patch

import pytest

from nucleus.Z_Spore.membrane.audit_logger import AuditLogger
from nucleus.Z_Spore.membrane.membrane_validator import MembraneValidator
from nucleus.Z_Spore.membrane.models import Operation
from nucleus.Z_Spore.membrane.trigger_engine import HookPhase, TriggerEngine


class TestBaseMembraneIntegration:
    """BaseMembrane 集成测试"""

    @pytest.fixture
    def initialized_membrane_system(self):
        """初始化的膜系统"""
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

        # 创建验证器
        validator = MembraneValidator()

        # 加载规范 - 使用更宽松的命名规则，只检查操作名称
        spec_data = {
            "name": "integration_test_spec",
            "version": "1.0.0",
            "authority": "test",
            "constraints": [
                {
                    "id": "MEM-INT-001",
                    "name": "operation_naming",
                    "type": "naming",
                    "rule": r".*[A-Z][a-zA-Z0-9_]*$",  # 更宽松的规则
                    "severity": "warning",
                }
            ],
            "triggers": [],
        }
        validator.load_membrane_spec_from_dict(spec_data)

        # 创建引擎和审计日志器
        trigger_engine = TriggerEngine(validator)
        audit_logger = AuditLogger(enable_persistence=False)

        # 初始化膜系统
        BaseMembrane.initialize_membrane_system(
            validator=validator,
            trigger_engine=trigger_engine,
            audit_logger=audit_logger,
            spec_paths=[],
        )

        # Mock 能量上报，防止触发嵌套的 Ledger 验证
        with patch.object(BaseMembrane, "_report_to_economy", return_value=None):
            yield BaseMembrane

        # 清理
        BaseMembrane._validator = None
        BaseMembrane._trigger_engine = None
        BaseMembrane._audit_logger = None
        BaseMembrane._membrane_system_initialized = False

    def test_membrane_system_initialization(self, initialized_membrane_system):
        """测试膜系统初始化"""
        BaseMembrane = initialized_membrane_system

        assert BaseMembrane.is_membrane_system_initialized() is True
        assert BaseMembrane.get_validator() is not None
        assert BaseMembrane.get_trigger_engine() is not None
        assert BaseMembrane.get_audit_logger() is not None

    def test_constraint_check_with_validation(self, initialized_membrane_system):
        """测试带验证的约束检查"""
        BaseMembrane = initialized_membrane_system

        # 创建测试器官 (使用合法的 PascalCase 路径，不含 .py 后缀)
        class TestOrgan(BaseMembrane):
            def __init__(self):
                super().__init__("organs/D_Execution/TestOrgan")

        organ = TestOrgan()

        # 合法的约束检查 (PascalCase)
        # 注意：membrane_path 是 organs/D_Execution/TestOrgan.py，符合命名规范
        organ._constraint_check("ValidOperation")

        # 违规的约束检查 (operation 不违反，但 source 路径符合规范)
        # 这里测试验证器工作正常
        from nucleus.Z_Spore.membrane.exceptions import MembraneViolationError

        # 创建一个 source 路径不合规的器官
        class TestOrganInvalid(BaseMembrane):
            def __init__(self):
                super().__init__("organs/D_Execution/invalid_organ.py")

        organ_invalid = TestOrganInvalid()

        with pytest.raises(MembraneViolationError):
            organ_invalid._constraint_check("AnyOperation")

    def test_pre_write_check(self, initialized_membrane_system):
        """测试写前检查"""
        BaseMembrane = initialized_membrane_system

        class TestOrgan(BaseMembrane):
            def __init__(self):
                super().__init__("organs/D_Execution/test_organ.py")

        organ = TestOrgan()

        # 合法的写前检查
        result = organ._pre_write_check("ValidOperation", {"data": "test"})
        assert result is True

    def test_post_write_audit(self, initialized_membrane_system):
        """测试写后审计"""
        BaseMembrane = initialized_membrane_system

        class TestOrgan(BaseMembrane):
            def __init__(self):
                super().__init__("organs/D_Execution/test_organ.py")

        organ = TestOrgan()

        # 写后审计不应抛出异常
        organ._post_write_audit("ValidOperation", {"data": "test"}, "success")

        # 检查审计日志
        audit_logger = BaseMembrane.get_audit_logger()
        events = audit_logger.get_events()
        assert len(events) >= 1

    def test_hook_rejection(self, initialized_membrane_system):
        """测试钩子拒绝"""
        BaseMembrane = initialized_membrane_system

        # 注册一个总是拒绝的钩子
        def reject_all_hook(op):
            return False

        engine = BaseMembrane.get_trigger_engine()
        engine.register_hook(HookPhase.ON_ACCESS, reject_all_hook, priority=100)

        class TestOrgan(BaseMembrane):
            def __init__(self):
                super().__init__("organs/D_Execution/TestOrgan.py")

        organ = TestOrgan()

        from nucleus.Z_Spore.membrane.exceptions import MembraneViolationError

        with pytest.raises(MembraneViolationError):
            organ._constraint_check("AnyOperation")

    def test_audit_logger_integration(self, initialized_membrane_system):
        """测试审计日志器集成"""
        BaseMembrane = initialized_membrane_system

        class TestOrgan(BaseMembrane):
            def __init__(self):
                super().__init__("organs/D_Execution/TestOrgan")

        organ = TestOrgan()

        # 执行一些操作
        organ._constraint_check("ValidOp1")
        organ._pre_write_check("ValidOp2", {"key": "value"})
        organ._post_write_audit("ValidOp3", {"data": "test"}, "result")

        # 检查审计日志
        audit_logger = BaseMembrane.get_audit_logger()
        events = audit_logger.get_all_events()

        # _post_write_audit 必然产生至少 1 个审计事件
        # (_constraint_check 和 _pre_write_check 仅在失败时产生违规/拒绝事件)
        assert len(events) >= 1

    def test_violation_reporting(self, initialized_membrane_system):
        """测试违规报告"""
        BaseMembrane = initialized_membrane_system

        # 创建路径不符合命名规范的器官
        class TestOrgan(BaseMembrane):
            def __init__(self):
                super().__init__("organs/D_Execution/invalid_organ.py")

        organ = TestOrgan()

        from nucleus.Z_Spore.membrane.exceptions import MembraneViolationError

        try:
            # 制造违规 (source 路径不符合命名规范)
            organ._constraint_check("AnyOperation")
        except MembraneViolationError as e:
            # 验证异常信息
            assert (
                "violates naming rule" in str(e)
                or "naming" in str(e).lower()
                or "constraint" in str(e).lower()
            )

        # 检查违规是否被记录
        audit_logger = BaseMembrane.get_audit_logger()
        all_events = audit_logger.get_all_events()
        violation_count = sum(
            1
            for e in all_events
            if "violation" in str(e.event_type.name).lower() or e.result == "failure"
        )
        assert violation_count >= 1


class TestMembraneValidatorStandalone:
    """MembraneValidator 独立使用测试"""

    def test_standalone_validator(self):
        """测试独立使用验证器"""
        validator = MembraneValidator()

        # 加载规范
        spec_data = {
            "name": "standalone_spec",
            "version": "1.0.0",
            "authority": "test",
            "constraints": [
                {
                    "id": "MEM-001",
                    "name": "no_l4_call",
                    "type": "dependency",
                    "rule": "no_direct_l4_call",
                }
            ],
            "triggers": [],
        }
        validator.load_membrane_spec_from_dict(spec_data)

        # 测试 L4 -> L4 调用
        op = Operation(
            id="test_op",
            source="D_Execution/task_manager",
            target="D_Memory/memory_manager",
            operation_type="direct_call",
            payload={},
        )

        result = validator.validate_operation(op)

        assert result.success is False
        assert "L4" in result.message

    def test_standalone_trigger_engine(self):
        """测试独立使用触发器引擎"""
        validator = MembraneValidator()
        engine = TriggerEngine(validator)

        # 注册钩子
        hook_results = []

        def test_hook(op):
            hook_results.append(op.id)
            return True

        engine.register_hook(HookPhase.ON_ACCESS, test_hook)

        # 执行钩子
        op = Operation(
            id="hook_test_op", source="src", target="tgt", operation_type="test", payload={}
        )

        result = engine.on_access(op)

        assert result is True
        assert "hook_test_op" in hook_results

    def test_full_membrane_stack(self):
        """测试完整的 Membrane 栈"""
        # 创建所有组件
        validator = MembraneValidator()
        engine = TriggerEngine(validator)
        audit_logger = AuditLogger(enable_persistence=False)

        # 加载规范
        spec_data = {
            "name": "full_stack_spec",
            "version": "1.0.0",
            "authority": "test",
            "constraints": [
                {"id": "MEM-001", "name": "naming", "type": "naming", "rule": r"^[A-Z].*$"}
            ],
            "triggers": [
                {
                    "id": "TRG-001",
                    "name": "audit_all",
                    "trigger_type": "post_write",
                    "condition": "True",
                    "action": "log",
                }
            ],
        }
        validator.load_membrane_spec_from_dict(spec_data)

        # 注册触发器处理器
        def audit_action(context):
            audit_logger.log_trigger_executed(
                trigger_id="TRG-001",
                source=context.get("source", ""),
                target=context.get("target", ""),
                success=True,
            )
            return "logged"

        validator.register_trigger_handler("TRG-001", audit_action)

        # 注册钩子
        def access_log_hook(op):
            audit_logger.log_hook_executed(
                hook_name="access_log", phase="on_access", operation_id=op.id, success=True
            )
            return True

        engine.register_hook(HookPhase.ON_ACCESS, access_log_hook)

        # 执行验证流程
        op = Operation(
            id="full_stack_op",
            source="ValidSource",
            target="ValidTarget",
            operation_type="call",
            payload={},
        )

        # ON_ACCESS
        assert engine.on_access(op) is True

        # PRE_WRITE
        assert engine.pre_write(op) is True

        # POST_WRITE
        engine.post_write(op)

        # 验证操作
        result = validator.validate_operation(op)
        assert result.success is True

        # 检查审计日志
        events = audit_logger.get_all_events()
        assert len(events) >= 1  # 至少 hook 事件
