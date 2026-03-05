# -*- coding: utf-8 -*-
"""
MembraneValidator 单元测试
"""

import pytest
import tempfile
import os
from datetime import datetime
from pathlib import Path
import yaml

from nucleus.Z_Spore.membrane.models import (
    Constraint, ConstraintType, Trigger, TriggerType,
    MembraneSpec, ValidationResult, Operation
)
from nucleus.Z_Spore.membrane.membrane_validator import MembraneValidator
from nucleus.Z_Spore.membrane.exceptions import (
    InvalidSpecError, MembraneViolationError
)


class TestOperation:
    """Operation 数据模型测试"""

    def test_operation_creation(self):
        """测试操作对象创建"""
        op = Operation(
            id="op_001",
            source="D_Execution/task_manager",
            target="D_Memory/memory_manager",
            operation_type="call",
            payload={"action": "store"}
        )

        assert op.id == "op_001"
        assert op.source == "D_Execution/task_manager"
        assert op.target == "D_Memory/memory_manager"
        assert op.operation_type == "call"
        assert op.payload == {"action": "store"}
        assert isinstance(op.timestamp, datetime)

    def test_operation_to_dict(self):
        """测试操作对象转字典"""
        op = Operation(
            id="op_001",
            source="D_Execution",
            target="D_Memory",
            operation_type="call",
            payload={}
        )

        op_dict = op.to_dict()

        assert op_dict['id'] == "op_001"
        assert op_dict['source'] == "D_Execution"
        assert op_dict['operation_type'] == "call"
        assert 'timestamp' in op_dict

    def test_operation_from_dict(self):
        """测试从字典创建操作对象"""
        data = {
            'id': 'op_002',
            'source': 'D_Execution',
            'target': 'D_Memory',
            'operation_type': 'write',
            'payload': {'key': 'value'},
            'timestamp': '2026-03-04T10:00:00'
        }

        op = Operation.from_dict(data)

        assert op.id == 'op_002'
        assert op.operation_type == 'write'
        assert op.payload == {'key': 'value'}


class TestConstraint:
    """Constraint 数据模型测试"""

    def test_constraint_creation(self):
        """测试约束对象创建"""
        constraint = Constraint(
            id="MEM-001",
            name="no_direct_l4_call",
            constraint_type=ConstraintType.DEPENDENCY,
            rule="no_direct_l4_call",
            severity="error",
            message="L4 域之间禁止直接调用"
        )

        assert constraint.id == "MEM-001"
        assert constraint.name == "no_direct_l4_call"
        assert constraint.constraint_type == ConstraintType.DEPENDENCY
        assert constraint.severity == "error"
        assert constraint.enabled is True

    def test_constraint_to_dict(self):
        """测试约束对象转字典"""
        constraint = Constraint(
            id="MEM-002",
            name="naming_convention",
            constraint_type=ConstraintType.NAMING,
            rule="^[A-Z][a-zA-Z0-9_]*$"
        )

        constraint_dict = constraint.to_dict()

        assert constraint_dict['id'] == "MEM-002"
        assert constraint_dict['type'] == "naming"
        assert constraint_dict['rule'] == "^[A-Z][a-zA-Z0-9_]*$"


class TestTrigger:
    """Trigger 数据模型测试"""

    def test_trigger_creation(self):
        """测试触发器对象创建"""
        trigger = Trigger(
            id="TRG-001",
            name="log_cross_domain",
            trigger_type=TriggerType.ON_ACCESS,
            condition="source_layer != target_layer",
            action="log_audit",
            priority=10
        )

        assert trigger.id == "TRG-001"
        assert trigger.trigger_type == TriggerType.ON_ACCESS
        assert trigger.priority == 10
        assert trigger.enabled is True

    def test_trigger_to_dict(self):
        """测试触发器对象转字典"""
        trigger = Trigger(
            id="TRG-002",
            name="block_unauthorized",
            trigger_type=TriggerType.PRE_WRITE,
            condition="not has_permission",
            action="block"
        )

        trigger_dict = trigger.to_dict()

        assert trigger_dict['id'] == "TRG-002"
        assert trigger_dict['trigger_type'] == "pre_write"
        assert trigger_dict['action'] == "block"


