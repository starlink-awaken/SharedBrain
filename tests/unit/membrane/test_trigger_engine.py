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
# Test Trigger Engine ≡ Test
# 内涵 ≝ {Test, Trigger, Engine}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTriggerEngine)}
# 功能 ⊢ {Test_Trigger, Trigger_Engine, Engine_Init}
# =============================================================================

"""
TriggerEngine 单元测试
"""


import pytest

from nucleus.Z_Spore.membrane.membrane_validator import MembraneValidator
from nucleus.Z_Spore.membrane.models import Operation
from nucleus.Z_Spore.membrane.trigger_engine import HookPhase, HookRegistration, TriggerEngine


class TestHookPhase:
    """HookPhase 枚举测试"""

    def test_hook_phases_exist(self):
        """测试钩子阶段枚举存在"""
        assert HookPhase.ON_ACCESS.value == "on_access"
        assert HookPhase.PRE_WRITE.value == "pre_write"
        assert HookPhase.POST_WRITE.value == "post_write"
        assert HookPhase.TRIGGER.value == "trigger"


class TestHookRegistration:
    """HookRegistration 数据模型测试"""

    def test_hook_registration_creation(self):
        """测试钩子注册信息创建"""

        def handler(op):
            return True

        registration = HookRegistration(
            phase=HookPhase.PRE_WRITE,
            handler=handler,
            priority=10,
            filter_condition="source == 'admin'",
        )

        assert registration.phase == HookPhase.PRE_WRITE
        assert registration.priority == 10
        assert registration.filter_condition == "source == 'admin'"


