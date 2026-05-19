---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# D_EVOLUTION_LAYER_INTEGRATION_DESIGN

**Version:** 1.0.0
**Date:** 2025-03-18
**Status:** DRAFT
**Owner:** @Architect

---

## Executive Summary

本文档设计FactGraph知识驱动系统进化的完整方案，实现**从知识到进化的闭环**：外部知识通过FactGraph流入系统，驱动D-Genesis的进化引擎和D-Governance的决策机制，形成可持续的自我优化能力。

### 核心价值

1. **知识驱动进化** - 让外部知识成为系统进化的燃料
2. **自动决策记录** - 基于知识自动生成架构决策记录(ADR)
3. **技能持续蒸馏** - 从成功模式中提取可复用技能
4. **闭环反馈** - 进化结果反馈回知识图谱，形成增强循环

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Component Design](#component-design)
3. [Data Flow](#data-flow)
4. [Integration Points](#integration-points)
5. [KPI Metrics](#kpi-metrics)
6. [Security & Governance](#security--governance)
7. [Implementation Roadmap](#implementation-roadmap)

---

## 1. Architecture Overview

### 1.1 Layer Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        External Knowledge                       │
│                    (Documentation, Research, ADRs)              │
└──────────────────────────────┬──────────────────────────────────┘
                               │ Harvest
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                          D_Harvest                              │
│                   Knowledge Acquisition Layer                   │
└──────────────────────────────┬──────────────────────────────────┘
                               │ Extract Facts
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                       FactGraph (D-Memory)                      │
│              (sub, pred, obj) + metadata + embeddings          │
└──────┬──────────────────────┬──────────────────────┬───────────┘
       │                      │                      │
       │ Pattern Extract      │ Optimize             │ ADR Gen
       ▼                      ▼                      ▼
┌─────────────┐      ┌───────────────┐      ┌─────────────┐
 │Pattern      │      │Behavior        │      │ADR          │
 │Extractor    │─────▶│Optimizer       │─────▶│Generator    │
 └─────────────┘      └───────────────┘      └─────────────┘
       │                      │                      │
       │ Evolution Candidates │                      │
       ▼                      ▼                      │
┌─────────────────────────────────────────────────────────────────┐
│                     EvolutionLoop (D-Genesis)                    │
│              extract → evaluate → audit → apply                 │
└──────────────────────────────┬──────────────────────────────────┘
                               │ Apply
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                    CognitiveLoop (D-Governance)                 │
│              observe → think → act → learn                      │
└──────────────────────────────┬──────────────────────────────────┘
                               │ Feedback
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                       FactGraph Update                          │
│                    (Enhanced Knowledge)                         │
└─────────────────────────────────────────────────────────────────┘
```

### 1.2 Component Relationships

```
┌────────────────────────────────────────────────────────────────────┐
│                     Knowledge Evolution Loop                       │
│                                                                    │
│  ┌─────────┐    ┌──────────┐    ┌──────────┐    ┌───────────┐   │
│  │ Harvest │───▶│FactGraph │───▶│Pattern   │───▶│ Evolution │   │
│  │ Engine  │    │          │    │Extractor │    │ Loop      │   │
│  └─────────┘    └────┬─────┘    └──────────┘    └─────┬─────┘   │
│                      │                                    │        │
│                      │       ┌──────────┐                  │        │
│                      └──────▶│Skill     │◀─────────────────┘        │
│                              │Distiller │                           │
│                              └────┬─────┘                           │
│                                   │                                 │
│                                   ▼                                 │
│                              ┌──────────┐                           │
│                              │Behavior  │                           │
│                              │Optimizer │                           │
│                              └────┬─────┘                           │
│                                   │                                 │
│                                   ▼                                 │
│                              ┌──────────┐                           │
│                              │ADR       │                           │
│                              │Generator │                           │
│                              └────┬─────┘                           │
│                                   │                                 │
│                                   └─────────────────────┐           │
│                                                         │           │
│                                                         ▼           │
│                                                    ┌─────────┐     │
│                                                    │Govern   │     │
│                                                    │Approval │     │
│                                                    └────┬────┘     │
└──────────────────────────────────────────────────────────┼──────────┘
                                                               │
                                                               ▼
                                                         ┌─────────┐
                                                         │ System  │
                                                         │ Update  │
                                                         └─────────┘
```

---

## 2. Component Design

### 2.1 PatternExtractor - 模式提取器

**职责**: 从FactGraph中提取可复用的进化模式

```python
"""
PatternExtractor — 知识模式提取器

从FactGraph中提取:
1. 成功模式 - 高质量的三元组组合
2. 失败模式 - 负面案例组合
3. 趋势模式 - 时间序列中的模式
4. 关联模式 - 跨域关联关系
"""

@dataclass
class EvolutionPattern:
    """进化模式数据结构"""
    pattern_id: str
    pattern_type: PatternType  # SUCCESS, FAILURE, TREND, CORRELATION
    facts: list[tuple[str, str, str]]  # (sub, pred, obj) triples
    confidence: float  # 0.0 - 1.0
    frequency: int  # 出现频率
    source_context: dict[str, Any]
    extracted_at: float
    validated: bool = False

class PatternExtractor:
    """模式提取引擎"""

    def __init__(
        self,
        fact_graph: FactGraph,
        min_confidence: float = 0.7,
        min_frequency: int = 3
    ):
        self.fact_graph = fact_graph
        self.min_confidence = min_confidence
        self.min_frequency = min_frequency

    def extract_patterns(
        self,
        domain: str | None = None,
        time_window: tuple[float, float] | None = None
    ) -> list[EvolutionPattern]:
        """提取进化模式

        Args:
            domain: 领域过滤（可选）
            time_window: 时间窗口 (start_ts, end_ts)

        Returns:
            提取的模式列表
        """
        patterns = []

        # 1. 频繁模式挖掘 (FP-Growth变种)
        patterns.extend(self._mine_frequent_patterns(domain, time_window))

        # 2. 序列模式挖掘
        patterns.extend(self._mine_sequence_patterns(domain, time_window))

        # 3. 因果模式识别
        patterns.extend(self._mine_causal_patterns(domain, time_window))

        # 4. 置信度过滤
        return [p for p in patterns if p.confidence >= self.min_confidence]

    def _mine_frequent_patterns(
        self,
        domain: str | None,
        time_window: tuple[float, float] | None
    ) -> list[EvolutionPattern]:
        """频繁模式挖掘"""
        # 获取三元组
        triples = self.fact_graph.query(
            domain=domain,
            time_range=time_window
        )

        # 构建事务数据库
        transactions = self._build_transactions(triples)

        # FP-Growth算法
        frequent_itemsets = self._fp_growth(transactions, self.min_frequency)

        # 转换为EvolutionPattern
        patterns = []
        for itemset, support in frequent_itemsets.items():
            if support >= self.min_frequency:
                pattern = EvolutionPattern(
                    pattern_id=uuid.uuid4().hex,
                    pattern_type=PatternType.SUCCESS,
                    facts=itemset,
                    confidence=support / len(transactions),
                    frequency=support,
                    source_context={"domain": domain, "time_window": time_window},
                    extracted_at=time.time()
                )
                patterns.append(pattern)

        return patterns

    def _mine_sequence_patterns(
        self,
        domain: str | None,
        time_window: tuple[float, float] | None
    ) -> list[EvolutionPattern]:
        """序列模式挖掘"""
        # PrefixSpan算法变种
        sequences = self._build_sequences(domain, time_window)
        frequent_seqs = self._prefix_span(sequences, self.min_frequency)

        patterns = []
        for seq, support in frequent_seqs.items():
            pattern = EvolutionPattern(
                pattern_id=uuid.uuid4().hex,
                pattern_type=PatternType.TREND,
                facts=seq,
                confidence=support / len(sequences),
                frequency=support,
                source_context={"domain": domain},
                extracted_at=time.time()
            )
            patterns.append(pattern)

        return patterns

    def _mine_causal_patterns(
        self,
        domain: str | None,
        time_window: tuple[float, float] | None
    ) -> list[EvolutionPattern]:
        """因果模式识别"""
        # 基于Granger因果检验或结构因果模型
        patterns = []

        # 获取时序数据
        time_series = self.fact_graph.get_time_series(domain, time_window)

        # 因果推断
        causal_relations = self._granger_causality(time_series)

        for cause, effect, score in causal_relations:
            if score >= self.min_confidence:
                pattern = EvolutionPattern(
                    pattern_id=uuid.uuid4().hex,
                    pattern_type=PatternType.CORRELATION,
                    facts=[(cause, "causes", effect)],
                    confidence=score,
                    frequency=1,  # 因果关系不按频率计数
                    source_context={"domain": domain, "causality_score": score},
                    extracted_at=time.time()
                )
                patterns.append(pattern)

        return patterns

    def _build_transactions(
        self,
        triples: list[tuple[str, str, str]]
    ) -> list[list[tuple[str, str, str]]]:
        """构建事务数据库"""
        # 按时间窗口分组
        # 这里简化实现
        return [triples]

    def _fp_growth(
        self,
        transactions: list[list],
        min_support: int
    ) -> dict[tuple, int]:
        """FP-Growth算法"""
        # 简化实现
        return {}

    def _build_sequences(
        self,
        domain: str | None,
        time_window: tuple[float, float] | None
    ) -> list[list]:
        """构建序列数据库"""
        return []

    def _prefix_span(
        self,
        sequences: list[list],
        min_support: int
    ) -> dict[tuple, int]:
        """PrefixSpan算法"""
        return {}

    def _build_sequences(self, *args):
        """构建序列数据库"""
        return []

    def _granger_causality(self, time_series):
        """Granger因果检验"""
        return []

    def validate_pattern(
        self,
        pattern: EvolutionPattern,
        test_data: list[tuple[str, str, str]]
    ) -> bool:
        """验证模式有效性

        Args:
            pattern: 待验证模式
            test_data: 测试数据

        Returns:
            是否验证通过
        """
        # 统计检验
        observed = sum(1 for t in test_data if t in pattern.facts)
        expected = len(test_data) * pattern.confidence

        # 卡方检验
        chi2 = ((observed - expected) ** 2) / expected if expected > 0 else 0
        p_value = 1 - chi2.cdf(chi2, df=1)

        validated = p_value < 0.05
        pattern.validated = validated

        return validated
```

**API接口**:

```python
class PatternExtractorAPI:
    """PatternExtractor API端点定义"""

    @api_endpoint("POST", "/api/v1/evolution/patterns/extract")
    async def extract_patterns(
        self,
        request: PatternExtractionRequest
    ) -> PatternExtractionResponse:
        """提取进化模式

        Request:
            - domain: str | None - 领域过滤
            - time_window: (float, float) | None - 时间窗口
            - min_confidence: float - 最小置信度
            - min_frequency: int - 最小频率

        Response:
            - patterns: list[EvolutionPattern] - 提取的模式
            - metadata: dict - 元数据
        """

    @api_endpoint("POST", "/api/v1/evolution/patterns/validate")
    async def validate_pattern(
        self,
        request: PatternValidationRequest
    ) -> PatternValidationResponse:
        """验证模式有效性

        Request:
            - pattern_id: str - 模式ID
            - test_data: list[tuple] - 测试数据

        Response:
            - valid: bool - 是否有效
            - confidence: float - 置信度
        """

    @api_endpoint("GET", "/api/v1/evolution/patterns")
    async def list_patterns(
        self,
        request: PatternListRequest
    ) -> PatternListResponse:
        """列出已提取的模式

        Request:
            - pattern_type: PatternType | None - 类型过滤
            - domain: str | None - 领域过滤
            - limit: int - 返回数量限制
            - offset: int - 偏移量

        Response:
            - patterns: list[EvolutionPattern] - 模式列表
            - total: int - 总数
        """
```

### 2.2 BehaviorOptimizer - 行为优化器

**职责**: 基于提取的模式优化系统行为

```python
"""
BehaviorOptimizer — 知识驱动的行为优化

将提取的模式转化为:
1. 代码优化建议
2. 配置调整建议
3. 工作流优化建议
4. 架构改进建议
"""

@dataclass
class OptimizationProposal:
    """优化提案"""
    proposal_id: str
    target_component: str  # 目标组件
    optimization_type: OptimizationType  # CODE, CONFIG, WORKFLOW, ARCHITECTURE
    current_behavior: dict[str, Any]
    proposed_behavior: dict[str, Any]
    rationale: str  # 基于哪些模式
    expected_impact: ImpactAssessment
    confidence: float
    dependencies: list[str]
    risk_level: RiskLevel
    created_at: float

@dataclass
class ImpactAssessment:
    """影响评估"""
    performance_delta: float  # 性能变化百分比
    reliability_delta: float  # 可靠性变化百分比
    cost_delta: float  # 成本变化百分比
    complexity_delta: float  # 复杂度变化百分比

class OptimizationType(StrEnum):
    CODE = "code"
    CONFIG = "config"
    WORKFLOW = "workflow"
    ARCHITECTURE = "architecture"

class RiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class BehaviorOptimizer:
    """行为优化引擎"""

    def __init__(
        self,
        pattern_extractor: PatternExtractor,
        evolution_loop: EvolutionLoop,
        fact_graph: FactGraph
    ):
        self.pattern_extractor = pattern_extractor
        self.evolution_loop = evolution_loop
        self.fact_graph = fact_graph

    def generate_proposals(
        self,
        target_component: str,
        patterns: list[EvolutionPattern] | None = None
    ) -> list[OptimizationProposal]:
        """生成优化提案

        Args:
            target_component: 目标组件
            patterns: 使用的模式（None则自动提取）

        Returns:
            优化提案列表
        """
        if patterns is None:
            patterns = self.pattern_extractor.extract_patterns(
                domain=target_component
            )

        proposals = []

        # 分析当前行为
        current_behavior = self._analyze_current_behavior(target_component)

        # 为每个模式生成提案
        for pattern in patterns:
            proposal = self._pattern_to_proposal(
                pattern=pattern,
                target_component=target_component,
                current_behavior=current_behavior
            )
            if proposal:
                proposals.append(proposal)

        # 去重和排序
        proposals = self._deduplicate_proposals(proposals)
        proposals.sort(key=lambda p: p.confidence, reverse=True)

        return proposals

    def _analyze_current_behavior(
        self,
        component: str
    ) -> dict[str, Any]:
        """分析当前行为"""
        # 从FactGraph查询当前行为数据
        # 这里简化实现
        return {}

    def _pattern_to_proposal(
        self,
        pattern: EvolutionPattern,
        target_component: str,
        current_behavior: dict[str, Any]
    ) -> OptimizationProposal | None:
        """将模式转换为提案"""

        # 根据模式类型生成不同类型的提案
        if pattern.pattern_type == PatternType.SUCCESS:
            return self._generate_success_proposal(
                pattern, target_component, current_behavior
            )
        elif pattern.pattern_type == PatternType.FAILURE:
            return self._generate_failure_avoidance_proposal(
                pattern, target_component, current_behavior
            )
        elif pattern.pattern_type == PatternType.TREND:
            return self._generate_trend_following_proposal(
                pattern, target_component, current_behavior
            )
        elif pattern.pattern_type == PatternType.CORRELATION:
            return self._generate_correlation_exploitation_proposal(
                pattern, target_component, current_behavior
            )

        return None

    def _generate_success_proposal(
        self,
        pattern: EvolutionPattern,
        target_component: str,
        current_behavior: dict[str, Any]
    ) -> OptimizationProposal:
        """生成成功模式提案"""

        # 提取成功要素
        success_factors = self._extract_success_factors(pattern.facts)

        # 生成优化建议
        proposed_behavior = self._apply_success_factors(
            current_behavior,
            success_factors
        )

        # 评估影响
        impact = self._assess_impact(
            current_behavior,
            proposed_behavior,
            pattern
        )

        # 评估风险
        risk = self._assess_risk(
            current_behavior,
            proposed_behavior
        )

        return OptimizationProposal(
            proposal_id=uuid.uuid4().hex,
            target_component=target_component,
            optimization_type=self._infer_optimization_type(pattern),
            current_behavior=current_behavior,
            proposed_behavior=proposed_behavior,
            rationale=f"Based on successful pattern: {pattern.pattern_id}",
            expected_impact=impact,
            confidence=pattern.confidence,
            dependencies=self._extract_dependencies(pattern),
            risk_level=risk,
            created_at=time.time()
        )

    def _generate_failure_avoidance_proposal(
        self,
        pattern: EvolutionPattern,
        target_component: str,
        current_behavior: dict[str, Any]
    ) -> OptimizationProposal:
        """生成失败避免提案"""
        # 类似实现
        pass

    def _generate_trend_following_proposal(
        self,
        pattern: EvolutionPattern,
        target_component: str,
        current_behavior: dict[str, Any]
    ) -> OptimizationProposal:
        """生成趋势跟随提案"""
        pass

    def _generate_correlation_exploitation_proposal(
        self,
        pattern: EvolutionPattern,
        target_component: str,
        current_behavior: dict[str, Any]
    ) -> OptimizationProposal:
        """生成关联利用提案"""
        pass

    def _extract_success_factors(
        self,
        facts: list[tuple[str, str, str]]
    ) -> dict[str, Any]:
        """提取成功要素"""
        factors = {}

        for sub, pred, obj in facts:
            # 提取关键属性
            if pred == "has_property":
                factors[sub] = obj
            elif pred == "configured_with":
                factors.setdefault("config", {})[sub] = obj

        return factors

    def _apply_success_factors(
        self,
        current: dict[str, Any],
        factors: dict[str, Any]
    ) -> dict[str, Any]:
        """应用成功要素"""
        proposed = current.copy()

        # 合并配置
        if "config" in factors:
            proposed.setdefault("config", {}).update(factors["config"])

        # 更新属性
        for key, value in factors.items():
            if key != "config":
                proposed[key] = value

        return proposed

    def _assess_impact(
        self,
        current: dict[str, Any],
        proposed: dict[str, Any],
        pattern: EvolutionPattern
    ) -> ImpactAssessment:
        """评估优化影响"""

        # 基于历史数据评估
        similar_cases = self.fact_graph.query_similar_changes(
            current=current,
            proposed=proposed
        )

        if not similar_cases:
            # 默认保守估计
            return ImpactAssessment(
                performance_delta=0.05,
                reliability_delta=0.0,
                cost_delta=-0.02,
                complexity_delta=0.01
            )

        # 聚合历史影响
        return ImpactAssessment(
            performance_delta=np.mean([c.get("perf_delta", 0) for c in similar_cases]),
            reliability_delta=np.mean([c.get("reliability_delta", 0) for c in similar_cases]),
            cost_delta=np.mean([c.get("cost_delta", 0) for c in similar_cases]),
            complexity_delta=np.mean([c.get("complexity_delta", 0) for c in similar_cases])
        )

    def _assess_risk(
        self,
        current: dict[str, Any],
        proposed: dict[str, Any]
    ) -> RiskLevel:
        """评估风险等级"""

        # 风险因素
        risk_factors = 0

        # 1. 变更幅度
        change_magnitude = self._compute_change_magnitude(current, proposed)
        if change_magnitude > 0.5:
            risk_factors += 2
        elif change_magnitude > 0.2:
            risk_factors += 1

        # 2. 历史失败率
        failure_rate = self._get_historical_failure_rate(current, proposed)
        if failure_rate > 0.3:
            risk_factors += 2
        elif failure_rate > 0.1:
            risk_factors += 1

        # 3. 依赖复杂度
        dependency_count = len(self._get_dependencies(proposed))
        if dependency_count > 10:
            risk_factors += 2
        elif dependency_count > 5:
            risk_factors += 1

        # 风险等级判定
        if risk_factors >= 5:
            return RiskLevel.CRITICAL
        elif risk_factors >= 3:
            return RiskLevel.HIGH
        elif risk_factors >= 1:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW

    def _infer_optimization_type(
        self,
        pattern: EvolutionPattern
    ) -> OptimizationType:
        """推断优化类型"""
        # 基于模式内容推断
        for sub, pred, obj in pattern.facts:
            if "config" in sub.lower() or "config" in pred.lower():
                return OptimizationType.CONFIG
            if "workflow" in sub.lower() or "flow" in pred.lower():
                return OptimizationType.WORKFLOW
            if "architecture" in sub.lower() or "design" in pred.lower():
                return OptimizationType.ARCHITECTURE

        return OptimizationType.CODE

    def _extract_dependencies(
        self,
        pattern: EvolutionPattern
    ) -> list[str]:
        """提取依赖关系"""
        deps = set()

        for sub, pred, obj in pattern.facts:
            if pred == "depends_on":
                deps.add(obj)
            elif pred == "required_by":
                deps.add(sub)

        return list(deps)

    def _deduplicate_proposals(
        self,
        proposals: list[OptimizationProposal]
    ) -> list[OptimizationProposal]:
        """去重提案"""
        seen = set()
        unique = []

        for proposal in proposals:
            # 使用行为哈希去重
            behavior_hash = hash(json.dumps(
                proposal.proposed_behavior,
                sort_keys=True
            ))

            if behavior_hash not in seen:
                seen.add(behavior_hash)
                unique.append(proposal)

        return unique

    def _compute_change_magnitude(
        self,
        current: dict[str, Any],
        proposed: dict[str, Any]
    ) -> float:
        """计算变更幅度"""
        # 简化实现
        return 0.1

    def _get_historical_failure_rate(
        self,
        current: dict[str, Any],
        proposed: dict[str, Any]
    ) -> float:
        """获取历史失败率"""
        return 0.05

    def _get_dependencies(
        self,
        proposed: dict[str, Any]
    ) -> list[str]:
        """获取依赖"""
        return []

    def apply_proposal(
        self,
        proposal: OptimizationProposal,
        dry_run: bool = True
    ) -> dict[str, Any]:
        """应用优化提案

        Args:
            proposal: 优化提案
            dry_run: 是否为试运行

        Returns:
            应用结果
        """

        # 权限检查
        if not self._check_permission(proposal):
            return {"status": "error", "message": "Permission denied"}

        # 风险检查
        if proposal.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            # 需要审批
            approval_status = self._request_approval(proposal)
            if not approval_status.get("approved"):
                return {
                    "status": "pending_approval",
                    "approval_id": approval_status.get("approval_id")
                }

        # 转换为EvolutionCandidate
        candidate = EvolutionCandidate(
            source_file=proposal.target_component,
            proposed_change=json.dumps(proposal.proposed_behavior),
            rationale=proposal.rationale,
            fitness_score=proposal.confidence
        )

        # 通过EvolutionLoop应用
        result = self.evolution_loop.apply_candidate(candidate, dry_run=dry_run)

        # 记录到FactGraph
        self._record_optimization(proposal, result)

        return {
            "status": "applied" if result.accepted else "rejected",
            "result": result
        }

    def _check_permission(self, proposal: OptimizationProposal) -> bool:
        """检查权限"""
        # 基于RBAC检查
        return True

    def _request_approval(self, proposal: OptimizationProposal) -> dict[str, Any]:
        """请求审批"""
        # 创建ADR
        from organs.D_Governance.organs.adr_storage import SQLiteADRStorage

        adr_storage = SQLiteADRStorage()
        adr = adr_storage.create(
            title=f"Optimization: {proposal.target_component}",
            context=f"Risk Level: {proposal.risk_level}\n"
                   f"Expected Impact: {proposal.expected_impact}\n"
                   f"Confidence: {proposal.confidence}",
            author="@BehaviorOptimizer"
        )

        return {"approved": False, "approval_id": adr.id}

    def _record_optimization(
        self,
        proposal: OptimizationProposal,
        result: EvolutionResult
    ) -> None:
        """记录优化到FactGraph"""
        # 存储优化三元组
        self.fact_graph.add_fact(
            sub=proposal.target_component,
            pred="optimized_with",
            obj=proposal.proposal_id,
            metadata={
                "accepted": result.accepted,
                "confidence": proposal.confidence,
                "risk_level": proposal.risk_level,
                "timestamp": time.time()
            }
        )
```

**API接口**:

```python
class BehaviorOptimizerAPI:
    """BehaviorOptimizer API端点"""

    @api_endpoint("POST", "/api/v1/evolution/optimizations/generate")
    async def generate_proposals(
        self,
        request: ProposalGenerationRequest
    ) -> ProposalGenerationResponse:
        """生成优化提案"""

    @api_endpoint("POST", "/api/v1/evolution/optimizations/apply")
    async def apply_proposal(
        self,
        request: ProposalApplicationRequest
    ) -> ProposalApplicationResponse:
        """应用优化提案"""

    @api_endpoint("GET", "/api/v1/evolution/optimizations")
    async def list_proposals(
        self,
        request: ProposalListRequest
    ) -> ProposalListResponse:
        """列出优化提案"""

    @api_endpoint("GET", "/api/v1/evolution/optimizations/{proposal_id}")
    async def get_proposal(
        self,
        proposal_id: str
    ) -> ProposalDetailResponse:
        """获取提案详情"""
```

### 2.3 ADRGenerator - ADR自动生成器

**职责**: 基于知识自动生成架构决策记录

```python
"""
ADRGenerator — 自动化架构决策记录生成

从进化过程中自动生成ADR:
1. 捕获决策上下文
2. 生成决策内容
3. 记录后果
4. 跟踪决策状态
"""

@dataclass
class ADRDraft:
    """ADR草稿"""
    draft_id: str
    title: str
    status: str  # DRAFT, REVIEW, DECIDED
    context: str
    decision: str
    consequences: str
    alternatives: list[str]
    related_patterns: list[str]
    source_proposals: list[str]
    metadata: dict[str, Any]
    created_at: float

class ADRGenerator:
    """ADR自动生成引擎"""

    def __init__(
        self,
        fact_graph: FactGraph,
        adr_storage: SQLiteADRStorage,
        llm_provider: LLMProvider | None = None
    ):
        self.fact_graph = fact_graph
        self.adr_storage = adr_storage
        self.llm_provider = llm_provider

    def generate_from_proposals(
        self,
        proposals: list[OptimizationProposal]
    ) -> list[ADRDraft]:
        """从优化提案生成ADR

        Args:
            proposals: 优化提案列表

        Returns:
            生成的ADR草稿列表
        """
        drafts = []

        # 按目标组件分组
        grouped = self._group_by_component(proposals)

        for component, component_proposals in grouped.items():
            # 检查是否已有相关ADR
            existing_adr = self._find_existing_adr(component)
            if existing_adr:
                # 更新现有ADR
                draft = self._update_adr(existing_adr, component_proposals)
            else:
                # 创建新ADR
                draft = self._create_adr(component, component_proposals)

            drafts.append(draft)

        return drafts

    def generate_from_pattern(
        self,
        pattern: EvolutionPattern
    ) -> ADRDraft:
        """从模式生成ADR

        Args:
            pattern: 进化模式

        Returns:
            ADR草稿
        """

        # 提取决策要素
        context = self._extract_pattern_context(pattern)
        decision = self._extract_pattern_decision(pattern)
        consequences = self._extract_pattern_consequences(pattern)
        alternatives = self._extract_pattern_alternatives(pattern)

        # 生成标题
        title = self._generate_title(pattern, decision)

        draft = ADRDraft(
            draft_id=uuid.uuid4().hex,
            title=title,
            status="DRAFT",
            context=context,
            decision=decision,
            consequences=consequences,
            alternatives=alternatives,
            related_patterns=[pattern.pattern_id],
            source_proposals=[],
            metadata={
                "pattern_type": pattern.pattern_type,
                "confidence": pattern.confidence,
                "frequency": pattern.frequency
            },
            created_at=time.time()
        )

        return draft

    def generate_from_evolution(
        self,
        evolution_result: EvolutionResult
    ) -> ADRDraft:
        """从进化结果生成ADR

        Args:
            evolution_result: 进化结果

        Returns:
            ADR草稿
        """

        candidate = evolution_result.candidate

        # 构建上下文
        context = f"""
## Context

**Component**: {candidate.source_file}

**Problem**:
The component requires optimization based on observed patterns.

**Pattern Analysis**:
{candidate.rationale}

**Fitness Score**: {candidate.fitness_score:.2f}
        """.strip()

        # 构建决策
        decision = f"""
## Decision

We will apply the following optimization to `{candidate.source_file}`:

```python
{candidate.proposed_change}
```

**Rationale**: {candidate.rationale}
        """.strip()

        # 构建后果
        consequences = self._generate_consequences(evolution_result)

        draft = ADRDraft(
            draft_id=uuid.uuid4().hex,
            title=f"Optimize {candidate.source_file}",
            status="DECIDED" if evolution_result.accepted else "DRAFT",
            context=context,
            decision=decision,
            consequences=consequences,
            alternatives=[],
            related_patterns=[],
            source_proposals=[],
            metadata={
                "evolution_result": {
                    "accepted": evolution_result.accepted,
                    "timestamp": evolution_result.timestamp
                }
            },
            created_at=time.time()
        )

        return draft

    def _group_by_component(
        self,
        proposals: list[OptimizationProposal]
    ) -> dict[str, list[OptimizationProposal]]:
        """按组件分组"""
        grouped = {}
        for proposal in proposals:
            grouped.setdefault(proposal.target_component, []).append(proposal)
        return grouped

    def _find_existing_adr(self, component: str) -> ADRRecord | None:
        """查找现有ADR"""
        adrs = self.adr_storage.search(component)
        # 过滤未过期的ADR
        valid_adrs = [
            adr for adr in adrs
            if adr.status != "SUPERSEDED"
        ]
        return valid_adrs[0] if valid_adrs else None

    def _create_adr(
        self,
        component: str,
        proposals: list[OptimizationProposal]
    ) -> ADRDraft:
        """创建新ADR"""

        # 选择最佳提案
        best_proposal = max(proposals, key=lambda p: p.confidence)

        # 生成各部分
        context = self._generate_context(component, proposals)
        decision = self._generate_decision(best_proposal)
        consequences = self._generate_proposal_consequences(best_proposal)
        alternatives = self._generate_alternatives(proposals, best_proposal)

        draft = ADRDraft(
            draft_id=uuid.uuid4().hex,
            title=f"Optimize {component}",
            status="DRAFT",
            context=context,
            decision=decision,
            consequences=consequences,
            alternatives=alternatives,
            related_patterns=[],
            source_proposals=[p.proposal_id for p in proposals],
            metadata={
                "component": component,
                "proposal_count": len(proposals)
            },
            created_at=time.time()
        )

        return draft

    def _update_adr(
        self,
        existing_adr: ADRRecord,
        new_proposals: list[OptimizationProposal]
    ) -> ADRDraft:
        """更新现有ADR"""

        # 追加新选项
        new_alternatives = [
            f"Alternative {len(existing_adr.consequences) + i + 1}: {p.rationale}"
            for i, p in enumerate(new_proposals)
        ]

        draft = ADRDraft(
            draft_id=existing_adr.id,
            title=existing_adr.title,
            status="REVIEW",  # 更新后进入审核状态
            context=existing_adr.context,
            decision=existing_adr.decision,
            consequences=existing_adr.consequences,
            alternatives=new_alternatives,
            related_patterns=[],
            source_proposals=[p.proposal_id for p in new_proposals],
            metadata={
                "updated_from": existing_adr.id,
                "proposal_count": len(new_proposals)
            },
            created_at=time.time()
        )

        return draft

    def _extract_pattern_context(self, pattern: EvolutionPattern) -> str:
        """提取模式上下文"""
        return f"""
## Context

Observed pattern with high confidence ({pattern.confidence:.2%}) and frequency ({pattern.frequency} occurrences).

**Pattern Facts**:
{self._format_facts(pattern.facts)}

**Source Context**:
{json.dumps(pattern.source_context, indent=2)}
        """.strip()

    def _extract_pattern_decision(self, pattern: EvolutionPattern) -> str:
        """提取模式决策"""
        return f"""
## Decision

Adopt the following pattern as a best practice:

{self._format_facts(pattern.facts)}

**Expected Benefits**:
- Improved reliability based on {pattern.frequency} successful applications
- Validated with {pattern.confidence:.2%} confidence
        """.strip()

    def _extract_pattern_consequences(self, pattern: EvolutionPattern) -> str:
        """提取模式后果"""
        return """
## Consequences

**Positive**:
- Established pattern with proven track record
- Reduces risk of failure

**Negative**:
- May require refactoring existing code
- Potential learning curve

**Neutral**:
- No significant impact on performance
        """.strip()

    def _extract_pattern_alternatives(self, pattern: EvolutionPattern) -> list[str]:
        """提取模式替代方案"""
        # 查找相似但不同的模式
        similar_patterns = self.fact_graph.query_similar_patterns(pattern)

        alternatives = []
        for similar in similar_patterns[:3]:
            alternatives.append(
                f"Alternative approach: {similar.pattern_id} "
                f"(confidence: {similar.confidence:.2%})"
            )

        return alternatives

    def _generate_title(self, pattern: EvolutionPattern, decision: str) -> str:
        """生成标题"""
        # 基于模式类型和内容生成
        if pattern.pattern_type == PatternType.SUCCESS:
            return f"Adopt {pattern.pattern_id[:8]} Success Pattern"
        elif pattern.pattern_type == PatternType.TREND:
            return f"Follow {pattern.pattern_id[:8]} Trend Pattern"
        else:
            return f"Consider {pattern.pattern_id[:8]} Pattern"

    def _generate_context(
        self,
        component: str,
        proposals: list[OptimizationProposal]
    ) -> str:
        """生成上下文"""
        return f"""
## Context

**Target Component**: {component}

**Analysis**: Generated {len(proposals)} optimization proposals based on:
- Historical performance data
- FactGraph pattern analysis
- Best practices from similar components

**Key Issues Identified**:
{self._format_issues(proposals)}
        """.strip()

    def _generate_decision(self, proposal: OptimizationProposal) -> str:
        """生成决策内容"""
        return f"""
## Decision

Adopt the following optimization:

**Type**: {proposal.optimization_type}
**Confidence**: {proposal.confidence:.2%}
**Risk Level**: {proposal.risk_level}

**Current Behavior**:
```json
{json.dumps(proposal.current_behavior, indent=2)}
```

**Proposed Behavior**:
```json
{json.dumps(proposal.proposed_behavior, indent=2)}
```

**Rationale**: {proposal.rationale}
        """.strip()

    def _generate_proposal_consequences(self, proposal: OptimizationProposal) -> str:
        """生成提案后果"""
        impact = proposal.expected_impact

        return f"""
## Consequences

**Performance Impact**: {impact.performance_delta:+.1%}
**Reliability Impact**: {impact.reliability_delta:+.1%}
**Cost Impact**: {impact.cost_delta:+.1%}
**Complexity Impact**: {impact.complexity_delta:+.1%}

**Risk Level**: {proposal.risk_level}

**Dependencies**: {", ".join(proposal.dependencies) if proposal.dependencies else "None"}
        """.strip()

    def _generate_alternatives(
        self,
        proposals: list[OptimizationProposal],
        selected: OptimizationProposal
    ) -> list[str]:
        """生成替代方案"""
        alternatives = []

        for proposal in proposals:
            if proposal.proposal_id != selected.proposal_id:
                alternatives.append(
                    f"Alternative: {proposal.rationale} "
                    f"(confidence: {proposal.confidence:.2%}, risk: {proposal.risk_level})"
                )

        return alternatives

    def _generate_consequences(self, result: EvolutionResult) -> str:
        """生成进化后果"""
        report = result.audit_report

        return f"""
## Consequences

**Acceptance**: {"Accepted" if result.accepted else "Rejected"}

**Audit Checks**:
{chr(10).join(f"- {check}" for check in report.get("checks", []))}

**Warnings**:
{chr(10).join(f"- {w}" for w in report.get("warnings", [])) if report.get("warnings") else "None"}

**Errors**:
{chr(10).join(f"- {e}" for e in report.get("errors", [])) if report.get("errors") else "None"}
        """.strip()

    def _format_facts(self, facts: list[tuple[str, str, str]]) -> str:
        """格式化三元组"""
        lines = []
        for sub, pred, obj in facts:
            lines.append(f"- {sub} {pred} {obj}")
        return "\n".join(lines)

    def _format_issues(self, proposals: list[OptimizationProposal]) -> str:
        """格式化问题列表"""
        issues = []
        for p in proposals[:5]:  # 最多5个
            issues.append(f"- {p.rationale}")
        return "\n".join(issues)

    def submit_for_review(self, draft: ADRDraft) -> ADRRecord:
        """提交ADR审核

        Args:
            draft: ADR草稿

        Returns:
            创建的ADR记录
        """

        # 创建ADR
        adr = self.adr_storage.create(
            title=draft.title,
            context=draft.context,
            author="@ADRGenerator"
        )

        # 更新决策和后果
        self.adr_storage.update(
            adr.id,
            decision=draft.decision,
            consequences=draft.consequences
        )

        # 保存草稿元数据到FactGraph
        self.fact_graph.add_fact(
            sub=adr.id,
            pred="generated_from",
            obj="ADRGenerator",
            metadata=draft.metadata
        )

        # 关联模式
        for pattern_id in draft.related_patterns:
            self.fact_graph.add_fact(
                sub=adr.id,
                pred="based_on_pattern",
                obj=pattern_id
            )

        # 关联提案
        for proposal_id in draft.source_proposals:
            self.fact_graph.add_fact(
                sub=adr.id,
                pred="generated_from_proposal",
                obj=proposal_id
            )

        return adr

    def update_adr_status(
        self,
        adr_id: str,
        new_status: str
    ) -> bool:
        """更新ADR状态

        Args:
            adr_id: ADR ID
            new_status: 新状态 (REVIEW, DECIDED, SUPERSEDED)

        Returns:
            是否成功
        """
        return self.adr_storage.transition(adr_id, new_status)
```

**API接口**:

```python
class ADRGeneratorAPI:
    """ADRGenerator API端点"""

    @api_endpoint("POST", "/api/v1/governance/adrs/generate")
    async def generate_adrs(
        self,
        request: ADRGenerationRequest
    ) -> ADRGenerationResponse:
        """生成ADR"""

    @api_endpoint("POST", "/api/v1/governance/adrs/{draft_id}/submit")
    async def submit_adr(
        self,
        draft_id: str
    ) -> ADRSubmissionResponse:
        """提交ADR审核"""

    @api_endpoint("POST", "/api/v1/governance/adrs/{adr_id}/status")
    async def update_adr_status(
        self,
        adr_id: str,
        new_status: str
    ) -> ADRStatusUpdateResponse:
        """更新ADR状态"""
```

### 2.4 SkillDistiller - 技能蒸馏器

**职责**: 从成功进化中蒸馏可复用技能

```python
"""
SkillDistiller — 技能蒸馏引擎

从成功的进化中提取:
1. 代码模式
2. 配置模板
3. 工作流模板
4. 决策启发式
"""

@dataclass
class DistilledSkill:
    """蒸馏出的技能"""
    skill_id: str
    skill_type: SkillType
    name: str
    description: str
    pattern: dict[str, Any]  # 技能模式
    template: str | None  # 模板（如果适用）
    success_rate: float
    usage_count: int
    source_evolutions: list[str]
    metadata: dict[str, Any]
    created_at: float

class SkillType(StrEnum):
    CODE_PATTERN = "code_pattern"
    CONFIG_TEMPLATE = "config_template"
    WORKFLOW_TEMPLATE = "workflow_template"
    DECISION_HEURISTIC = "decision_heuristic"
    ARCHITECTURAL_PATTERN = "architectural_pattern"

class SkillDistiller:
    """技能蒸馏引擎"""

    def __init__(
        self,
        fact_graph: FactGraph,
        skill_registry: "SkillRegistry"
    ):
        self.fact_graph = fact_graph
        self.skill_registry = skill_registry

    def distill_from_evolution(
        self,
        evolution_result: EvolutionResult,
        context: dict[str, Any]
    ) -> DistilledSkill | None:
        """从进化结果蒸馏技能

        Args:
            evolution_result: 进化结果
            context: 上下文信息

        Returns:
            蒸馏出的技能（如果成功）
        """

        if not evolution_result.accepted:
            return None

        # 分析成功要素
        success_factors = self._analyze_success_factors(
            evolution_result,
            context
        )

        # 确定技能类型
        skill_type = self._classify_skill_type(success_factors)

        # 提取技能模式
        pattern = self._extract_pattern(success_factors, skill_type)

        # 生成模板（如果适用）
        template = self._generate_template(pattern, skill_type)

        # 计算成功率
        success_rate = self._estimate_success_rate(pattern)

        skill = DistilledSkill(
            skill_id=uuid.uuid4().hex,
            skill_type=skill_type,
            name=self._generate_name(pattern, skill_type),
            description=self._generate_description(success_factors),
            pattern=pattern,
            template=template,
            success_rate=success_rate,
            usage_count=0,
            source_evolutions=[evolution_result.candidate.source_file],
            metadata={
                "extracted_at": time.time(),
                "confidence": evolution_result.candidate.fitness_score
            },
            created_at=time.time()
        )

        # 注册技能
        self.skill_registry.register(skill)

        # 记录到FactGraph
        self._record_skill(skill, evolution_result)

        return skill

    def distill_from_pattern(
        self,
        pattern: EvolutionPattern
    ) -> list[DistilledSkill]:
        """从模式蒸馏技能

        Args:
            pattern: 进化模式

        Returns:
            蒸馏出的技能列表
        """

        if pattern.pattern_type != PatternType.SUCCESS:
            return []

        skills = []

        # 分析模式结构
        for sub, pred, obj in pattern.facts:
            # 尝试不同类型的蒸馏
            if self._is_code_pattern(sub, pred, obj):
                skill = self._distill_code_pattern(sub, pred, obj, pattern)
                if skill:
                    skills.append(skill)
            elif self._is_config_pattern(sub, pred, obj):
                skill = self._distill_config_pattern(sub, pred, obj, pattern)
                if skill:
                    skills.append(skill)
            elif self._is_workflow_pattern(sub, pred, obj):
                skill = self._distill_workflow_pattern(sub, pred, obj, pattern)
                if skill:
                    skills.append(skill)

        return skills

    def _analyze_success_factors(
        self,
        result: EvolutionResult,
        context: dict[str, Any]
    ) -> dict[str, Any]:
        """分析成功要素"""

        candidate = result.candidate

        factors = {
            "source_file": candidate.source_file,
            "change_type": self._classify_change_type(candidate),
            "rationale_keywords": self._extract_keywords(candidate.rationale),
            "fitness_score": candidate.fitness_score,
            "audit_passed": result.audit_report.get("passed", False),
            "context_domain": context.get("domain", "unknown")
        }

        return factors

    def _classify_change_type(self, candidate: EvolutionCandidate) -> str:
        """分类变更类型"""
        change = candidate.proposed_change.lower()

        if "refactor" in change:
            return "refactoring"
        elif "add type hint" in change:
            return "type_annotation"
        elif "fix" in change:
            return "bugfix"
        elif "optimize" in change or "performance" in change:
            return "optimization"
        else:
            return "general"

    def _extract_keywords(self, text: str) -> list[str]:
        """提取关键词"""
        # 简化实现
        words = text.lower().split()
        keywords = [w for w in words if len(w) > 4]
        return keywords[:10]

    def _classify_skill_type(self, factors: dict[str, Any]) -> SkillType:
        """分类技能类型"""
        change_type = factors.get("change_type", "")
        keywords = factors.get("rationale_keywords", [])

        if "config" in " ".join(keywords):
            return SkillType.CONFIG_TEMPLATE
        elif change_type == "refactoring":
            return SkillType.CODE_PATTERN
        elif "workflow" in " ".join(keywords):
            return SkillType.WORKFLOW_TEMPLATE
        else:
            return SkillType.DECISION_HEURISTIC

    def _extract_pattern(
        self,
        factors: dict[str, Any],
        skill_type: SkillType
    ) -> dict[str, Any]:
        """提取技能模式"""
        return {
            "change_type": factors.get("change_type"),
            "keywords": factors.get("rationale_keywords"),
            "domain": factors.get("context_domain"),
            "fitness_threshold": factors.get("fitness_score"),
        }

    def _generate_template(
        self,
        pattern: dict[str, Any],
        skill_type: SkillType
    ) -> str | None:
        """生成技能模板"""
        if skill_type == SkillType.CODE_PATTERN:
            return self._generate_code_template(pattern)
        elif skill_type == SkillType.CONFIG_TEMPLATE:
            return self._generate_config_template(pattern)
        elif skill_type == SkillType.WORKFLOW_TEMPLATE:
            return self._generate_workflow_template(pattern)
        return None

    def _generate_code_template(self, pattern: dict[str, Any]) -> str:
        """生成代码模板"""
        return f"""
# Code Pattern: {pattern.get('change_type', 'unknown')}
# Domain: {pattern.get('domain', 'general')}

# Apply this pattern when:
# - Keywords match: {', '.join(pattern.get('keywords', []))}
# - Expected fitness: > {pattern.get('fitness_threshold', 0.5)}

def apply_{pattern.get('change_type', 'pattern').lower()}(target):
    '''Apply the {pattern.get('change_type')} pattern'''
    # Implementation here
    pass
        """.strip()

    def _generate_config_template(self, pattern: dict[str, Any]) -> str:
        """生成配置模板"""
        return f"""
# Config Template for {pattern.get('domain', 'general')}
# Minimum fitness threshold: {pattern.get('fitness_threshold', 0.5)}

[{pattern.get('domain', 'general')}]
# Configuration based on successful patterns
pattern_type = {pattern.get('change_type', 'unknown')}
keywords = {pattern.get('keywords', [])}
        """.strip()

    def _generate_workflow_template(self, pattern: dict[str, Any]) -> str:
        """生成工作流模板"""
        return f"""
# Workflow Template
# Domain: {pattern.get('domain', 'general')}

1. Identify patterns matching: {', '.join(pattern.get('keywords', []))}
2. Verify fitness threshold: > {pattern.get('fitness_threshold', 0.5)}
3. Apply change: {pattern.get('change_type', 'unknown')}
4. Validate and monitor
        """.strip()

    def _estimate_success_rate(self, pattern: dict[str, Any]) -> float:
        """估算成功率"""
        # 基于历史数据
        base_rate = 0.7

        # 根据fitness调整
        fitness = pattern.get("fitness_threshold", 0.5)
        return base_rate * (0.5 + fitness)

    def _generate_name(self, pattern: dict[str, Any], skill_type: SkillType) -> str:
        """生成技能名称"""
        change_type = pattern.get("change_type", "pattern")
        domain = pattern.get("domain", "general")

        return f"{domain}_{change_type}_{skill_type}"

    def _generate_description(self, factors: dict[str, Any]) -> str:
        """生成技能描述"""
        return f"""
Automatically distilled skill from successful evolution.

Change Type: {factors.get('change_type')}
Domain: {factors.get('context_domain')}
Fitness Score: {factors.get('fitness_score'):.2f}

Keywords: {', '.join(factors.get('rationale_keywords', []))}
        """.strip()

    def _is_code_pattern(self, sub: str, pred: str, obj: str) -> bool:
        """判断是否为代码模式"""
        code_indicators = ["function", "class", "method", "refactor", "optimize"]
        return any(indicator in sub.lower() or indicator in obj.lower()
                   for indicator in code_indicators)

    def _is_config_pattern(self, sub: str, pred: str, obj: str) -> bool:
        """判断是否为配置模式"""
        config_indicators = ["config", "setting", "parameter", "option"]
        return any(indicator in sub.lower() or indicator in pred.lower() or indicator in obj.lower()
                   for indicator in config_indicators)

    def _is_workflow_pattern(self, sub: str, pred: str, obj: str) -> bool:
        """判断是否为工作流模式"""
        workflow_indicators = ["workflow", "pipeline", "process", "step"]
        return any(indicator in sub.lower() or indicator in pred.lower()
                   for indicator in workflow_indicators)

    def _distill_code_pattern(
        self,
        sub: str,
        pred: str,
        obj: str,
        pattern: EvolutionPattern
    ) -> DistilledSkill | None:
        """蒸馏代码模式"""
        skill = DistilledSkill(
            skill_id=uuid.uuid4().hex,
            skill_type=SkillType.CODE_PATTERN,
            name=f"code_pattern_{sub[:20]}",
            description=f"Code pattern distilled from {pattern.pattern_id}",
            pattern={"subject": sub, "predicate": pred, "object": obj},
            template=None,
            success_rate=pattern.confidence,
            usage_count=0,
            source_evolutions=[pattern.pattern_id],
            metadata={"pattern_type": pattern.pattern_type},
            created_at=time.time()
        )
        return skill

    def _distill_config_pattern(
        self,
        sub: str,
        pred: str,
        obj: str,
        pattern: EvolutionPattern
    ) -> DistilledSkill | None:
        """蒸馏配置模式"""
        # 类似实现
        pass

    def _distill_workflow_pattern(
        self,
        sub: str,
        pred: str,
        obj: str,
        pattern: EvolutionPattern
    ) -> DistilledSkill | None:
        """蒸馏工作流模式"""
        pass

    def _record_skill(
        self,
        skill: DistilledSkill,
        evolution_result: EvolutionResult
    ) -> None:
        """记录技能到FactGraph"""
        self.fact_graph.add_fact(
            sub=skill.skill_id,
            pred="distilled_from",
            obj=evolution_result.candidate.source_file,
            metadata={
                "skill_type": skill.skill_type,
                "success_rate": skill.success_rate,
                "timestamp": skill.created_at
            }
        )

        # 记录技能属性
        for key, value in skill.pattern.items():
            self.fact_graph.add_fact(
                sub=skill.skill_id,
                pred=f"has_{key}",
                obj=str(value)
            )

    def find_applicable_skills(
        self,
        context: dict[str, Any]
    ) -> list[DistilledSkill]:
        """查找适用技能

        Args:
            context: 当前上下文

        Returns:
            适用技能列表
        """

        # 从FactGraph查询相关技能
        domain = context.get("domain", "unknown")
        change_type = context.get("change_type", "unknown")

        skills = self.skill_registry.query(
            skill_type=None,  # 任意类型
            domain=domain,
            min_success_rate=0.6
        )

        # 过滤适用技能
        applicable = []
        for skill in skills:
            if self._is_skill_applicable(skill, context):
                applicable.append(skill)

        # 按成功率排序
        applicable.sort(key=lambda s: s.success_rate, reverse=True)

        return applicable

    def _is_skill_applicable(
        self,
        skill: DistilledSkill,
        context: dict[str, Any]
    ) -> bool:
        """判断技能是否适用"""
        # 简化实现
        return True

    def apply_skill(
        self,
        skill: DistilledSkill,
        target: str,
        dry_run: bool = True
    ) -> dict[str, Any]:
        """应用技能

        Args:
            skill: 要应用的技能
            target: 目标组件
            dry_run: 是否为试运行

        Returns:
            应用结果
        """

        # 增加使用计数
        skill.usage_count += 1
        self.skill_registry.update(skill)

        # 记录应用
        self.fact_graph.add_fact(
            sub=target,
            pred="applied_skill",
            obj=skill.skill_id,
            metadata={
                "dry_run": dry_run,
                "timestamp": time.time()
            }
        )

        # 如果有模板，生成建议
        if skill.template:
            return {
                "status": "suggested",
                "template": skill.template,
                "expected_success_rate": skill.success_rate
            }

        return {
            "status": "applied",
            "skill_id": skill.skill_id,
            "usage_count": skill.usage_count
        }

    def refine_skill(
        self,
        skill_id: str,
        feedback: dict[str, Any]
    ) -> DistilledSkill:
        """根据反馈精炼技能

        Args:
            skill_id: 技能ID
            feedback: 反馈信息

        Returns:
            更新后的技能
        """

        skill = self.skill_registry.get(skill_id)
        if not skill:
            raise ValueError(f"Skill {skill_id} not found")

        # 更新成功率
        if "success" in feedback:
            # 指数移动平均
            alpha = 0.1
            skill.success_rate = (
                alpha * feedback["success"] +
                (1 - alpha) * skill.success_rate
            )

        # 更新元数据
        skill.metadata.setdefault("feedback_history", []).append({
            "timestamp": time.time(),
            "feedback": feedback
        })

        # 保存更新
        self.skill_registry.update(skill)

        return skill


class SkillRegistry:
    """技能注册表"""

    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or "data/db/evolution/skills.db"
        self._init_db()

    def _init_db(self):
        """初始化数据库"""
        import sqlite3

        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS skills (
                skill_id TEXT PRIMARY KEY,
                skill_type TEXT NOT NULL,
                name TEXT NOT NULL,
                description TEXT,
                pattern TEXT NOT NULL,
                template TEXT,
                success_rate REAL NOT NULL DEFAULT 0.0,
                usage_count INTEGER NOT NULL DEFAULT 0,
                source_evolutions TEXT,
                metadata TEXT,
                created_at REAL NOT NULL
            )
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_skill_type
            ON skills(skill_type)
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_success_rate
            ON skills(success_rate)
        """)
        conn.commit()
        conn.close()

    def register(self, skill: DistilledSkill) -> None:
        """注册技能"""
        import sqlite3
        import json

        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            INSERT OR REPLACE INTO skills
            (skill_id, skill_type, name, description, pattern, template,
             success_rate, usage_count, source_evolutions, metadata, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            skill.skill_id,
            skill.skill_type,
            skill.name,
            skill.description,
            json.dumps(skill.pattern),
            skill.template,
            skill.success_rate,
            skill.usage_count,
            json.dumps(skill.source_evolutions),
            json.dumps(skill.metadata),
            skill.created_at
        ))
        conn.commit()
        conn.close()

    def get(self, skill_id: str) -> DistilledSkill | None:
        """获取技能"""
        import sqlite3
        import json

        conn = sqlite3.connect(self.db_path)
        row = conn.execute(
            "SELECT * FROM skills WHERE skill_id = ?",
            (skill_id,)
        ).fetchone()
        conn.close()

        if not row:
            return None

        return DistilledSkill(
            skill_id=row[0],
            skill_type=row[1],
            name=row[2],
            description=row[3],
            pattern=json.loads(row[4]),
            template=row[5],
            success_rate=row[6],
            usage_count=row[7],
            source_evolutions=json.loads(row[8]),
            metadata=json.loads(row[9]),
            created_at=row[10]
        )

    def query(
        self,
        skill_type: SkillType | None = None,
        domain: str | None = None,
        min_success_rate: float = 0.0
    ) -> list[DistilledSkill]:
        """查询技能"""
        import sqlite3
        import json

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row

        query = "SELECT * FROM skills WHERE success_rate >= ?"
        params = [min_success_rate]

        if skill_type:
            query += " AND skill_type = ?"
            params.append(skill_type)

        if domain:
            query += " AND pattern LIKE ?"
            params.append(f'%"domain": "{domain}"%')

        rows = conn.execute(query, params).fetchall()
        conn.close()

        skills = []
        for row in rows:
            skills.append(DistilledSkill(
                skill_id=row[0],
                skill_type=row[1],
                name=row[2],
                description=row[3],
                pattern=json.loads(row[4]),
                template=row[5],
                success_rate=row[6],
                usage_count=row[7],
                source_evolutions=json.loads(row[8]),
                metadata=json.loads(row[9]),
                created_at=row[10]
            ))

        return skills

    def update(self, skill: DistilledSkill) -> None:
        """更新技能"""
        import sqlite3
        import json

        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            UPDATE skills SET
                success_rate = ?,
                usage_count = ?,
                metadata = ?
            WHERE skill_id = ?
        """, (
            skill.success_rate,
            skill.usage_count,
            json.dumps(skill.metadata),
            skill.skill_id
        ))
        conn.commit()
        conn.close()
```

**API接口**:

```python
class SkillDistillerAPI:
    """SkillDistiller API端点"""

    @api_endpoint("POST", "/api/v1/evolution/skills/distill")
    async def distill_skill(
        self,
        request: SkillDistillationRequest
    ) -> SkillDistillationResponse:
        """蒸馏技能"""

    @api_endpoint("GET", "/api/v1/evolution/skills")
    async def list_skills(
        self,
        request: SkillListRequest
    ) -> SkillListResponse:
        """列出技能"""

    @api_endpoint("GET", "/api/v1/evolution/skills/{skill_id}")
    async def get_skill(
        self,
        skill_id: str
    ) -> SkillDetailResponse:
        """获取技能详情"""

    @api_endpoint("POST", "/api/v1/evolution/skills/{skill_id}/apply")
    async def apply_skill(
        self,
        skill_id: str,
        request: SkillApplicationRequest
    ) -> SkillApplicationResponse:
        """应用技能"""

    @api_endpoint("POST", "/api/v1/evolution/skills/{skill_id}/refine")
    async def refine_skill(
        self,
        skill_id: str,
        request: SkillRefinementRequest
    ) -> SkillRefinementResponse:
        """精炼技能"""
```

---

## 3. Data Flow

### 3.1 知识提取流程

```
外部知识源
    │
    ▼
┌─────────────────────────────────────────┐
│         D_Harvest Engine                │
│  - 文档解析                              │
│  - API数据获取                           │
│  - 网页抓取                              │
└─────────────────┬───────────────────────┘
                  │ 提取三元组
                  ▼
┌─────────────────────────────────────────┐
│         FactGraph                       │
│  - (sub, pred, obj) + metadata          │
│  - 向量化嵌入                            │
│  - FTS索引                              │
└─────────────────┬───────────────────────┘
                  │
                  ▼
           模式提取触发
```

### 3.2 模式识别流程

```
PatternExtractor
    │
    ├──► _mine_frequent_patterns()
    │       │
    │       ├──► 构建事务数据库
    │       ├──► FP-Growth算法
    │       └──► 生成EvolutionPattern
    │
    ├──► _mine_sequence_patterns()
    │       │
    │       ├──► 构建序列数据库
    │       ├──► PrefixSpan算法
    │       └──► 生成EvolutionPattern
    │
    └──► _mine_causal_patterns()
            │
            ├──► 获取时序数据
            ├──► Granger因果检验
            └──► 生成EvolutionPattern

输出: list[EvolutionPattern]
```

### 3.3 行为优化流程

```
BehaviorOptimizer
    │
    ├──► 接收 list[EvolutionPattern]
    │
    ├──► _analyze_current_behavior()
    │       └──► 从FactGraph查询当前行为
    │
    ├──► _pattern_to_proposal()
    │       │
    │       ├──► 成功模式 → _generate_success_proposal()
    │       ├──► 失败模式 → _generate_failure_avoidance_proposal()
    │       ├──► 趋势模式 → _generate_trend_following_proposal()
    │       └──► 关联模式 → _generate_correlation_exploitation_proposal()
    │
    ├──► _assess_impact()
    │       └──► 基于历史数据评估影响
    │
    ├──► _assess_risk()
    │       └──► 评估风险等级
    │
    └──► 输出 list[OptimizationProposal]

应用: _apply_proposal()
    │
    ├──► 权限检查
    ├──► 风险检查 → 高风险需要审批
    ├──► 转换为EvolutionCandidate
    └──► 通过EvolutionLoop应用
```

### 3.4 ADR生成流程

```
ADRGenerator
    │
    ├──► generate_from_proposals()
    │       │
    │       ├──► 按组件分组
    │       ├──► 查找现有ADR
    │       ├──► _create_adr() 或 _update_adr()
    │       └──► 输出 list[ADRDraft]
    │
    ├──► generate_from_pattern()
    │       │
    │       ├──► 提取决策要素
    │       ├──► 生成ADR各部分
    │       └──► 输出 ADRDraft
    │
    └──► generate_from_evolution()
            │
            ├──► 构建上下文
            ├──► 构建决策
            └──► 输出 ADRDraft

提交: submit_for_review()
    │
    ├──► 创建ADR记录
    ├──► 更新决策和后果
    ├──► 保存到FactGraph
    └──► 关联模式和提案
```

### 3.5 技能蒸馏流程

```
SkillDistiller
    │
    ├──► distill_from_evolution()
    │       │
    │       ├──► 分析成功要素
    │       ├──► 分类技能类型
    │       ├──► 提取技能模式
    │       ├──► 生成模板
    │       └──► 注册技能
    │
    └──► distill_from_pattern()
            │
            ├──► 分析模式结构
            ├──► 识别模式类型
            └──► 蒸馏多个技能

应用: apply_skill()
    │
    ├──► 增加使用计数
    ├──► 记录应用
    └──► 生成建议或应用

精炼: refine_skill()
    │
    ├──► 更新成功率
    ├────► 记录反馈
    └───► 保存更新
```

### 3.6 反馈回路

```
进化应用结果
    │
    ▼
┌─────────────────────────────────────────┐
│         记录到FactGraph                 │
│  - (component, optimized_with, proposal) │
│  - (proposal, resulted_in, outcome)     │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│         模式重新提取                     │
│  - 新数据加入FactGraph                  │
│  - PatternExtractor重新运行             │
└─────────────────┬───────────────────────┘
                  │
                  ▼
           新的优化提案
```

---

## 4. Integration Points

### 4.1 与EvolutionLoop集成

```python
class EvolutionLoopIntegration:
    """EvolutionLoop集成适配器"""

    def __init__(
        self,
        evolution_loop: EvolutionLoop,
        pattern_extractor: PatternExtractor,
        behavior_optimizer: BehaviorOptimizer
    ):
        self.evolution_loop = evolution_loop
        self.pattern_extractor = pattern_extractor
        self.behavior_optimizer = behavior_optimizer

    def enhanced_run_cycle(
        self,
        target_module: str,
        dry_run: bool = True
    ) -> list[EvolutionResult]:
        """增强的进化循环

        在原有extract→evaluate→audit→apply基础上，
        增加knowledge-driven提取和优化
        """

        # 1. 提取模式
        patterns = self.pattern_extractor.extract_patterns(
            domain=target_module
        )

        # 2. 生成优化提案
        proposals = self.behavior_optimizer.generate_proposals(
            target_component=target_module,
            patterns=patterns
        )

        # 3. 转换为EvolutionCandidate
        candidates = []
        for proposal in proposals:
            candidate = EvolutionCandidate(
                source_file=proposal.target_component,
                proposed_change=json.dumps(proposal.proposed_behavior),
                rationale=proposal.rationale,
                fitness_score=proposal.confidence
            )
            candidates.append(candidate)

        # 4. 原有评估和应用流程
        results = []
        for candidate in candidates:
            result = self.evolution_loop.apply_candidate(
                candidate,
                dry_run=dry_run
            )
            results.append(result)

        return results
```

### 4.2 与CognitiveLoop集成

```python
class CognitiveLoopIntegration:
    """CognitiveLoop集成适配器"""

    def __init__(
        self,
        cognitive_loop: CognitiveLoop,
        adr_generator: ADRGenerator
    ):
        self.cognitive_loop = cognitive_loop
        self.adr_generator = adr_generator

    def enhanced_run_iteration(
        self,
        context: dict[str, Any]
    ) -> LoopIteration:
        """增强的认知循环

        在LEARN阶段自动生成ADR
        """

        # 运行原有循环
        iteration = self.cognitive_loop.run_iteration(context)

        # LEARN阶段后生成ADR
        if context.get("generate_adr", False):
            # 从iteration outputs提取关键信息
            learn_output = iteration.outputs.get("learn", {})

            # 生成ADR
            if learn_output.get("action_recorded"):
                adr_draft = self.adr_generator.generate_from_context(
                    context=context,
                    iteration_result=iteration
                )
                # 提交审核
                adr = self.adr_generator.submit_for_review(adr_draft)

                # 更新outputs
                iteration.outputs["learn"]["adr_id"] = adr.id

        return iteration
```

### 4.3 与HoloMemory/FactGraph集成

```python
class FactGraphIntegration:
    """FactGraph集成适配器"""

    def __init__(
        self,
        holo_memory: HoloMemory,
        fact_graph: FactGraph
    ):
        self.holo_memory = holo_memory
        self.fact_graph = fact_graph

    def extract_and_store(
        self,
        source_text: str,
        source_uri: str
    ) -> int:
        """提取并存储三元组

        这是HoloMemory.extract_and_store_facts的增强版本，
        增加了验证和过滤
        """

        # 1. 解析三元组
        facts = self._parse_facts(source_text)

        # 2. 验证三元组
        validated_facts = self._validate_facts(facts)

        # 3. 过滤重复
        unique_facts = self._deduplicate_facts(validated_facts)

        # 4. 存储到FactGraph
        count = 0
        for fact in unique_facts:
            self.fact_graph.add_fact(
                sub=fact["sub"],
                pred=fact["pred"],
                obj=fact["obj"],
                metadata={
                    "source_uri": source_uri,
                    **fact.get("metadata", {})
                }
            )
            count += 1

        return count

    def query_with_evolution_context(
        self,
        query: str,
        evolution_context: dict[str, Any]
    ) -> list[dict[str, Any]]:
        """带进化上下文的查询"""

        # 1. 语义搜索
        semantic_results = self.holo_memory.semantic_search(query)

        # 2. 图谱扩展
        expanded_results = []
        for result in semantic_results:
            # 获取相关实体
            related = self.fact_graph.recursive_query(
                start_entity=result["key"],
                max_depth=2
            )
            expanded_results.append({
                **result,
                "related_facts": related
            })

        # 3. 进化上下文过滤
        filtered = self._filter_by_evolution_context(
            expanded_results,
            evolution_context
        )

        return filtered

    def _parse_facts(self, text: str) -> list[dict]:
        """解析三元组"""
        # 支持JSON格式
        try:
            data = json.loads(text)
            if isinstance(data, list):
                return data
        except json.JSONDecodeError:
            pass

        # TODO: 支持NLP提取
        return []

    def _validate_facts(self, facts: list[dict]) -> list[dict]:
        """验证三元组"""
        validated = []
        for fact in facts:
            if self._is_valid_fact(fact):
                validated.append(fact)
        return validated

    def _is_valid_fact(self, fact: dict) -> bool:
        """验证单个三元组"""
        # 检查必需字段
        if not all(k in fact for k in ["sub", "pred", "obj"]):
            return False

        # 检查非空
        if not all(fact[k] for k in ["sub", "pred", "obj"]):
            return False

        return True

    def _deduplicate_facts(self, facts: list[dict]) -> list[dict]:
        """去重三元组"""
        seen = set()
        unique = []

        for fact in facts:
            key = (fact["sub"], fact["pred"], fact["obj"])
            if key not in seen:
                seen.add(key)
                unique.append(fact)

        return unique

    def _filter_by_evolution_context(
        self,
        results: list[dict],
        context: dict[str, Any]
    ) -> list[dict]:
        """根据进化上下文过滤"""
        domain = context.get("domain")
        time_range = context.get("time_range")

        filtered = results
        if domain:
            filtered = [r for r in filtered if domain in r.get("key", "")]

        if time_range:
            start, end = time_range
            filtered = [
                r for r in filtered
                if start <= r.get("created_at", 0) <= end
            ]

        return filtered
```

---

## 5. KPI Metrics

### 5.1 知识提取指标

| 指标 | 描述 | 计算方式 | 目标值 |
|------|------|----------|--------|
| 知识提取准确率 | 提取的三元组准确比例 | 验证通过的fact数 / 总fact数 | > 90% |
| 知识提取召回率 | 成功提取的知识比例 | 提取的fact数 / 源文档中实际fact数 | > 80% |
| 知识新鲜度 | 知识的时效性 | 平均(当前时间 - 知识提取时间) | < 7天 |
| 知识覆盖率 | 知识图谱覆盖领域比例 | 有fact的domain数 / 总domain数 | > 70% |

### 5.2 模式识别指标

| 指标 | 描述 | 计算方式 | 目标值 |
|------|------|----------|--------|
| 模式识别准确率 | 识别正确的模式比例 | 验证通过的pattern数 / 总pattern数 | > 85% |
| 模式置信度 | 模式的平均置信度 | avg(pattern.confidence) | > 0.7 |
| 模式多样性 | 不同类型模式的数量 | count(distinct pattern_type) | > 4 |
| 模式发现率 | 新模式发现比例 | 新pattern数 / 周期内总pattern数 | > 10% |

### 5.3 进化效果指标

| 指标 | 描述 | 计算方式 | 目标值 |
|------|------|----------|--------|
| 进化提案接受率 | 被接受的优化提案比例 | 接受的proposal数 / 总proposal数 | > 60% |
| 进化成功率 | 成功应用的进化比例 | 成功的evolution数 / 总evolution数 | > 80% |
| 进化影响度 | 进化带来的改进幅度 | avg(性能改进比例) | > 10% |
| 进化回归率 | 进化后回退的比例 | 回退的evolution数 / 总evolution数 | < 5% |

### 5.4 ADR质量指标

| 指标 | 描述 | 计算方式 | 目标值 |
|------|------|----------|--------|
| ADR完整性 | ADR包含所有必需字段比例 | 完整ADR数 / 总ADR数 | > 95% |
| ADR审核通过率 | 通过审核的ADR比例 | DECIDED状态的ADR / 总ADR数 | > 70% |
| ADR时效性 | ADR从创建到决策的时间 | avg(decision_time - created_time) | < 3天 |
| ADR遵循率 | 实际遵循ADR的比例 | 遵循ADR的变更数 / 相关变更总数 | > 80% |

### 5.5 技能蒸馏指标

| 指标 | 描述 | 计算方式 | 目标值 |
|------|------|----------|--------|
| 技能提取成功率 | 成功提取技能的进化比例 | 提取的skill数 / 成功evolution数 | > 50% |
| 技能复用率 | 被复用的技能比例 | 被应用的skill数 / 注册的skill总数 | > 30% |
| 技能有效性 | 技能应用成功率 | 成功应用skill数 / 总应用次数 | > 75% |
| 技能精炼率 | 被精炼的技能比例 | 精炼的skill数 / 应用的skill数 | > 20% |

### 5.6 系统性能指标

| 指标 | 描述 | 计算方式 | 目标值 |
|------|------|----------|--------|
| 模式提取延迟 | 提取模式的响应时间 | avg(模式提取耗时) | < 5s |
| 提案生成延迟 | 生成优化提案的响应时间 | avg(提案生成耗时) | < 3s |
| ADR生成延迟 | 生成ADR的响应时间 | avg(ADR生成耗时) | < 2s |
| 资源利用率 | 系统资源使用比例 | avg(CPU/内存使用率) | < 60% |

### 5.7 安全与治理指标

| 指标 | 描述 | 计算方式 | 目标值 |
|------|------|----------|--------|
| 知识验证率 | 被验证的知识比例 | 验证的fact数 / 新fact数 | > 95% |
| 审批通过率 | 高风险提案审批通过比例 | 通过的proposal数 / 提交审批的proposal数 | < 30% |
| 审计覆盖率 | 有审计日志的操作比例 | 有日志的操作数 / 总操作数 | 100% |
| 异常检测率 | 检测到的异常比例 | 检测的异常数 / 实际异常数 | > 90% |

---

## 6. Security & Governance

### 6.1 知识来源验证

```python
class KnowledgeSourceValidator:
    """知识来源验证器"""

    TRUSTED_SOURCES = {
        "official_docs": {
            "domains": ["docs.example.com"],
            "required_signature": True
        },
        "internal_adr": {
            "domains": ["internal.company.com"],
            "required_auth": True
        },
        "peer_reviewed": {
            "domains": ["arxiv.org", "ieee.org"],
            "min_citations": 10
        }
    }

    def validate_source(self, source_uri: str) -> ValidationResult:
        """验证知识来源"""
        # 1. 检查域名
        domain = urlparse(source_uri).netloc
        if not self._is_trusted_domain(domain):
            return ValidationResult(
                valid=False,
                reason=f"Untrusted domain: {domain}"
            )

        # 2. 检查签名（如果需要）
        if self._requires_signature(domain):
            if not self._verify_signature(source_uri):
                return ValidationResult(
                    valid=False,
                    reason="Invalid or missing signature"
                )

        # 3. 检查认证（如果需要）
        if self._requires_auth(domain):
            if not self._verify_auth(source_uri):
                return ValidationResult(
                    valid=False,
                    reason="Authentication required"
                )

        return ValidationResult(valid=True)
```

### 6.2 有害知识过滤

```python
class HarmfulKnowledgeFilter:
    """有害知识过滤器"""

    HARMFUL_PATTERNS = [
        r"(?i)(password|secret|token)\s*=\s*['\"][^'\"]+['\"]",
        r"(?i)(drop|delete)\s+table",
        r"(?i)(rm\s+-rf|dd\s+if=)",
        # ... 更多模式
    ]

    SECURITY_KEYWORDS = [
        "exploit", "payload", "shellcode",
        "backdoor", "rootkit", "malware"
    ]

    def filter_knowledge(
        self,
        facts: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """过滤有害知识"""
        filtered = []

        for fact in facts:
            if not self._is_harmful(fact):
                filtered.append(fact)

        return filtered

    def _is_harmful(self, fact: dict[str, Any]) -> bool:
        """检查是否为有害知识"""
        # 1. 模式匹配
        for pattern in self.HARMFUL_PATTERNS:
            obj_str = str(fact.get("obj", ""))
            if re.search(pattern, obj_str):
                return True

        # 2. 关键词检查
        fact_str = " ".join([
            fact.get("sub", ""),
            fact.get("pred", ""),
            fact.get("obj", "")
        ]).lower()

        for keyword in self.SECURITY_KEYWORDS:
            if keyword in fact_str:
                return True

        return False
```

### 6.3 进化权限控制

```python
class EvolutionPermissionManager:
    """进化权限管理器"""

    PERMISSION_MATRIX = {
        "developer": {
            "can_propose": True,
            "can_apply_low_risk": True,
            "can_apply_medium_risk": False,
            "can_apply_high_risk": False,
        },
        "senior_developer": {
            "can_propose": True,
            "can_apply_low_risk": True,
            "can_apply_medium_risk": True,
            "can_apply_high_risk": False,
        },
        "architect": {
            "can_propose": True,
            "can_apply_low_risk": True,
            "can_apply_medium_risk": True,
            "can_apply_high_risk": True,
        }
    }

    def check_permission(
        self,
        user_role: str,
        proposal: OptimizationProposal
    ) -> bool:
        """检查权限"""
        permissions = self.PERMISSION_MATRIX.get(user_role, {})

        if proposal.risk_level == RiskLevel.LOW:
            return permissions.get("can_apply_low_risk", False)
        elif proposal.risk_level == RiskLevel.MEDIUM:
            return permissions.get("can_apply_medium_risk", False)
        else:
            return permissions.get("can_apply_high_risk", False)
```

### 6.4 ADR审核流程

```python
class ADRApprovalWorkflow:
    """ADR审核工作流"""

    def create_approval_request(
        self,
        proposal: OptimizationProposal
    ) -> str:
        """创建审核请求"""
        request_id = uuid.uuid4().hex

        # 存储到数据库
        self._store_request(request_id, proposal)

        # 通知审批人
        self._notify_approvers(proposal)

        return request_id

    def process_approval(
        self,
        request_id: str,
        approver: str,
        decision: str,
        comment: str
    ) -> bool:
        """处理审批决策"""
        # 1. 验证审批人权限
        if not self._is_valid_approver(approver, request_id):
            return False

        # 2. 记录决策
        self._record_decision(request_id, approver, decision, comment)

        # 3. 检查是否足够审批数
        if self._has_quorum(request_id):
            # 4. 应用决策
            final_decision = self._get_final_decision(request_id)
            self._apply_decision(request_id, final_decision)

            return True

        return False
```

### 6.5 回滚机制

```python
class EvolutionRollbackManager:
    """进化回滚管理器"""

    def create_checkpoint(
        self,
        component: str
    ) -> str:
        """创建检查点"""
        checkpoint_id = uuid.uuid4().hex

        # 1. 保存当前状态
        current_state = self._capture_state(component)

        # 2. 存储检查点
        self._store_checkpoint(checkpoint_id, component, current_state)

        return checkpoint_id

    def rollback(
        self,
        checkpoint_id: str
    ) -> bool:
        """回滚到检查点"""
        # 1. 获取检查点
        checkpoint = self._get_checkpoint(checkpoint_id)
        if not checkpoint:
            return False

        # 2. 恢复状态
        self._restore_state(checkpoint)

        # 3. 记录回滚
        self._record_rollback(checkpoint_id)

        return True
```

### 6.6 审计日志

```python
class EvolutionAuditLogger:
    """进化审计日志"""

    def log_evolution_event(
        self,
        event_type: str,
        component: str,
        user: str,
        details: dict[str, Any]
    ) -> None:
        """记录进化事件"""
        event = {
            "timestamp": time.time(),
            "event_type": event_type,
            "component": component,
            "user": user,
            "details": details
        }

        # 写入审计日志
        self._write_log(event)

        # 对于敏感事件，同时发送告警
        if event_type in ["HIGH_RISK_APPLIED", "ROLLBACK"]:
            self._send_alert(event)
```

---

## 7. Implementation Roadmap

### Phase 1: 基础设施 (Week 1-2)

- [ ] 设置项目结构
- [ ] 实现FactGraph集成层
- [ ] 实现基础API端点框架
- [ ] 设置数据库schema

**交付物**:
- 基础代码框架
- API端点stub
- 数据库schema定义

### Phase 2: PatternExtractor (Week 3-4)

- [ ] 实现频繁模式挖掘
- [ ] 实现序列模式挖掘
- [ ] 实现因果模式识别
- [ ] 单元测试和集成测试

**交付物**:
- PatternExtractor完整实现
- 测试覆盖率 > 80%
- 性能基准测试

### Phase 3: BehaviorOptimizer (Week 5-6)

- [ ] 实现提案生成逻辑
- [ ] 实现影响评估
- [ ] 实现风险评估
- [ ] 与EvolutionLoop集成

**交付物**:
- BehaviorOptimizer完整实现
- EvolutionLoop集成适配器
- 集成测试

### Phase 4: ADRGenerator (Week 7-8)

- [ ] 实现ADR生成逻辑
- [ ] 实现ADR更新逻辑
- [ ] 与ADRStorage集成
- [ ] 实现审核流程

**交付物**:
- ADRGenerator完整实现
- 审核工作流实现
- 文档和示例

### Phase 5: SkillDistiller (Week 9-10)

- [ ] 实现技能蒸馏逻辑
- [ ] 实现技能注册表
- [ ] 实现技能应用
- [ ] 实现技能精炼

**交付物**:
- SkillDistiller完整实现
- SkillRegistry实现
- 示例技能库

### Phase 6: 集成与优化 (Week 11-12)

- [ ] 端到端集成测试
- [ ] 性能优化
- [ ] 安全审查
- [ ] 文档完善

**交付物**:
- 完整集成系统
- 性能报告
- 安全审查报告
- 用户文档

---

## Appendix

### A. 术语表

| 术语 | 定义 |
|------|------|
| FactGraph | 知识图谱，存储(sub, pred, obj)三元组 |
| EvolutionPattern | 从FactGraph提取的进化模式 |
| OptimizationProposal | 基于模式生成的优化提案 |
| ADR | Architecture Decision Record，架构决策记录 |
| DistilledSkill | 从成功进化中蒸馏的技能 |
| Knowledge-Driven Evolution | 知识驱动的系统进化 |

### B. 参考文档

- [D-Genesis Architecture](../D-Genesis/README.md)
- [D-Governance Architecture](../D_Governance/README.md)
- [D-Memory Architecture](../D-Memory/README.md)
- [HoloMemory Protocol](../D-Memory/docs/HoloMemory_Protocol.md)
- [EvolutionLoop API](../D-Genesis/docs/evolution_loop.md)
- [CognitiveLoop API](../D_Governance/docs/cognitive_loop.md)

### C. 变更日志

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2025-03-18 | 初始版本 |

---

**文档状态**: DRAFT
**下一步**: 提交审核
**审核人**: @TeamLead
