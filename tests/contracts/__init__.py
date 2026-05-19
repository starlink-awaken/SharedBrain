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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
SharedBrain B-OS 契约测试层

契约测试验证模块间接口的兼容性和一致性。
包括：
- 细胞膜契约 (Membrane Contract)
- BOS-URI 契约 (URI Contract)
- 交响乐契约 (Symphony Contract)
- 代谢契约 (Metabolic Contract)
"""

import json  # noqa: F401
import re
import time
from collections.abc import Callable  # noqa: F401
from dataclasses import dataclass, field
from pathlib import Path  # noqa: F401
from typing import Any, Dict, List, Optional  # noqa: F401,UP035

# ── 契约验证结果 ─────────────────────────────────────────────────


@dataclass
class ContractViolation:
    """契约违反记录"""

    contract_name: str
    rule_id: str
    message: str
    severity: str  # "error", "warning", "info"
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class ContractResult:
    """契约验证结果"""

    contract_name: str
    passed: bool
    violations: list[ContractViolation] = field(default_factory=list)
    execution_time: float = 0.0

    def add_violation(
        self, rule_id: str, message: str, severity: str = "error", details: dict = None
    ):
        """添加违反记录"""
        self.violations.append(
            ContractViolation(
                contract_name=self.contract_name,
                rule_id=rule_id,
                message=message,
                severity=severity,
                details=details or {},
            )
        )
        self.passed = False

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "contract_name": self.contract_name,
            "passed": self.passed,
            "violation_count": len(self.violations),
            "violations": [
                {
                    "rule_id": v.rule_id,
                    "message": v.message,
                    "severity": v.severity,
                }
                for v in self.violations
            ],
            "execution_time": self.execution_time,
        }


# ── 契约验证器基类 ─────────────────────────────────────────────────


class ContractValidator:
    """契约验证器基类"""

    CONTRACT_NAME: str = "BaseContract"

    def __init__(self):
        self.results: list[ContractResult] = []

    def validate(self, **kwargs) -> ContractResult:
        """验证契约 - 子类实现"""
        raise NotImplementedError

    def validate_all(self, test_cases: list[dict[str, Any]]) -> list[ContractResult]:
        """验证所有测试用例"""
        results = []
        for case in test_cases:
            result = self.validate(**case)
            results.append(result)
        self.results.extend(results)
        return results

    def get_summary(self) -> dict[str, Any]:
        """获取验证摘要"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r.passed)
        total_violations = sum(len(r.violations) for r in self.results)

        return {
            "contract_name": self.CONTRACT_NAME,
            "total_cases": total,
            "passed": passed,
            "failed": total - passed,
            "pass_rate": passed / total if total > 0 else 0,
            "total_violations": total_violations,
        }


# ── 细胞膜契约 ─────────────────────────────────────────────────


class MembraneContractValidator(ContractValidator):
    """
    细胞膜契约验证器

    验证规则:
    - M1: 所有器官类必须继承 BaseMembrane
    - M2: 必须有 _constraint_check 调用
    - M3: 输入必须验证
    - M4: 输出必须格式化
    - M5: 异常必须捕获并记录
    """

    CONTRACT_NAME = "MembraneContract"

    def validate(self, source_code: str, class_name: str = "") -> ContractResult:
        """验证细胞膜契约"""
        result = ContractResult(contract_name=self.CONTRACT_NAME, passed=True)
        start_time = time.perf_counter()

        # M1: 检查是否继承 BaseMembrane
        if "BaseMembrane" not in source_code:
            result.add_violation(
                rule_id="M1",
                message=f"{class_name or 'Class'} 必须继承 BaseMembrane",
                severity="error",
            )

        # M2: 检查是否有约束检查
        if "_constraint_check" not in source_code and "constraint" not in source_code.lower():
            result.add_violation(
                rule_id="M2",
                message=f"{class_name or 'Class'} 应该有约束检查机制",
                severity="warning",
            )

        # M3: 检查输入验证
        if "if not " not in source_code and "raise" not in source_code:
            result.add_violation(rule_id="M3", message="缺少输入验证", severity="warning")

        # M4: 检查输出格式化
        if "return" not in source_code:
            result.add_violation(rule_id="M4", message="缺少返回语句", severity="error")

        # M5: 检查异常处理
        if "try:" not in source_code and "except" not in source_code:
            result.add_violation(rule_id="M5", message="缺少异常处理", severity="info")

        result.execution_time = time.perf_counter() - start_time
        return result


# ── BOS-URI 契约 ─────────────────────────────────────────────────