class TestTriggerEngine:
    """TriggerEngine 触发器引擎测试"""

    @pytest.fixture
    def validator(self):
        """创建测试用验证器"""
        return MembraneValidator()

    @pytest.fixture
    def engine(self, validator):
        """创建测试用触发器引擎"""
        return TriggerEngine(validator)

    @pytest.fixture
    def sample_operation(self):
        """创建测试用操作"""
        return Operation(
            id="op_test",
            source="D_Execution/task_manager",
            target="D_Memory/memory_manager",
            operation_type="call",
            payload={"key": "value"},
        )

    def test_engine_initialization(self, validator, engine):
        """测试引擎初始化"""
        assert engine._validator == validator
        assert engine.get_hook_count() == 0

    def test_on_access_hook(self, engine, sample_operation):
        """测试 ON_ACCESS 钩子"""
        hook_called = False

        def access_handler(op):
            nonlocal hook_called
            hook_called = True
            return True

        engine.register_hook(HookPhase.ON_ACCESS, access_handler)

        result = engine.on_access(sample_operation)

        assert result is True
        assert hook_called is True

    def test_on_access_hook_reject(self, engine, sample_operation):
        """测试 ON_ACCESS 钩子拒绝"""

        def reject_handler(op):
            return False

        engine.register_hook(HookPhase.ON_ACCESS, reject_handler)

        result = engine.on_access(sample_operation)

        assert result is False

    def test_pre_write_hook(self, engine, sample_operation):
        """测试 PRE_WRITE 钩子"""
        hook_called = False

        def pre_write_handler(op):
            nonlocal hook_called
            hook_called = True
            return True

        engine.register_hook(HookPhase.PRE_WRITE, pre_write_handler)

        result = engine.pre_write(sample_operation)

        assert result is True
        assert hook_called is True

    def test_pre_write_hook_reject(self, engine, sample_operation):
        """测试 PRE_WRITE 钩子拒绝"""

        def reject_handler(op):
            return False

        engine.register_hook(HookPhase.PRE_WRITE, reject_handler)

        result = engine.pre_write(sample_operation)

        assert result is False

    def test_post_write_hook(self, engine, sample_operation):
        """测试 POST_WRITE 钩子"""
        hook_called = False

        def post_write_handler(op):
            nonlocal hook_called
            hook_called = True
            return True  # POST_WRITE 不阻止操作

        engine.register_hook(HookPhase.POST_WRITE, post_write_handler)

        engine.post_write(sample_operation)

        assert hook_called is True

    def test_hook_priority_ordering(self, engine, sample_operation):
        """测试钩子优先级排序"""
        execution_order = []

        def low_priority_handler(op):
            execution_order.append("low")
            return True

        def high_priority_handler(op):
            execution_order.append("high")
            return True

        def medium_priority_handler(op):
            execution_order.append("medium")
            return True

        engine.register_hook(HookPhase.ON_ACCESS, low_priority_handler, priority=1)
        engine.register_hook(HookPhase.ON_ACCESS, high_priority_handler, priority=10)
        engine.register_hook(HookPhase.ON_ACCESS, medium_priority_handler, priority=5)

        engine.on_access(sample_operation)

        # 优先级高的先执行
        assert execution_order == ["high", "medium", "low"]

    def test_hook_filter_condition(self, engine, sample_operation):
        """测试钩子过滤条件"""
        hook_called = False

        def conditional_handler(op):
            nonlocal hook_called
            hook_called = True
            return True

        # 注册带过滤条件的钩子
        engine.register_hook(
            HookPhase.ON_ACCESS, conditional_handler, filter_condition="source_layer == 'L4'"
        )

        # 条件满足
        context_l4 = {"source_layer": "L4"}
        assert engine._validator.check_trigger_condition("source_layer == 'L4'", context_l4) is True

        # 条件不满足
        context_l3 = {"source_layer": "L3"}
        assert engine._validator.check_trigger_condition("source_layer == 'L3'", context_l3) is True
        assert (
            engine._validator.check_trigger_condition("source_layer == 'L4'", context_l3) is False
        )

    def test_trigger_execution(self, validator, engine):
        """测试触发器执行"""
        # 注册触发器处理器
        trigger_result = {}

        def trigger_handler(context):
            trigger_result.update(context)
            return "triggered"

        validator.register_trigger_handler("test_trigger", trigger_handler)

        # 加载包含触发器的规范
        spec_data = {
            "name": "trigger_test_spec",
            "version": "1.0.0",
            "authority": "test",
            "constraints": [],
            "triggers": [
                {
                    "id": "test_trigger",
                    "name": "test",
                    "trigger_type": "on_access",
                    "condition": 'action == "write"',
                    "action": "log",
                }
            ],
        }

        validator.load_membrane_spec_from_dict(spec_data)

        # 测试触发器
        context = {"action": "write"}
        result = engine.trigger("test_trigger", context)

        assert result is True
        assert trigger_result == context

    def test_trigger_condition_not_met(self, validator, engine):
        """测试触发器条件不满足"""
        validator.register_trigger_handler("test_trigger", lambda ctx: "ok")

        spec_data = {
            "name": "trigger_test_spec2",
            "version": "1.0.0",
            "authority": "test",
            "constraints": [],
            "triggers": [
                {
                    "id": "test_trigger",
                    "name": "test",
                    "trigger_type": "on_access",
                    "condition": 'action == "write"',
                    "action": "log",
                }
            ],
        }

        validator.load_membrane_spec_from_dict(spec_data)

        # 条件不满足
        context = {"action": "read"}
        result = engine.trigger("test_trigger", context)

        assert result is False

    def test_trigger_handler_returning_false_fails_closed(self, validator, engine):
        """测试触发器处理器显式返回 False 时失败关闭"""
        validator.register_trigger_handler("test_trigger", lambda ctx: False)

        spec_data = {
            "name": "trigger_test_spec3",
            "version": "1.0.0",
            "authority": "test",
            "constraints": [],
            "triggers": [
                {
                    "id": "test_trigger",
                    "name": "test",
                    "trigger_type": "on_access",
                    "condition": 'action == "write"',
                    "action": "log",
                }
            ],
        }

        validator.load_membrane_spec_from_dict(spec_data)

        result = engine.trigger("test_trigger", {"action": "write"})

        assert result is False

    def test_register_unregister_hook(self, engine, sample_operation):
        """测试注册和注销钩子"""
        hook_called = False

        def handler(op):
            nonlocal hook_called
            hook_called = True
            return True

        # 注册
        engine.register_hook(HookPhase.ON_ACCESS, handler)
        assert engine.get_hook_count(HookPhase.ON_ACCESS) == 1

        # 注销指定处理器
        count = engine.unregister_hooks(HookPhase.ON_ACCESS, handler)
        assert count == 1
        assert engine.get_hook_count(HookPhase.ON_ACCESS) == 0

        # 再次注册
        engine.register_hook(HookPhase.ON_ACCESS, handler)
        assert engine.get_hook_count(HookPhase.ON_ACCESS) == 1

        # 注销所有
        count = engine.unregister_hooks(HookPhase.ON_ACCESS)
        assert count == 1
        assert engine.get_hook_count(HookPhase.ON_ACCESS) == 0

    def test_clear_all_hooks(self, engine):
        """测试清除所有钩子"""
        engine.register_hook(HookPhase.ON_ACCESS, lambda op: True)
        engine.register_hook(HookPhase.PRE_WRITE, lambda op: True)
        engine.register_hook(HookPhase.POST_WRITE, lambda op: True)

        assert engine.get_hook_count() == 3

        engine.clear_all_hooks()

        assert engine.get_hook_count() == 0

    def test_hook_exception_handling(self, engine, sample_operation):
        """测试钩子异常处理"""

        def error_handler(op):
            raise Exception("Handler error")

        engine.register_hook(HookPhase.ON_ACCESS, error_handler)

        # 异常应被捕获并返回 False
        result = engine.on_access(sample_operation)
        assert result is False

    def test_hook_exception_handling_post_write(self, engine, sample_operation):
        """测试 POST_WRITE 钩子异常处理"""

        def error_handler(op):
            raise Exception("Handler error")

        engine.register_hook(HookPhase.POST_WRITE, error_handler)

        # POST_WRITE 异常不应影响返回值 (总是返回 None)
        engine.post_write(sample_operation)  # 不应抛出异常

    def test_build_context(self, engine, sample_operation):
        """测试上下文构建"""
        context = engine._build_context(sample_operation)

        assert context["operation_id"] == "op_test"
        assert context["source"] == "D_Execution/task_manager"
        assert context["target"] == "D_Memory/memory_manager"
        assert context["operation_type"] == "call"
        assert context["payload"] == {"key": "value"}
        assert "timestamp" in context

    def test_multiple_hooks_same_phase(self, engine, sample_operation):
        """测试同一阶段的多个钩子"""
        execution_count = 0

        def handler1(op):
            nonlocal execution_count
            execution_count += 1
            return True

        def handler2(op):
            nonlocal execution_count
            execution_count += 1
            return True

        def handler3(op):
            nonlocal execution_count
            execution_count += 1
            return True

        engine.register_hook(HookPhase.ON_ACCESS, handler1)
        engine.register_hook(HookPhase.ON_ACCESS, handler2)
        engine.register_hook(HookPhase.ON_ACCESS, handler3)

        result = engine.on_access(sample_operation)

        assert result is True
        assert execution_count == 3

    def test_hook_reject_stops_execution(self, engine, sample_operation):
        """测试钩子拒绝后停止执行"""
        execution_order = []

        def handler1(op):
            execution_order.append(1)
            return True

        def handler2(op):
            execution_order.append(2)
            return False  # 拒绝

        def handler3(op):
            execution_order.append(3)
            return True

        engine.register_hook(HookPhase.ON_ACCESS, handler1)
        engine.register_hook(HookPhase.ON_ACCESS, handler2)
        engine.register_hook(HookPhase.ON_ACCESS, handler3)

        result = engine.on_access(sample_operation)

        # handler3 不应被执行
        assert result is False
        assert execution_order == [1, 2]

    def test_thread_safety(self, engine, sample_operation):
        """测试线程安全性"""
        import threading

        results = []
        errors = []

        def register_and_execute(thread_id):
            try:

                def handler(op):
                    return True

                for i in range(10):
                    engine.register_hook(HookPhase.ON_ACCESS, handler, priority=i)
                    result = engine.on_access(sample_operation)
                    results.append((thread_id, result))
            except Exception as e:  # noqa: BLE001
                errors.append((thread_id, str(e)))

        # 启动多个线程
        threads = []
        for i in range(5):
            t = threading.Thread(target=register_and_execute, args=(i,))
            threads.append(t)
            t.start()

        # 等待所有线程完成
        for t in threads:
            t.join()

        # 检查结果
        assert len(errors) == 0, f"Thread safety errors: {errors}"
        assert all(r[1] is True for r in results)


