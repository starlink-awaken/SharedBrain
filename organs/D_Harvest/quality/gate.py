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
# Gate ≡ Module
# 内涵 ≝ {Gate}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Gate)}
# 功能 ⊢ {Init_Gate, Execute_Gate, Validate_Gate}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""
质量门控 - 验证和过滤低质量内容
"""
from dataclasses import dataclass
from typing import Protocol

try:
    from ..extractors.base import StructuredKnowledge
except ImportError:
    from organs.D_Harvest.extractors.base import StructuredKnowledge


@dataclass
class ValidatedKnowledge:
    """验证后的知识"""

    knowledge: StructuredKnowledge
    quality_score: float
    validation_reasons: list[str] | None = None
    passed: bool = False

    def __post_init__(self) -> None:
        if self.validation_reasons is None:
            self.validation_reasons = []
        # 根据分数自动设置 passed 状态
        if self.quality_score >= 0.6:
            object.__setattr__(self, "passed", True)


class IQualityRule(Protocol):
    """质量规则接口"""

    @property
    def name(self) -> str:
        """规则名称"""

    async def evaluate(self, knowledge: StructuredKnowledge) -> float:
        """评估质量分数 (0.0-1.0)"""


class QualityGate:
    """质量门控"""

    def __init__(self) -> None:
        self.rules: list[IQualityRule] = []
        self._register_default_rules()

    def _register_default_rules(self) -> None:
        """注册默认质量规则"""
        try:
            from .rules import EncodingRule, LanguageRule, LengthRule, StructureRule
        except ImportError:
            from organs.D_Harvest.quality.rules import (
                EncodingRule,
                LanguageRule,
                LengthRule,
                StructureRule,
            )
        self.rules.extend([LengthRule(), LanguageRule(), StructureRule(), EncodingRule()])

    async def validate(self, items: list[StructuredKnowledge]) -> list[ValidatedKnowledge]:
        """验证知识条目 - 返回所有项目的验证结果"""
        validated: list[ValidatedKnowledge] = []

        for item in items:
            # 执行所有规则
            total_score = 0.0
            reasons: list[str] = []

            for rule in self.rules:
                score = await rule.evaluate(item)
                total_score += score
                if score > 0:
                    reasons.append(f"{rule.name}: {score:.2f}")

            # 通过阈值：总分 >= 0.6
            passed = total_score >= 0.6
            validated.append(
                ValidatedKnowledge(
                    knowledge=item,
                    quality_score=total_score,
                    validation_reasons=reasons,
                    passed=passed,
                )
            )

        return validated
