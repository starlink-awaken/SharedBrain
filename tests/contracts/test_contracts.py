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
# Test Contracts ≡ Test
# 内涵 ≝ {Test, Contracts}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestContracts)}
# 功能 ⊢ {Test_Contracts, Init_Test, Validate_Contracts}
# =============================================================================

"""
契约测试层单元测试

验证各契约验证器的正确性
"""

from tests.contracts import (
    BOSURIContractValidator,
    ContractResult,
    MembraneContractValidator,
    MetabolicContractValidator,
    SymphonyContractValidator,
)

# ════════════════════════════════════════════════════════════════
# 契约结果测试
# ════════════════════════════════════════════════════════════════


class TestContractResult:
    """契约结果测试"""

    def test_create_passed_result(self):
        """创建通过的结果"""
        result = ContractResult(contract_name="TestContract", passed=True)

        assert result.contract_name == "TestContract"
        assert result.passed is True
        assert len(result.violations) == 0

    def test_create_failed_result(self):
        """创建失败的结果"""
        result = ContractResult(contract_name="TestContract", passed=False)

        assert result.passed is False

    def test_add_violation(self):
        """添加违反记录"""
        result = ContractResult(contract_name="TestContract", passed=True)
        result.add_violation("R1", "Rule 1 violated", "error")

        assert result.passed is False
        assert len(result.violations) == 1
        assert result.violations[0].rule_id == "R1"

    def test_to_dict(self):
        """转换为字典"""
        result = ContractResult(contract_name="TestContract", passed=True)
        result.add_violation("R1", "Test violation", "warning")

        d = result.to_dict()

        assert d["contract_name"] == "TestContract"
        assert d["passed"] is False
        assert d["violation_count"] == 1


# ════════════════════════════════════════════════════════════════
# 细胞膜契约测试
# ════════════════════════════════════════════════════════════════


class TestMembraneContract:
    """细胞膜契约测试"""

    def test_valid_membrane_class(self):
        """验证合法的细胞膜类"""
        validator = MembraneContractValidator()

        source = """
class MyOrgan(BaseMembrane):
    def __init__(self):
        self._constraint_check("init")

    def process(self, data):
        if not data:
            raise ValueError("No data")
        try:
            result = self._do_work(data)
            return result
        except Exception as e:
            self._log_error(e)
        """

        result = validator.validate(source, "MyOrgan")

        assert result.passed is True
        assert len(result.violations) == 0

    def test_missing_base_membrane(self):
        """缺少 BaseMembrane 继承"""
        validator = MembraneContractValidator()

        source = "class NotBaseMembrane:\n    pass"

        result = validator.validate(source, "NotBaseMembrane")

        assert result.passed is False
        assert len(result.violations) > 0


class TestBOSURIContract:
    """BOS-URI 契约测试"""

    def test_valid_uri(self):
        """验证合法 URI"""
        validator = BOSURIContractValidator()

        result = validator.validate_uri_format("bos://agent/kiro-cli/start")

        assert result.passed is True
        assert len(result.violations) == 0

    def test_missing_bos_prefix(self):
        """缺少 bos:// 前缀"""
        validator = BOSURIContractValidator()

        result = validator.validate_uri_format("agent/kiro-cli/start")

        assert result.passed is False
        assert any(v.rule_id == "U1" for v in result.violations)

    def test_invalid_uri_format(self):
        """无效 URI 格式"""
        validator = BOSURIContractValidator()

        result = validator.validate_uri_format("bos://invalid uri format")

        assert result.passed is False
        assert any(v.rule_id == "U2" for v in result.violations)

    def test_unknown_domain(self):
        """未知 Domain"""
        validator = BOSURIContractValidator()

        result = validator.validate_uri_format("bos://unknown/resource/action")

        # 这是 warning 级别
        assert any(v.rule_id == "U3" for v in result.violations)

    def test_valid_response(self):
        """验证合法响应"""
        validator = BOSURIContractValidator()

        response = {"status": "success", "data": "result"}
        result = validator.validate_response(response)

        assert result.passed is True

    def test_missing_status_in_response(self):
        """响应缺少 status 字段"""
        validator = BOSURIContractValidator()

        response = {"data": "result"}
        result = validator.validate_response(response)

        assert result.passed is False
        assert any(v.rule_id == "U5" for v in result.violations)

    def test_full_validation(self):
        """完整验证"""
        validator = BOSURIContractValidator()

        result = validator.validate(
            uri="bos://agent/kiro-cli/start", response={"status": "success"}
        )

        assert result.passed is True


# ════════════════════════════════════════════════════════════════
# 交响乐契约测试
# ════════════════════════════════════════════════════════════════