class TestTriggerEngineIntegration:
    """TriggerEngine 集成测试"""

    def test_full_validation_flow(self):
        """测试完整的验证流程"""
        validator = MembraneValidator()
        engine = TriggerEngine(validator)

        # 加载规范
        spec_data = {
            "name": "integration_spec",
            "version": "1.0.0",
            "authority": "test",
            "constraints": [
                {"id": "MEM-INT-001", "name": "naming", "type": "naming", "rule": r"^[A-Z].*$"}
            ],
            "triggers": [
                {
                    "id": "TRG-INT-001",
                    "name": "audit",
                    "trigger_type": "post_write",
                    "condition": "True",
                    "action": "log",
                }
            ],
        }

        validator.load_membrane_spec_from_dict(spec_data)

        # 注册钩子
        audit_log = []

        def audit_handler(op):
            audit_log.append({"operation": op.id, "source": op.source})
            return True

        engine.register_hook(HookPhase.POST_WRITE, audit_handler)

        # 执行操作
        op = Operation(
            id="op_integration",
            source="ValidSource",
            target="ValidTarget",
            operation_type="write",
            payload={},
        )

        # ON_ACCESS
        assert engine.on_access(op) is True

        # PRE_WRITE
        assert engine.pre_write(op) is True

        # POST_WRITE
        engine.post_write(op)

        # 验证审计日志
        assert len(audit_log) == 1
        assert audit_log[0]["operation"] == "op_integration"