class TestMembraneSpec:
    """MembraneSpec 数据模型测试"""

    def test_spec_from_dict(self):
        """测试从字典创建规范"""
        data = {
            'name': 'test_membrane',
            'version': '1.0.0',
            'authority': 'test_authority',
            'constraints': [
                {
                    'id': 'MEM-001',
                    'name': 'test_constraint',
                    'type': 'naming',
                    'rule': '^[A-Z].*'
                }
            ],
            'triggers': [
                {
                    'id': 'TRG-001',
                    'name': 'test_trigger',
                    'trigger_type': 'on_access',
                    'condition': 'True',
                    'action': 'log'
                }
            ]
        }

        spec = MembraneSpec.from_dict(data)

        assert spec.name == 'test_membrane'
        assert spec.version == '1.0.0'
        assert len(spec.constraints) == 1
        assert len(spec.triggers) == 1
        assert spec.constraints[0].id == 'MEM-001'
        assert spec.triggers[0].id == 'TRG-001'

    def test_spec_from_yaml(self):
        """测试从 YAML 文件加载规范"""
        yaml_content = {
            'name': 'yaml_membrane',
            'version': '2.0.0',
            'authority': 'yaml_authority',
            'constraints': [
                {
                    'id': 'MEM-YAML-001',
                    'name': 'yaml_constraint',
                    'type': 'dependency',
                    'rule': 'no_direct_l4_call'
                }
            ],
            'triggers': []
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(yaml_content, f)
            yaml_path = f.name

        try:
            spec = MembraneSpec.from_yaml(yaml_path)

            assert spec.name == 'yaml_membrane'
            assert spec.version == '2.0.0'
            assert len(spec.constraints) == 1
            assert spec.constraints[0].id == 'MEM-YAML-001'
        finally:
            os.unlink(yaml_path)

    def test_spec_to_dict(self):
        """测试规范转字典"""
        spec = MembraneSpec(
            name='dict_membrane',
            version='1.0.0',
            authority='test'
        )

        spec_dict = spec.to_dict()

        assert spec_dict['name'] == 'dict_membrane'
        assert spec_dict['version'] == '1.0.0'
        assert isinstance(spec_dict['constraints'], list)
        assert isinstance(spec_dict['triggers'], list)


class TestValidationResult:
    """ValidationResult 数据模型测试"""

    def test_success_result(self):
        """测试成功验证结果"""
        result = ValidationResult(success=True, message="Validation passed")

        assert result.success is True
        assert result.message == "Validation passed"
        assert result.constraint_id is None

    def test_failure_result(self):
        """测试失败验证结果"""
        result = ValidationResult(
            success=False,
            constraint_id="MEM-001",
            message="Constraint violated",
            severity="error"
        )

        assert result.success is False
        assert result.constraint_id == "MEM-001"
        assert result.severity == "error"

    def test_result_to_dict(self):
        """测试验证结果转字典"""
        result = ValidationResult(
            success=False,
            constraint_id="MEM-001",
            message="Test failure",
            details={"key": "value"}
        )

        result_dict = result.to_dict()

        assert result_dict['success'] is False
        assert result_dict['constraint_id'] == "MEM-001"
        assert result_dict['details'] == {"key": "value"}


class TestMembraneValidator:
    """MembraneValidator 核心验证器测试"""

    def test_validator_initialization(self):
        """测试验证器初始化"""
        validator = MembraneValidator()

        assert validator.get_loaded_specs() == []
        assert len(validator.get_violations()) == 0

    def test_load_membrane_spec_from_dict(self):
        """测试从字典加载规范"""
        validator = MembraneValidator()

        spec_data = {
            'name': 'test_spec',
            'version': '1.0.0',
            'authority': 'test',
            'constraints': [],
            'triggers': []
        }

        spec = validator.load_membrane_spec_from_dict(spec_data)

        assert spec.name == 'test_spec'
        assert 'test_spec' in validator.get_loaded_specs()

    def test_validate_operation_no_specs(self):
        """测试无规范时的验证"""
        validator = MembraneValidator()

        op = Operation(
            id="op_001",
            source="D_Execution",
            target="D_Memory",
            operation_type="call",
            payload={}
        )

        result = validator.validate_operation(op)

        assert result.success is True
        assert "No applicable membrane spec" in result.message

    def test_validate_operation_with_naming_constraint(self):
        """测试命名约束验证"""
        validator = MembraneValidator()

        # 加载包含命名约束的规范
        spec_data = {
            'name': 'naming_spec',
            'version': '1.0.0',
            'authority': 'test',
            'constraints': [
                {
                    'id': 'MEM-NAMING-001',
                    'name': 'naming_convention',
                    'type': 'naming',
                    'rule': r'^[A-Z][a-zA-Z0-9_]*$',
                    'severity': 'error',
                    'message': 'Must use PascalCase'
                }
            ],
            'triggers': []
        }

        validator.load_membrane_spec_from_dict(spec_data)

        # 测试符合规范的源/目标
        op_valid = Operation(
            id="op_valid",
            source="TaskManager",
            target="MemoryManager",
            operation_type="call",
            payload={}
        )

        result = validator.validate_operation(op_valid)
        assert result.success is True

        # 测试不符合规范的源/目标
        op_invalid = Operation(
            id="op_invalid",
            source="task_manager",  # snake_case，不符合 PascalCase
            target="MemoryManager",
            operation_type="call",
            payload={}
        )

        result = validator.validate_operation(op_invalid)
        assert result.success is False
        assert result.constraint_id == "MEM-NAMING-001"

    def test_validate_operation_l4_dependency_constraint(self):
        """测试 L4 依赖约束验证"""
        validator = MembraneValidator()

        # 加载包含依赖约束的规范
        spec_data = {
            'name': 'dependency_spec',
            'version': '1.0.0',
            'authority': 'test',
            'constraints': [
                {
                    'id': 'MEM-DEP-001',
                    'name': 'no_direct_l4_call',
                    'type': 'dependency',
                    'rule': 'no_direct_l4_call',
                    'severity': 'error',
                    'message': 'L4 域之间禁止直接调用'
                }
            ],
            'triggers': []
        }

        validator.load_membrane_spec_from_dict(spec_data)

        # 测试 L4 -> L4 调用 (应被拦截)
        op_l4_to_l4 = Operation(
            id="op_l4",
            source="D_Execution/task_manager",
            target="D_Memory/memory_manager",
            operation_type="direct_call",
            payload={}
        )

        result = validator.validate_operation(op_l4_to_l4)
        assert result.success is False
        assert "L4 域之间禁止直接调用" in result.message

        # 测试 L3 -> L4 调用 (应被允许)
        op_l3_to_l4 = Operation(
            id="op_l3",
            source="Z-Microkernel/core",
            target="D_Memory/memory_manager",
            operation_type="call",
            payload={}
        )

        result = validator.validate_operation(op_l3_to_l4)
        assert result.success is True

    def test_validate_operation_resource_limit(self):
        """测试资源限制验证"""
        validator = MembraneValidator()

        # 加载包含资源限制约束的规范
        spec_data = {
            'name': 'resource_spec',
            'version': '1.0.0',
            'authority': 'test',
            'constraints': [
                {
                    'id': 'MEM-RES-001',
                    'name': 'energy_limit',
                    'type': 'resource',
                    'rule': 'max_energy_per_call: 1.0',
                    'severity': 'error',
                    'message': 'Energy limit exceeded'
                }
            ],
            'triggers': []
        }

        validator.load_membrane_spec_from_dict(spec_data)

        # 测试未超限
        op_valid = Operation(
            id="op_energy_valid",
            source="D_Execution",
            target="D_Memory",
            operation_type="call",
            payload={'energy': 0.5}
        )

        result = validator.validate_operation(op_valid)
        assert result.success is True

        # 测试超限
        op_invalid = Operation(
            id="op_energy_invalid",
            source="D_Execution",
            target="D_Memory",
            operation_type="call",
            payload={'energy': 2.0}
        )

        result = validator.validate_operation(op_invalid)
        assert result.success is False
        assert "Resource limit exceeded" in result.message

    def test_check_trigger_condition(self):
        """测试触发器条件检查"""
        validator = MembraneValidator()

        # 直接测试条件表达式
        context = {
            "source_layer": "L4",
            "target_layer": "L3",
            "operation": "direct_call"
        }

        # 测试 True 条件
        assert validator.check_trigger_condition("True", context) is True
        assert validator.check_trigger_condition("source_layer != target_layer", context) is True

        # 测试 False 条件
        assert validator.check_trigger_condition("False", context) is False
        assert validator.check_trigger_condition("source_layer == target_layer", context) is False

    def test_check_trigger_condition_with_trigger_id(self):
        """测试通过触发器 ID 检查条件"""
        validator = MembraneValidator()

        # 加载包含触发器的规范
        spec_data = {
            'name': 'trigger_spec',
            'version': '1.0.0',
            'authority': 'test',
            'constraints': [],
            'triggers': [
                {
                    'id': 'TRG-CROSS-LAYER',
                    'name': 'cross_layer_check',
                    'trigger_type': 'on_access',
                    'condition': 'source_layer != target_layer',
                    'action': 'log',
                    'enabled': True
                }
            ]
        }

        validator.load_membrane_spec_from_dict(spec_data)

        context = {
            "source_layer": "L4",
            "target_layer": "L3"
        }

        # 测试条件满足
        assert validator.check_trigger_condition("TRG-CROSS-LAYER", context) is True

        # 测试条件不满足
        context_same = {"source_layer": "L4", "target_layer": "L4"}
        assert validator.check_trigger_condition("TRG-CROSS-LAYER", context_same) is False

    def test_execute_trigger(self):
        """测试触发器执行"""
        validator = MembraneValidator()

        # 注册触发器处理器
        executed_context = {}

        def test_handler(context):
            executed_context.update(context)
            return "success"

        validator.register_trigger_handler("test_trigger", test_handler)

        # 执行触发器
        context = {"key": "value"}
        result = validator.execute_trigger("test_trigger", context)

        assert result == "success"
        assert executed_context == context

    def test_execute_trigger_not_found(self):
        """测试触发器未找到"""
        validator = MembraneValidator()

        result = validator.execute_trigger("non_existent_trigger", {})

        assert result is None

    def test_record_and_get_violations(self):
        """测试违规记录"""
        validator = MembraneValidator()

        # 加载规范并制造违规
        spec_data = {
            'name': 'violation_spec',
            'version': '1.0.0',
            'authority': 'test',
            'constraints': [
                {
                    'id': 'MEM-VIO-001',
                    'name': 'test_violation',
                    'type': 'naming',
                    'rule': r'^[A-Z].*$',
                    'severity': 'error'
                }
            ],
            'triggers': []
        }

        validator.load_membrane_spec_from_dict(spec_data)

        # 制造违规
        op = Operation(
            id="op_violation",
            source="lowercase_source",
            target="Target",
            operation_type="call",
            payload={}
        )

        result = validator.validate_operation(op)
        assert result.success is False

        # 检查违规记录
        violations = validator.get_violations()
        assert len(violations) == 1
        assert violations[0].constraint_id == "MEM-VIO-001"

    def test_clear_violations(self):
        """测试清除违规记录"""
        validator = MembraneValidator()

        # 先制造一些违规
        spec_data = {
            'name': 'clear_spec',
            'version': '1.0.0',
            'authority': 'test',
            'constraints': [
                {
                    'id': 'MEM-CLR-001',
                    'name': 'test',
                    'type': 'naming',
                    'rule': r'^[A-Z].*$'
                }
            ],
            'triggers': []
        }

        validator.load_membrane_spec_from_dict(spec_data)

        op = Operation(
            id="op_clear",
            source="lowercase",
            target="Target",
            operation_type="call",
            payload={}
        )

        validator.validate_operation(op)
        assert len(validator.get_violations()) == 1

        # 清除违规
        count = validator.clear_violations()
        assert count == 1
        assert len(validator.get_violations()) == 0

    def test_thread_safety(self):
        """测试线程安全性"""
        import threading
        import time

        validator = MembraneValidator()

        spec_data = {
            'name': 'thread_spec',
            'version': '1.0.0',
            'authority': 'test',
            'constraints': [
                {
                    'id': 'MEM-THR-001',
                    'name': 'thread_test',
                    'type': 'naming',
                    'rule': r'^[A-Z].*$'
                }
            ],
            'triggers': []
        }

        validator.load_membrane_spec_from_dict(spec_data)

        results = []
        errors = []

        def validate_in_thread(thread_id):
            try:
                for i in range(10):
                    op = Operation(
                        id=f"op_thread_{thread_id}_{i}",
                        source="Source",
                        target="Target",
                        operation_type="call",
                        payload={}
                    )
                    result = validator.validate_operation(op)
                    results.append((thread_id, result.success))
            except Exception as e:
                errors.append((thread_id, str(e)))

        # 启动多个线程
        threads = []
        for i in range(5):
            t = threading.Thread(target=validate_in_thread, args=(i,))
            threads.append(t)
            t.start()

        # 等待所有线程完成
        for t in threads:
            t.join()

        # 检查结果
        assert len(errors) == 0, f"Thread safety errors: {errors}"
        assert len(results) == 50  # 5 threads * 10 iterations

    def test_get_spec(self):
        """测试获取规范"""
        validator = MembraneValidator()

        spec_data = {
            'name': 'get_spec',
            'version': '1.0.0',
            'authority': 'test',
            'constraints': [],
            'triggers': []
        }

        validator.load_membrane_spec_from_dict(spec_data)

        # 获取存在的规范
        spec = validator.get_spec('get_spec')
        assert spec is not None
        assert spec.name == 'get_spec'

        # 获取不存在的规范
        spec_none = validator.get_spec('non_existent')
        assert spec_none is None
