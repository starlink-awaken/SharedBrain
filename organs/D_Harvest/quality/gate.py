"""
质量门控 - 验证和过滤低质量内容
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List

try:
    from ..extractors.base import StructuredKnowledge
except ImportError:
    from organs.D_Harvest.extractors.base import StructuredKnowledge


@dataclass
class ValidatedKnowledge:
    """验证后的知识"""
    knowledge: StructuredKnowledge
    quality_score: float
    validation_reasons: List[str] = None
    passed: bool = False

    def __post_init__(self):
        if self.validation_reasons is None:
            self.validation_reasons = []
        # 根据分数自动设置 passed 状态
        if self.quality_score >= 0.6:
            object.__setattr__(self, 'passed', True)


class IQualityRule(ABC):
    """质量规则接口"""

    @property
    @abstractmethod
    def name(self) -> str:
        """规则名称"""
        pass

    @abstractmethod
    async def evaluate(self, knowledge: StructuredKnowledge) -> float:
        """评估质量分数 (0.0-1.0)"""
        pass


class QualityGate:
    """质量门控"""

    def __init__(self):
        self.rules: List[IQualityRule] = []
        self._register_default_rules()

    def _register_default_rules(self):
        """注册默认质量规则"""
        try:
            from .rules import (
                LengthRule,
                LanguageRule,
                StructureRule,
                EncodingRule
            )
        except ImportError:
            from organs.D_Harvest.quality.rules import (
                LengthRule,
                LanguageRule,
                StructureRule,
                EncodingRule
            )
        self.rules.extend([
            LengthRule(),
            LanguageRule(),
            StructureRule(),
            EncodingRule()
        ])

    async def validate(self, items: List[StructuredKnowledge]) -> List[ValidatedKnowledge]:
        """验证知识条目 - 返回所有项目的验证结果"""
        validated = []

        for item in items:
            # 执行所有规则
            total_score = 0.0
            reasons = []

            for rule in self.rules:
                score = await rule.evaluate(item)
                total_score += score
                if score > 0:
                    reasons.append(f"{rule.name}: {score:.2f}")

            # 通过阈值：总分 >= 0.6
            passed = total_score >= 0.6
            validated.append(ValidatedKnowledge(
                knowledge=item,
                quality_score=total_score,
                validation_reasons=reasons,
                passed=passed
            ))

        return validated
