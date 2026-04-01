"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Rule Engine ≡ Test
# 内涵 ≝ {Test, Rule, Engine}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestRuleEngine)}
# 功能 ⊢ {Test_Rule, Rule_Engine, Engine_Init}
# =============================================================================
import importlib.util
import logging
import time
from datetime import datetime, timedelta
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Immunity.organs.l0_genome.interceptor import RuleInterceptor
from organs.D_Immunity.organs.l0_genome.models import (
    Action,
    ConstraintType,
    Rule,
    RuleLayer,
    RuleViolation,
    ValidationResult,
    ViolationSeverity,
)
from organs.D_Immunity.organs.l0_genome.rule_engine import RuleEngine
from organs.D_Immunity.organs.l0_genome.signature_validator import SignatureValidator
from organs.D_Immunity.organs.l0_genome.violation_logger import ViolationLogger

_log = logging.getLogger(__name__)

"""
L0-Genome 规则引擎单元测试

测试覆盖:
- RuleEngine 核心功能
- RuleInterceptor 拦截器
- ViolationLogger 审计日志
- SignatureValidator 签名验证

性能目标：验证延迟 < 10ms
覆盖率目标：> 80%
"""


class TestAction:
    """Action 数据类测试"""

    def test_action_creation(self):
        """测试创建动作"""
        action = Action(type="DELETE", path="/api/data", actor="test_agent")

        assert action.type == "DELETE"
        assert action.path == "/api/data"
        assert action.actor == "test_agent"
        assert action.params == {}
        assert action.body is None

    def test_action_with_params(self):
        """测试带参数的动作"""
        action = Action(
            type="POST",
            path="/api/create",
            params={"key": "value"},
            body={"data": "test"},
            actor="agent_001",
            intent="create_resource",
        )

        assert action.params["key"] == "value"
        assert action.body["data"] == "test"
        assert action.intent == "create_resource"


class TestRule:
    """Rule 数据类测试"""

    def test_rule_creation(self):
        """测试创建规则"""
        rule = Rule(
            name="Test Rule",
            layer=RuleLayer.L0,
            constraint_type=ConstraintType.FORBIDDEN,
            condition="action.type == 'DELETE'",
            severity=ViolationSeverity.HIGH,
            description="Test forbidden rule",
        )

        assert rule.name == "Test Rule"
        assert rule.layer == RuleLayer.L0
        assert rule.constraint_type == ConstraintType.FORBIDDEN
        assert rule.severity == ViolationSeverity.HIGH
        assert rule.enabled is True
        assert rule.id is not None

    def test_rule_from_yaml(self, tmp_path):
        """测试从 YAML 加载规则"""
        yaml_content = """metadata:
  name: "Test Rule"
  layer: L0
  constraint_type: FORBIDDEN

rule:
  id: "TEST-001"
  description: "Test rule"
  condition: "action.type == 'DELETE'"

violation_handling:
  severity: HIGH
"""
        yaml_file = tmp_path / "test_rule.yaml"
        yaml_file.write_text(yaml_content)

        rule = Rule.from_yaml(str(yaml_file))

        assert rule.name == "Test Rule"
        assert rule.layer == RuleLayer.L0
        assert rule.constraint_type == ConstraintType.FORBIDDEN
        assert rule.id == "TEST-001"


class TestValidationResult:
    """ValidationResult 数据类测试"""

    def test_valid_result(self):
        """测试有效验证结果"""
        result = ValidationResult(is_valid=True)

        assert result.is_valid is True
        assert len(result.violations) == 0
        assert result.message == ""

    def test_add_violation(self):
        """测试添加违规记录"""
        result = ValidationResult()
        violation = RuleViolation(
            rule_id="RULE-001", message="Test violation", severity=ViolationSeverity.HIGH
        )

        result.add_violation(violation)

        assert result.is_valid is False
        assert len(result.violations) == 1
        assert "Test violation" in result.message