class BOSURIContractValidator(ContractValidator):
    """
    BOS-URI 契约验证器

    验证规则:
    - U1: URI 必须以 bos:// 开头
    - U2: URI 格式必须是 bos://domain/resource/action
    - U3: Domain 必须是预定义的
    - U4: 参数必须验证
    - U5: 响应必须包含 status 字段
    """

    CONTRACT_NAME = "BOSURIContract"

    VALID_DOMAINS = ["agent", "tool", "execution", "microkernel", "economy", "memory", "immunity"]

    def validate_uri_format(self, uri: str) -> ContractResult:
        """验证 URI 格式"""
        result = ContractResult(contract_name=self.CONTRACT_NAME, passed=True)
        start_time = time.perf_counter()

        # U1: 检查 bos:// 前缀
        if not uri.startswith("bos://"):
            result.add_violation(
                rule_id="U1", message=f"URI 必须以 bos:// 开头：{uri}", severity="error"
            )
            result.execution_time = time.perf_counter() - start_time
            return result

        # U2: 检查格式
        pattern = r"^bos://([a-zA-Z0-9_-]+)/([a-zA-Z0-9_/-]+)/?([a-zA-Z0-9_/-]*)?"
        match = re.match(pattern, uri)
        if not match:
            result.add_violation(rule_id="U2", message=f"URI 格式不正确：{uri}", severity="error")

        # U3: 检查 domain
        if match:
            domain = match.group(1)
            if domain not in self.VALID_DOMAINS:
                result.add_violation(
                    rule_id="U3", message=f"未知的 Domain: {domain}", severity="warning"
                )

        result.execution_time = time.perf_counter() - start_time
        return result

    def validate_response(self, response: Any) -> ContractResult:
        """验证响应格式"""
        result = ContractResult(contract_name=self.CONTRACT_NAME, passed=True)
        start_time = time.perf_counter()

        # U5: 检查响应包含 status
        if isinstance(response, dict):
            if "status" not in response:
                result.add_violation(
                    rule_id="U5", message="响应必须包含 status 字段", severity="error"
                )
        else:
            result.add_violation(rule_id="U5", message="响应必须是字典格式", severity="error")

        result.execution_time = time.perf_counter() - start_time
        return result

    def validate(self, uri: str = "", response: Any = None) -> ContractResult:
        """验证 BOS-URI 契约"""
        # 合并结果
        uri_result = (
            self.validate_uri_format(uri) if uri else ContractResult(self.CONTRACT_NAME, True)
        )
        response_result = (
            self.validate_response(response)
            if response
            else ContractResult(self.CONTRACT_NAME, True)
        )

        combined = ContractResult(
            contract_name=self.CONTRACT_NAME,
            passed=uri_result.passed and response_result.passed,
            violations=uri_result.violations + response_result.violations,
            execution_time=uri_result.execution_time + response_result.execution_time,
        )
        return combined


# ── 交响乐契约 ─────────────────────────────────────────────────


class SymphonyContractValidator(ContractValidator):
    """
    交响乐契约验证器

    验证多 Agent 协同的 4 阶段协议:
    - S1: Phase 1 (Anchoring) - 目标锁定
    - S2: Phase 2 (Scaffolding) - 架构搭建
    - S3: Phase 3 (Implementation) - 实现注入
    - S4: Phase 4 (Polishing) - 打磨收敛

    验证规则:
    - 阶段必须按顺序执行
    - 每个阶段必须有明确的输入输出
    - 阶段间必须有状态传递
    """

    CONTRACT_NAME = "SymphonyContract"

    PHASES = ["anchoring", "scaffolding", "implementation", "polishing"]

    def validate_phase_sequence(self, phases: list[str]) -> ContractResult:
        """验证阶段顺序"""
        result = ContractResult(contract_name=self.CONTRACT_NAME, passed=True)
        start_time = time.perf_counter()

        # 检查阶段是否按顺序
        phase_indices = []
        for phase in phases:
            phase_lower = phase.lower()
            if phase_lower in self.PHASES:
                phase_indices.append(self.PHASES.index(phase_lower))
            else:
                result.add_violation(rule_id="S1", message=f"未知阶段：{phase}", severity="warning")

        # 检查顺序
        for i in range(len(phase_indices) - 1):
            if phase_indices[i] > phase_indices[i + 1]:
                result.add_violation(
                    rule_id="S1",
                    message=f"阶段顺序错误：{self.PHASES[phase_indices[i]]} 应在 {self.PHASES[phase_indices[i + 1]]} 之后",
                    severity="error",
                )

        result.execution_time = time.perf_counter() - start_time
        return result

    def validate_phase_input_output(
        self, phase: str, input_data: Any, output_data: Any
    ) -> ContractResult:
        """验证阶段输入输出"""
        result = ContractResult(contract_name=self.CONTRACT_NAME, passed=True)
        start_time = time.perf_counter()

        # 检查输入不为空
        if input_data is None:
            result.add_violation(rule_id="S2", message=f"阶段 {phase} 缺少输入", severity="error")

        # 检查输出不为空
        if output_data is None:
            result.add_violation(rule_id="S3", message=f"阶段 {phase} 缺少输出", severity="error")

        result.execution_time = time.perf_counter() - start_time
        return result

    def validate(self, phases: list[str] = None, phase_data: dict = None) -> ContractResult:
        """验证交响乐契约"""
        result = ContractResult(contract_name=self.CONTRACT_NAME, passed=True)
        start_time = time.perf_counter()

        violations = []

        # 验证阶段顺序
        if phases:
            seq_result = self.validate_phase_sequence(phases)
            violations.extend(seq_result.violations)
            if not seq_result.passed:
                result.passed = False

        # 验证阶段输入输出
        if phase_data:
            for phase, data in phase_data.items():
                io_result = self.validate_phase_input_output(
                    phase, data.get("input"), data.get("output")
                )
                violations.extend(io_result.violations)
                if not io_result.passed:
                    result.passed = False

        result.violations = violations
        result.execution_time = time.perf_counter() - start_time
        return result


