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
# Evolution Safety Guard ≡ Module
# 内涵 ≝ {Evolution, Safety, Guard}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, EvolutionSafetyGuard)}
# 功能 ⊢ {Evolution_Safety, Safety_Guard, Guard_Init}
# =============================================================================

"""
---
Type: EvolutionSafetyGuard
Layer: L2
Domain: D-Immunity
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [evolution, safety, guard, risk]
---

进化安全守卫 - 评估改进提案的风险

防止有害的自动改进，确保系统稳定性
"""


from dataclasses import dataclass
from enum import StrEnum


class RiskLevel(StrEnum):
    """风险等级"""
    LOW = "low"           # 可自动应用
    MEDIUM = "medium"     # 需人工审批
    HIGH = "high"         # 拒绝


class Action(StrEnum):
    """评估后的动作"""
    AUTO_APPLY = "auto_apply"
    APPROVAL_QUEUE = "approval_queue"
    REJECT = "reject"


@dataclass
class SafetyAssessment:
    """安全评估结果"""
    proposal_id: str
    risk_level: RiskLevel
    action: Action
    reasons: list[str]
    rollback_complexity: str  # "simple", "moderate", "complex"
    affected_tenants: int
    requires_downtime: bool


class EvolutionSafetyGuard:
    """进化安全守卫

    评估改进提案的风险，决定是否：
    - 自动应用（低风险）
    - 提交审批（中风险）
    - 拒绝（高风险）

    决策矩阵：
    | 风险等级 | 置信度 | 动作 |
    |----------|--------|------|
    | Low      | >0.8   | 自动应用 |
    | Low      | <0.8   | 等待审批 |
    | Medium   | any    | 提交审批队列 |
    | High     | any    | 拒绝 + 人工审查 |
    """

    # 高风险关键词
    HIGH_RISK_KEYWORDS = [
        "database", "schema", "migration",
        "auth", "security", "permission",
        "billing", "payment", "stripe",
        "delete", "remove", "drop"
    ]

    # 中风险关键词
    MEDIUM_RISK_KEYWORDS = [
        "config", "threshold", "limit",
        "timeout", "retry", "cache",
        "worker", "queue", "pool"
    ]

    def __init__(self) -> None:
        """初始化安全守卫"""
        self._assessment_history: list[SafetyAssessment] = []

    def assess(
        self,
        proposal_id: str,
        category: str,
        description: str,
        confidence: float,
        affected_components: list[str],
        current_value: object,
        proposed_value: object,
        tenant_id: str | None = None
    ) -> SafetyAssessment:
        """评估改进提案

        Args:
            proposal_id: 提案ID
            category: 改进类别
            description: 描述
            confidence: 置信度
            affected_components: 影响组件
            current_value: 当前值
            proposed_value: 建议值
            tenant_id: 租户ID（None表示系统级）

        Returns:
            安全评估结果
        """
        reasons = []
        risk_score = 0  # 0-100

        # 1. 检查高风险关键词
        risk_score += self._check_keywords(description, self.HIGH_RISK_KEYWORDS, 40)

        # 2. 检查中风险关键词
        risk_score += self._check_keywords(description, self.MEDIUM_RISK_KEYWORDS, 20)

        # 3. 检查影响范围
        if tenant_id is None:
            # 系统级变更
            risk_score += 30
            reasons.append("System-level change affects all tenants")

        # 4. 检查受影响的组件
        core_components = ["D-Immunity", "D-Governance", "nucleus"]
        for comp in affected_components:
            if any(core in comp for core in core_components):
                risk_score += 20
                reasons.append(f"Affects core component: {comp}")
                break

        # 5. 检查配置变更类型
        if category == "config":
            risk_score += 10
        elif category == "code":
            risk_score += 25

        # 6. 回滚复杂度评估
        rollback = self._assess_rollback(category, current_value, proposed_value)
        if rollback == "complex":
            risk_score += 15
            reasons.append("Complex rollback procedure")

        # 确定风险等级
        if risk_score >= 60:
            risk_level = RiskLevel.HIGH
            action = Action.REJECT
        elif risk_score >= 30:
            risk_level = RiskLevel.MEDIUM
            action = Action.APPROVAL_QUEUE
        else:
            risk_level = RiskLevel.LOW
            # 低风险情况下看置信度
            if confidence > 0.8:
                action = Action.AUTO_APPLY
            else:
                action = Action.APPROVAL_QUEUE
                reasons.append("Low confidence, requires approval")

        assessment = SafetyAssessment(
            proposal_id=proposal_id,
            risk_level=risk_level,
            action=action,
            reasons=reasons if reasons else ["No specific risk factors identified"],
            rollback_complexity=rollback,
            affected_tenants=0 if tenant_id else 1,  # 简化计算
            requires_downtime=category == "code" and risk_score > 40
        )

        self._assessment_history.append(assessment)
        return assessment

    def _check_keywords(
        self,
        text: str,
        keywords: list[str],
        max_score: int
    ) -> int:
        """检查文本中是否包含关键词

        Returns:
            风险分数（0-max_score）
        """
        text_lower = text.lower()
        matches = sum(1 for kw in keywords if kw in text_lower)
        return min(matches * 10, max_score)

    def _assess_rollback(
        self,
        category: str,
        current_value: object,
        proposed_value: object
    ) -> str:
        """评估回滚复杂度

        Returns:
            "simple", "moderate", "complex"
        """
        if category == "config":
            # 配置变更通常容易回滚
            return "simple"

        if category == "workflow":
            return "moderate"

        if category == "code":
            # 代码变更复杂度高
            return "complex"

        if category == "resource":
            return "simple"

        return "moderate"

    def get_assessment_history(
        self,
        risk_level: RiskLevel | None = None
    ) -> list[SafetyAssessment]:
        """获取评估历史"""
        if risk_level:
            return [a for a in self._assessment_history if a.risk_level == risk_level]
        return self._assessment_history.copy()

    def get_stats(self) -> dict[str, int]:
        """获取评估统计"""
        return {
            "total": len(self._assessment_history),
            "auto_apply": sum(1 for a in self._assessment_history if a.action == Action.AUTO_APPLY),
            "approval_queue": sum(1 for a in self._assessment_history if a.action == Action.APPROVAL_QUEUE),
            "rejected": sum(1 for a in self._assessment_history if a.action == Action.REJECT),
        }