class TestRuleEngine:
    """规则引擎测试"""

    @pytest.fixture
    def rule_engine(self, tmp_path):
        """创建测试用的规则引擎"""
        rules_dir = tmp_path / "rules"
        rules_dir.mkdir()
        engine = RuleEngine(rules_directory=str(rules_dir))
        return engine

    def test_engine_initialization(self, rule_engine):
        """测试引擎初始化"""
        assert rule_engine.rules_count == 0
        assert rule_engine._rules == {}

    def test_register_rule(self, rule_engine):
        """测试注册规则"""
        rule = Rule(
            name="Test Rule",
            layer=RuleLayer.L0,
            constraint_type=ConstraintType.FORBIDDEN,
            condition="action.type == 'DELETE'",
        )

        rule_engine.register_rule(rule)

        assert rule_engine.rules_count == 1
        assert rule_engine.get_rule(rule.id) == rule

    def test_validate_allowed_action(self, rule_engine):
        """测试验证允许的操作"""
        # 添加规则：禁止 DELETE
        rule = Rule(
            name="Forbidden DELETE",
            layer=RuleLayer.L0,
            constraint_type=ConstraintType.FORBIDDEN,
            condition="action.type == 'DELETE'",
        )
        rule_engine.register_rule(rule)

        # 验证 READ 操作 (应该通过)
        action = Action(type="READ", path="/data")
        result = rule_engine.validate_action(action)

        assert result.is_valid is True
        assert len(result.violations) == 0

    def test_validate_forbidden_action(self, rule_engine):
        """测试验证禁止的操作"""
        # 添加规则：禁止 DELETE
        rule = Rule(
            name="Forbidden DELETE",
            layer=RuleLayer.L0,
            constraint_type=ConstraintType.FORBIDDEN,
            condition="action.type == 'DELETE'",
        )
        rule_engine.register_rule(rule)

        # 验证 DELETE 操作 (应该失败)
        action = Action(type="DELETE", path="/data")
        result = rule_engine.validate_action(action)

        assert result.is_valid is False
        assert len(result.violations) == 1
        assert result.violations[0].rule_id == rule.id
        assert result.violations[0].severity == ViolationSeverity.MEDIUM

    def test_get_rules_by_layer(self, rule_engine):
        """测试按层级获取规则"""
        l0_rule = Rule(
            name="L0 Rule",
            layer=RuleLayer.L0,
            constraint_type=ConstraintType.FORBIDDEN,
            condition="action.type == 'DELETE'",
        )
        l4_rule = Rule(
            name="L4 Rule",
            layer=RuleLayer.L4,
            constraint_type=ConstraintType.CONDITIONAL,
            condition="action.type == 'UPDATE'",
        )

        rule_engine.register_rule(l0_rule)
        rule_engine.register_rule(l4_rule)

        l0_rules = rule_engine.get_rules_by_layer(RuleLayer.L0)
        l4_rules = rule_engine.get_rules_by_layer(RuleLayer.L4)

        assert len(l0_rules) == 1
        assert len(l4_rules) == 1
        assert l0_rules[0].name == "L0 Rule"
        assert l4_rules[0].name == "L4 Rule"


class TestRuleEnginePerformance:
    """规则引擎性能测试"""

    @pytest.fixture
    def loaded_engine(self, tmp_path):
        """创建已加载规则的引擎"""
        rules_dir = tmp_path / "rules"
        rules_dir.mkdir()
        engine = RuleEngine(rules_directory=str(rules_dir))

        # 加载 100 条规则
        for i in range(100):
            rule = Rule(
                name=f"Rule {i}",
                layer=RuleLayer.L4,
                constraint_type=ConstraintType.CONDITIONAL,
                condition=f"action.type == 'ACTION_{i}'",
            )
            engine.register_rule(rule)

        return engine

    def test_validation_latency(self, loaded_engine):
        """测试验证延迟 (< 10ms)"""
        action = Action(type="READ", path="/data")

        start_time = time.perf_counter()

        for _ in range(1000):
            loaded_engine.validate_action(action)

        end_time = time.perf_counter()

        avg_latency = (end_time - start_time) / 1000 * 1000  # 转换为毫秒

        assert avg_latency < 10, f"平均验证延迟 {avg_latency}ms 超过 10ms 阈值"
        print(f"✓ 平均验证延迟：{avg_latency:.3f}ms")