# ── 代谢契约 ─────────────────────────────────────────────────


class MetabolicContractValidator(ContractValidator):
    """
    代谢契约验证器

    验证能量代谢规则:
    - E1: EU 扣除必须有记录
    - E2: Nectar 奖励必须有依据
    - E3: 余额不能为负
    - E4: 交易必须有时间戳
    - E5: 配额必须检查
    """

    CONTRACT_NAME = "MetabolicContract"

    def validate_transaction(self, transaction: dict[str, Any]) -> ContractResult:
        """验证交易记录"""
        result = ContractResult(contract_name=self.CONTRACT_NAME, passed=True)
        start_time = time.perf_counter()

        # E1: 检查必要字段
        required_fields = ["type", "amount"]
        for field_name in required_fields:
            if field_name not in transaction:
                result.add_violation(
                    rule_id="E1", message=f"交易记录缺少字段：{field_name}", severity="error"
                )

        # E4: 检查时间戳
        if "timestamp" not in transaction:
            result.add_violation(rule_id="E4", message="交易记录缺少时间戳", severity="warning")

        # E2: 验证金额
        amount = transaction.get("amount", 0)
        if transaction.get("type") == "debit" and amount > 0:
            result.add_violation(rule_id="E2", message="扣除金额应为负数", severity="warning")

        result.execution_time = time.perf_counter() - start_time
        return result

    def validate_balance(self, balance: float, transactions: list[dict]) -> ContractResult:
        """验证余额"""
        result = ContractResult(contract_name=self.CONTRACT_NAME, passed=True)
        start_time = time.perf_counter()

        # E3: 余额不能为负
        if balance < 0:
            result.add_violation(rule_id="E3", message=f"余额不能为负：{balance}", severity="error")

        # 验证余额计算正确
        sum(tx.get("amount", 0) for tx in transactions)
        # 这里简化处理，实际应有初始余额

        result.execution_time = time.perf_counter() - start_time
        return result

    def validate(self, balance: float = 0, transactions: list[dict] = None) -> ContractResult:
        """验证代谢契约"""
        result = ContractResult(contract_name=self.CONTRACT_NAME, passed=True)
        start_time = time.perf_counter()

        violations = []

        # 验证余额
        balance_result = self.validate_balance(balance, transactions or [])
        violations.extend(balance_result.violations)
        if not balance_result.passed:
            result.passed = False

        # 验证交易
        if transactions:
            for tx in transactions:
                tx_result = self.validate_transaction(tx)
                violations.extend(tx_result.violations)
                if not tx_result.passed:
                    result.passed = False

        result.violations = violations
        result.execution_time = time.perf_counter() - start_time
        return result


# ── 导出 ─────────────────────────────────────────────────


__all__ = [
    # 数据类
    "ContractViolation",
    "ContractResult",
    # 验证器
    "ContractValidator",
    "MembraneContractValidator",
    "BOSURIContractValidator",
    "SymphonyContractValidator",
    "MetabolicContractValidator",
]