class TestSymphonyContract:
    """交响乐契约测试"""

    def test_valid_phase_sequence(self):
        """验证合法阶段顺序"""
        validator = SymphonyContractValidator()

        phases = ["anchoring", "scaffolding", "implementation", "polishing"]
        result = validator.validate_phase_sequence(phases)

        assert result.passed is True

    def test_out_of_order_phases(self):
        """阶段顺序错误"""
        validator = SymphonyContractValidator()

        phases = ["implementation", "anchoring", "polishing"]
        result = validator.validate_phase_sequence(phases)

        assert result.passed is False
        assert any(v.rule_id == "S1" for v in result.violations)

    def test_unknown_phase(self):
        """未知阶段"""
        validator = SymphonyContractValidator()

        phases = ["anchoring", "unknown_phase", "polishing"]
        result = validator.validate_phase_sequence(phases)

        assert any(v.rule_id == "S1" for v in result.violations)

    def test_valid_phase_input_output(self):
        """验证阶段输入输出"""
        validator = SymphonyContractValidator()

        result = validator.validate_phase_input_output(
            "anchoring", input_data={"intent": "test"}, output_data={"result": "done"}
        )

        assert result.passed is True

    def test_missing_input(self):
        """缺少输入"""
        validator = SymphonyContractValidator()

        result = validator.validate_phase_input_output(
            "anchoring", input_data=None, output_data={"result": "done"}
        )

        assert result.passed is False

    def test_missing_output(self):
        """缺少输出"""
        validator = SymphonyContractValidator()

        result = validator.validate_phase_input_output(
            "anchoring", input_data={"intent": "test"}, output_data=None
        )

        assert result.passed is False

    def test_full_validation(self):
        """完整验证"""
        validator = SymphonyContractValidator()

        result = validator.validate(
            phases=["anchoring", "scaffolding", "implementation", "polishing"],
            phase_data={"anchoring": {"input": {"intent": "test"}, "output": {"result": "done"}}},
        )

        assert result.passed is True


# ════════════════════════════════════════════════════════════════
# 代谢契约测试
# ════════════════════════════════════════════════════════════════


class TestMetabolicContract:
    """代谢契约测试"""

    def test_valid_transaction(self):
        """验证合法交易"""
        validator = MetabolicContractValidator()

        transaction = {
            "type": "debit",
            "amount": -1.0,
            "agent_id": "agent-001",
            "timestamp": 1234567890.0,
        }
        result = validator.validate_transaction(transaction)

        assert result.passed is True

    def test_missing_required_fields(self):
        """缺少必要字段"""
        validator = MetabolicContractValidator()

        transaction = {"agent_id": "agent-001"}
        result = validator.validate_transaction(transaction)

        assert result.passed is False
        assert any(v.rule_id == "E1" for v in result.violations)

    def test_missing_timestamp(self):
        """缺少时间戳"""
        validator = MetabolicContractValidator()

        transaction = {
            "type": "debit",
            "amount": -1.0,
        }
        result = validator.validate_transaction(transaction)

        # 这是 warning 级别
        assert any(v.rule_id == "E4" for v in result.violations)

    def test_positive_debit_amount(self):
        """正数扣除金额"""
        validator = MetabolicContractValidator()

        transaction = {
            "type": "debit",
            "amount": 1.0,  # 应该是负数
            "timestamp": 1234567890.0,
        }
        result = validator.validate_transaction(transaction)

        assert any(v.rule_id == "E2" for v in result.violations)

    def test_valid_balance(self):
        """验证合法余额"""
        validator = MetabolicContractValidator()

        result = validator.validate_balance(100000.0, [])

        assert result.passed is True

    def test_negative_balance(self):
        """负余额"""
        validator = MetabolicContractValidator()

        result = validator.validate_balance(-100.0, [])

        assert result.passed is False
        assert any(v.rule_id == "E3" for v in result.violations)

    def test_full_validation(self):
        """完整验证"""
        validator = MetabolicContractValidator()

        transactions = [
            {"type": "debit", "amount": -1.0, "timestamp": 1234567890.0},
            {"type": "credit", "amount": 100.0, "timestamp": 1234567891.0},
        ]

        result = validator.validate(balance=99999.0, transactions=transactions)

        assert result.passed is True


# ════════════════════════════════════════════════════════════════
# 验证器摘要测试
# ════════════════════════════════════════════════════════════════


class TestValidatorSummary:
    """验证器摘要测试"""

    def test_get_summary(self):
        """获取验证摘要"""
        validator = MembraneContractValidator()

        # 运行多个验证 - 一个通过，一个失败
        validator.results.append(
            validator.validate("class A(BaseMembrane):\n    def _constraint_check(self): pass", "A")
        )
        validator.results.append(validator.validate("class B: pass", "B"))

        summary = validator.get_summary()

        assert summary["contract_name"] == "MembraneContract"
        assert summary["total_cases"] == 2
        # 第一个应该通过（有 BaseMembrane），第二个失败
        assert summary["failed"] >= 1
        assert summary["pass_rate"] < 1.0