class TestRuleInterceptor:
    """规则拦截器测试"""

    @pytest.fixture
    def interceptor(self, tmp_path):
        """创建测试用的拦截器"""
        rules_dir = tmp_path / "rules"
        rules_dir.mkdir()
        engine = RuleEngine(rules_directory=str(rules_dir))

        # 添加规则
        rule = Rule(
            name="Forbidden Action",
            layer=RuleLayer.L0,
            constraint_type=ConstraintType.FORBIDDEN,
            condition="action.type == 'FORBIDDEN'",
        )
        engine.register_rule(rule)

        # 使用独立的数据库文件
        db_path = tmp_path / "violations.db"
        engine._violation_logger = ViolationLogger(db_path=str(db_path))

        return RuleInterceptor(engine)

    def test_intercept_allowed_action(self, interceptor):
        """测试拦截允许的操作"""
        action = Action(type="ALLOWED", path="/data")
        result = interceptor.intercept(action)

        assert result.is_valid is True
        assert len(result.violations) == 0

    def test_intercept_forbidden_action(self, interceptor):
        """测试拦截禁止的操作"""
        action = Action(type="FORBIDDEN", path="/data")
        result = interceptor.intercept(action)

        assert result.is_valid is False
        assert len(result.violations) > 0

    def test_before_route_returns_none_on_valid(self, interceptor):
        """测试路由前拦截 - 允许时返回 None"""
        action = Action(type="ALLOWED", path="/data")
        result = interceptor.before_route(action)

        assert result is None

    def test_before_route_returns_response_on_invalid(self, interceptor):
        """测试路由前拦截 - 违规时返回拒绝响应"""
        action = Action(type="FORBIDDEN", path="/data")
        result = interceptor.before_route(action)

        assert result is not None
        assert result["success"] is False
        assert result["error"] == "Rule Violation"

    def test_disable_interceptor(self, interceptor):
        """测试禁用拦截器"""
        interceptor.disable()
        assert interceptor.enabled is False

        # 禁用后应该允许所有操作
        action = Action(type="FORBIDDEN", path="/data")
        result = interceptor.intercept(action)

        assert result.is_valid is True

    def test_enable_interceptor(self, interceptor):
        """测试启用拦截器"""
        interceptor.disable()
        interceptor.enable()

        assert interceptor.enabled is True


class TestViolationLogger:
    """违规审计日志测试"""

    @pytest.fixture
    def logger(self, tmp_path):
        """创建测试用的日志记录器"""
        db_path = tmp_path / "violations.db"
        return ViolationLogger(db_path=str(db_path))

    def test_log_violation(self, logger):
        """测试记录违规"""
        violation = RuleViolation(
            rule_id="RULE-001",
            actor="test_agent",
            message="Test violation",
            severity=ViolationSeverity.HIGH,
        )

        logger.log(violation)

        # 获取历史记录
        history = logger.get_history(limit=10)

        assert len(history) == 1
        assert history[0].rule_id == "RULE-001"
        assert history[0].actor == "test_agent"

    def test_get_history_with_filters(self, logger):
        """测试带过滤的历史查询"""
        # 记录多条违规
        for i in range(5):
            violation = RuleViolation(
                rule_id=f"RULE-{i}",
                actor=f"agent_{i}",
                severity=ViolationSeverity.HIGH if i % 2 == 0 else ViolationSeverity.LOW,
                message=f"Violation {i}",
            )
            logger.log(violation)

        # 按严重程度过滤
        high_severity = logger.get_history(severity=ViolationSeverity.HIGH, limit=10)
        assert len(high_severity) == 3  # 0, 2, 4

        # 按执行者过滤
        agent_1 = logger.get_history(actor="agent_1", limit=10)
        assert len(agent_1) == 1

    def test_get_statistics(self, logger):
        """测试获取统计信息"""
        # 记录违规
        for i in range(10):
            violation = RuleViolation(
                rule_id=f"RULE-{i % 3}",
                actor=f"agent_{i % 2}",
                severity=ViolationSeverity.HIGH if i % 2 == 0 else ViolationSeverity.LOW,
                message=f"Violation {i}",
            )
            logger.log(violation)

        stats = logger.get_statistics()

        assert stats["total"] == 10
        # 统计信息使用 severity.value（小写）
        assert "high" in stats["by_severity"] or "HIGH" in stats["by_severity"]
        assert "low" in stats["by_severity"] or "LOW" in stats["by_severity"]

    def test_mark_handled(self, logger):
        """测试标记为已处理"""
        violation = RuleViolation(rule_id="RULE-001", actor="test_agent", message="Test violation")
        logger.log(violation)

        # 标记为已处理
        logger.mark_handled(violation.id)

        # 验证
        history = logger.get_history(limit=10)
        assert history[0].handled is True

    def test_export_audit_report(self, logger, tmp_path):
        """测试导出审计报告"""
        # 记录违规
        violation = RuleViolation(
            rule_id="RULE-001",
            actor="test_agent",
            message="Test violation",
            severity=ViolationSeverity.HIGH,
        )
        logger.log(violation)

        # 导出报告
        report_path = tmp_path / "audit_report.txt"
        start_time = datetime.now() - timedelta(days=1)
        end_time = datetime.now() + timedelta(days=1)

        result_path = logger.export_audit_report(
            start_time=start_time, end_time=end_time, output_path=str(report_path)
        )

        assert Path(result_path).exists()
        content = Path(result_path).read_text()
        assert "L0-Genome 规则违规审计报告" in content
        assert "test_agent" in content