# ==================== 集成示例 ====================

"""
# 在EvolutionAnalyzer后使用

import importlib

genesis_module = importlib.import_module("organs.D_Genesis.organs.evolution_analyzer")
EvolutionAnalyzer = genesis_module.EvolutionAnalyzer
from organs.D_Immunity.organs.evolution_safety_guard import EvolutionSafetyGuard, Action

analyzer = EvolutionAnalyzer(collector)
guard = EvolutionSafetyGuard()

# 生成改进提案
proposals = analyzer.analyze()

for proposal in proposals:
    # 安全评估
    assessment = guard.assess(
        proposal_id=proposal.proposal_id,
        category=proposal.category,
        description=proposal.description,
        confidence=proposal.confidence,
        affected_components=proposal.affected_components,
        current_value=proposal.current_value,
        proposed_value=proposal.proposed_value
    )

    print(f"Proposal: {proposal.description}")
    print(f"Risk: {assessment.risk_level.value}")
    print(f"Action: {assessment.action.value}")

    if assessment.action == Action.AUTO_APPLY:
        # 自动应用
        apply_improvement(proposal)
    elif assessment.action == Action.APPROVAL_QUEUE:
        # 提交审批队列
        submit_for_approval(proposal, assessment)
    else:
        # 拒绝
        log_rejection(proposal, assessment.reasons)
"""
