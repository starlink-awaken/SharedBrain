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
# Evolution Analyzer ≡ Module
# 内涵 ≝ {Evolution, Analyzer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, EvolutionAnalyzer)}
# 功能 ⊢ {Evolution_Analyzer, Init_Evolution, Validate_Analyzer}
# =============================================================================

"""
---
Type: EvolutionAnalyzer
Layer: L2
Domain: D-Genesis
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [evolution, analyzer, improvement, learning]
---

进化分析器 - 从结果中学习并提出改进

分析OutcomeCollector的数据，识别模式，生成改进建议
"""


import importlib
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any


def _get_outcome_status() -> object:
    try:
        monitoring_module = importlib.import_module("organs.D_Monitoring.organs.outcome_collector")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise ImportError("outcome_collector unavailable") from exc
    outcome_status = getattr(monitoring_module, "OutcomeStatus", None)
    if outcome_status is None:
        raise AttributeError("outcome_collector module missing OutcomeStatus")
    return outcome_status


@dataclass
class Pattern:
    """识别出的模式"""
    pattern_type: str           # "success", "failure", "bottleneck"
    description: str
    frequency: int              # 出现次数
    confidence: float           # 0-1
    examples: list[str]         # 示例outcome_id
    related_actions: list[str]  # 相关的动作


@dataclass
class ImprovementProposal:
    """改进提案"""
    proposal_id: str
    category: str               # "config", "code", "workflow", "resource"
    description: str
    current_value: Any
    proposed_value: Any
    expected_improvement: str   # 预期改进效果
    confidence: float           # 0-1
    risk_level: str             # "low", "medium", "high"
    affected_components: list[str]
    created_at: datetime = field(default_factory=datetime.utcnow)