class TestSignatureValidator:
    """数字签名验证器测试"""

    @pytest.fixture
    def validator(self, tmp_path):
        """创建测试用的验证器"""
        return SignatureValidator()

    def test_sign_and_verify(self, validator):
        """测试签名和验证"""
        content = b"Test content to sign"

        signature = validator.sign(content)
        is_valid = validator.verify(content, signature)

        assert is_valid is True

    def test_verify_tampered_content(self, validator):
        """测试验证被篡改的内容"""
        original_content = b"Original content"
        tampered_content = b"Tampered content"

        signature = validator.sign(original_content)
        is_valid = validator.verify(tampered_content, signature)

        assert is_valid is False

    def test_sign_yaml_file(self, validator, tmp_path):
        """测试 YAML 文件签名"""
        yaml_content = """
metadata:
  name: "Test Rule"
  layer: L0
"""
        yaml_file = tmp_path / "test.yaml"
        signature_file = tmp_path / "test.yaml.sig"

        yaml_file.write_text(yaml_content)
        validator.sign_yaml_file(str(yaml_file), str(signature_file))

        assert signature_file.exists()

        # 验证签名
        is_valid = validator.verify_yaml_file(str(yaml_file), str(signature_file))
        assert is_valid is True

    def test_verify_tampered_file(self, validator, tmp_path):
        """测试验证被篡改的文件"""
        yaml_content = """
metadata:
  name: "Test Rule"
  layer: L0
"""
        yaml_file = tmp_path / "test.yaml"
        signature_file = tmp_path / "test.yaml.sig"

        yaml_file.write_text(yaml_content)
        validator.sign_yaml_file(str(yaml_file), str(signature_file))

        # 篡改文件
        yaml_file.write_text(yaml_content + "\n# Tampered")

        is_valid = validator.verify_yaml_file(str(yaml_file), str(signature_file))
        assert is_valid is False

    def test_generate_key_pair(self, validator, tmp_path):
        """测试生成密钥对"""
        if not validator._cryptography_available:
            return  # cryptography library not available in this environment — skip quietly

        private_key_path = tmp_path / "private.pem"
        public_key_path = tmp_path / "public.pem"

        validator.generate_key_pair(str(private_key_path), str(public_key_path))

        assert private_key_path.exists()
        assert public_key_path.exists()

        # 使用生成的密钥测试签名
        validator_with_keys = SignatureValidator(
            public_key_path=str(public_key_path), private_key_path=str(private_key_path)
        )

        content = b"Test content"
        signature = validator_with_keys.sign(content)
        is_valid = validator_with_keys.verify(content, signature)

        assert is_valid is True


class TestIntegration:
    """集成测试"""

    def test_full_workflow(self, tmp_path):
        """测试完整工作流"""
        # 1. 创建规则引擎
        rules_dir = tmp_path / "rules"
        rules_dir.mkdir()

        # 使用独立的数据库文件
        db_path = tmp_path / "violations.db"

        engine = RuleEngine(rules_directory=str(rules_dir))
        engine._violation_logger = ViolationLogger(db_path=str(db_path))

        # 2. 注册规则
        rule = Rule(
            name="System Protection",
            layer=RuleLayer.L0,
            constraint_type=ConstraintType.FORBIDDEN,
            condition="action.type in ['DELETE', 'SYSTEM_CALL']",
            severity=ViolationSeverity.CRITICAL,
        )
        engine.register_rule(rule)

        # 3. 创建拦截器
        interceptor = RuleInterceptor(engine)

        # 4. 测试允许的操作
        allowed_action = Action(type="READ", path="/data")
        result = interceptor.intercept(allowed_action)
        assert result.is_valid is True

        # 5. 测试禁止的操作
        forbidden_action = Action(type="DELETE", path="/data")
        result = interceptor.intercept(forbidden_action)
        assert result.is_valid is False
        assert len(result.violations) > 0

        # 6. 验证审计日志
        logger = ViolationLogger(db_path=str(db_path))
        history = logger.get_history(limit=10)
        assert len(history) >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