class EvolutionAnalyzer:
    """进化分析器

    分析执行结果，识别模式，生成改进建议

    当前实现基础分析：
    1. 成功率趋势
    2. 常见错误模式
    3. 性能瓶颈
    4. 配置优化建议
    """

    def __init__(self, outcome_collector: object | None = None) -> None:
        """初始化分析器

        Args:
            outcome_collector: OutcomeCollector实例
        """
        self.collector = outcome_collector
        self._patterns: list[Pattern] = []

    def analyze(
        self,
        tenant_id: str | None = None,
        since: datetime | None = None,
        min_confidence: float = 0.7
    ) -> list[ImprovementProposal]:
        """分析结果并生成改进建议

        Args:
            tenant_id: 按租户分析
            since: 分析起始时间
            min_confidence: 最低置信度阈值

        Returns:
            改进建议列表
        """
        if not self.collector:
            return []

        # 获取时间范围
        if not since:
            since = datetime.now(UTC) - timedelta(days=7)

        proposals = []

        # 1. 分析成功率趋势
        success_proposals = self._analyze_success_rate(tenant_id, since)
        proposals.extend(success_proposals)

        # 2. 识别性能瓶颈
        bottleneck_proposals = self._analyze_performance(tenant_id, since)
        proposals.extend(bottleneck_proposals)

        # 3. 识别错误模式
        error_proposals = self._analyze_error_patterns(tenant_id, since)
        proposals.extend(error_proposals)

        # 4. 配置优化建议
        config_proposals = self._suggest_config_improvements(tenant_id, since)
        proposals.extend(config_proposals)

        # 过滤低置信度
        return [p for p in proposals if p.confidence >= min_confidence]

    def _analyze_success_rate(
        self,
        tenant_id: str | None,
        since: datetime
    ) -> list[ImprovementProposal]:
        """分析成功率趋势"""
        proposals = []
        stats = self.collector.get_stats(tenant_id, since)

        success_rate = stats.get("success_rate", 1.0)

        if success_rate < 0.8:
            # 成功率低于80%，建议审查
            proposals.append(ImprovementProposal(
                proposal_id=f"success-rate-{datetime.now(UTC).timestamp()}",
                category="workflow",
                description=f"Success rate ({success_rate:.1%}) below threshold",
                current_value=success_rate,
                proposed_value=0.95,
                expected_improvement="Reduce task failures by 15%",
                confidence=0.9,
                risk_level="low",
                affected_components=["D-Execution", "D-Governance"]
            ))

        return proposals

    def _analyze_performance(
        self,
        tenant_id: str | None,
        since: datetime
    ) -> list[ImprovementProposal]:
        """分析性能瓶颈"""
        proposals = []

        # 获取慢查询
        outcomes = self.collector.query(
            tenant_id=tenant_id,
            since=since,
            limit=1000
        )

        # 找出耗时最长的任务
        slow_tasks = [o for o in outcomes if o.duration_ms > 10000]  # >10s

        if len(slow_tasks) > 10:
            # 存在大量慢任务
            avg_slow = sum(o.duration_ms for o in slow_tasks) / len(slow_tasks)

            proposals.append(ImprovementProposal(
                proposal_id=f"perf-{datetime.now(UTC).timestamp()}",
                category="resource",
                description=f"{len(slow_tasks)} slow tasks detected (avg {avg_slow/1000:.1f}s)",
                current_value=f"{len(slow_tasks)} slow tasks",
                proposed_value="Parallel execution + caching",
                expected_improvement="Reduce average time by 50%",
                confidence=0.75,
                risk_level="medium",
                affected_components=["D-Execution"]
            ))

        return proposals

    def _analyze_error_patterns(
        self,
        tenant_id: str | None,
        since: datetime
    ) -> list[ImprovementProposal]:
        """识别错误模式"""
        proposals = []
        outcome_status = _get_outcome_status()

        # 获取失败结果
        failures = self.collector.query(
            tenant_id=tenant_id,
            status=outcome_status.FAILURE,
            since=since,
            limit=100
        )

        if len(failures) < 5:
            return proposals

        # 简单的错误聚类（按action前缀）
        error_actions: dict[str, int] = {}
        for outcome in failures:
            action_prefix = outcome.action.split(":")[0]
            error_actions[action_prefix] = error_actions.get(action_prefix, 0) + 1

        # 找出最常见的错误
        if error_actions:
            most_common = max(error_actions.items(), key=lambda x: x[1])
            if most_common[1] >= 3:
                proposals.append(ImprovementProposal(
                    proposal_id=f"error-pattern-{datetime.now(UTC).timestamp()}",
                    category="code",
                    description=f"Recurring failures in '{most_common[0]}' ({most_common[1]} times)",
                    current_value=f"{most_common[1]} failures",
                    proposed_value="Add error handling + retry logic",
                    expected_improvement="Reduce errors by 80%",
                    confidence=0.8,
                    risk_level="low",
                    affected_components=[most_common[0]]
                ))

        return proposals

    def _suggest_config_improvements(
        self,
        tenant_id: str | None,
        since: datetime
    ) -> list[ImprovementProposal]:
        """建议配置优化"""
        proposals = []

        # 基于资源使用模式建议
        outcomes = self.collector.query(
            tenant_id=tenant_id,
            since=since,
            limit=100
        )

        # 检查内存使用
        high_memory = [
            o for o in outcomes
            if o.resource_usage.get("memory_mb", 0) > 512  # >512MB
        ]

        if len(high_memory) > 20:
            proposals.append(ImprovementProposal(
                proposal_id=f"config-{datetime.now(UTC).timestamp()}",
                category="config",
                description=f"High memory usage detected ({len(high_memory)} tasks)",
                current_value="Default memory limits",
                proposed_value="Optimize memory allocation + add limits",
                expected_improvement="Reduce memory usage by 30%",
                confidence=0.7,
                risk_level="low",
                affected_components=["D-Execution", "D-Economy"]
            ))

        return proposals


# ==================== 使用示例 ====================

"""
# 集成到B-OS执行流程

import importlib

outcome_module = importlib.import_module("organs.D_Monitoring.organs.outcome_collector")
OutcomeCollector = outcome_module.OutcomeCollector
from organs.D_Genesis.organs.evolution_analyzer import EvolutionAnalyzer

# 初始化
collector = OutcomeCollector()
analyzer = EvolutionAnalyzer(collector)

# 定期分析（例如每天）
proposals = analyzer.analyze(min_confidence=0.75)

for proposal in proposals:
    print(f"[{proposal.risk_level.upper()}] {proposal.description}")
    print(f"  Expected: {proposal.expected_improvement}")
    print(f"  Confidence: {proposal.confidence:.0%}")

    # 低风险高置信度自动应用
    if proposal.risk_level == "low" and proposal.confidence > 0.8:
        # apply_improvement(proposal)
        pass
"""
