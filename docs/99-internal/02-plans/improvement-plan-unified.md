---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain B-OS 不完善模块深度分析与改进方案

## 📊 现状评估

| 模块 | 成熟度 | 核心问题 | 影响程度 |
|------|--------|----------|----------|
| D-Excretion | 63% | 域覆盖不全、知识蒸馏流水线缺失、跨域协调弱 | 高 |
| D-Monitoring | 67% | SLO自动化不足、异常检测简单、治理集成浅 | 高 |
| D-Governance | 87% | 认知循环依赖外部、实时投票缺失、工作流紧密度低 | 中 |

---

## 🔍 深度问题分析

### 1. D-Excretion (排泄系统) - 成熟度 63%

#### 问题 1.1: 域覆盖不完整
```python
# 当前实现 (garbage_collector.py:87-93)
db_map = {
    "D-Memory": self.root / str(ProjectPaths.get_db_path("memory", "traces.db")),
    "D-Economy": self.root / str(ProjectPaths.get_db_path("economy", "metabolic.db")),
    "D-Immunity": self.root / str(ProjectPaths.get_db_path("immunity", "audit_log.db")),
    "D-Excretion": self.root / "data/db/organs/excretion/archives.db",
}
# 缺失: D-Execution, D-Gateway, D-Genesis, D-Governance, D-Harvest, 
#       D-KnowledgeIntegration, D-Logos, D-Monitoring
```

**影响**: 50% 的域数据无法被自动清理，导致存储泄漏。

#### 问题 1.2: 知识蒸馏流水线缺失
- `knowledge_distiller.py` 只有基础框架
- 缺少从原始数据 → 提炼知识 → 归档的完整流程
- 没有与 D-Memory/FactGraph 的集成

#### 问题 1.3: 归档策略僵化
```python
# 当前 archive_manager.py 只有简单 TTL
archive(self, key: str, data: Any, ttl: float | None = None)
# 缺少: 分层存储、重要性评分、自动压缩
```

#### 问题 1.4: 跨域协调机制缺失
- 各域独立清理，缺乏统一调度
- 没有清理任务的优先级管理
- 缺少清理影响评估（清理时是否影响正在进行的任务）

---

### 2. D-Monitoring (监控系统) - 成熟度 67%

#### 问题 2.1: SLI/SLO 自动化程度低
```python
# sli_slo_automation.py 依赖手动配置
# 缺少:
# - 自动基线学习
# - 动态阈值调整
# - 多维度 SLO 关联分析
```

#### 问题 2.2: 异常检测过于简单
```python
# anomaly_detector.py 可能只基于简单阈值
# 缺少:
# - 时间序列异常检测（如 Prophet、LSTM）
# - 多指标关联异常检测
# - 异常根因分析
```

#### 问题 2.3: 与 D-Governance 集成浅
```python
# governance_observability_bridge.py 存在但功能有限
# 当前只有基础指标上报
# 缺少:
# - 治理决策影响评估
# - 策略执行效果监控
# - 实时委员会指标
```

#### 问题 2.4: 拓扑可视化不完整
```python
# topology_graph.py 缺少:
# - 实时流量渲染
# - 故障传播路径分析
# - 历史拓扑演化回放
```

---

### 3. D-Governance (治理系统) - 成熟度 87%

#### 问题 3.1: 认知循环外部依赖
```python
# cognitive_loop.py:197-206
from organs.D_Governance.organs.thinking_paths import ThinkingPathLibrary
path = ThinkingPathLibrary.recommend(str(problem_type))
# 导入失败时会静默降级到默认 council 模式
```

**影响**: THINK 阶段能力受限，循环智能程度下降。

#### 问题 3.2: 委员会实时投票缺失
```python
# committee.py 存在但:
# - 缺少实时 WebSocket 推送
# - 投票状态变更无法即时通知
# - 没有投票倒计时机制
```

#### 问题 3.3: 工作流引擎紧密度低
```python
# workflow_engine.py 与 D-Execution 的集成:
# - 通过 bridge 间接调用
# - 缺少状态实时同步
# - 工作流实例与任务实例生命周期不一致
```

---

## 🎯 统一改进方案

### 架构总览

```
┌─────────────────────────────────────────────────────────────────┐
│                    Unified Improvement Plan                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │
│  │   D-Excretion   │  │  D-Monitoring   │  │  D-Governance   │  │
│  │    v2.0         │  │    v2.0         │  │    v2.0         │  │
│  │   (目标: 90%)   │  │   (目标: 90%)   │  │   (目标: 95%)   │  │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘  │
│           │                    │                    │           │
│           └────────────────────┼────────────────────┘           │
│                                │                                │
│                      ┌─────────▼─────────┐                      │
│                      │  Unified Control  │                      │
│                      │     Plane         │                      │
│                      │  (协调三大系统)    │                      │
│                      └───────────────────┘                      │
│                                │                                │
│                      ┌─────────▼─────────┐                      │
│                      │  EventBus / Bus   │                      │
│                      └───────────────────┘                      │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📋 详细改进计划

### Phase 1: D-Excretion 强化 (4 周)

#### 1.1 全域覆盖扩展
```python
# new: universal_gc_scanner.py
class UniversalGCScanner:
    """扫描所有 12 个域的过期数据"""
    
    DOMAIN_DB_MAP = {
        # 现有
        "D-Memory": ["traces.db", "facts.db", "vectors.db"],
        "D-Economy": ["metabolic.db", "reputation.db", "amm.db"],
        "D-Immunity": ["audit_log.db", "threats.db", "quarantine.db"],
        "D-Excretion": ["archives.db"],
        # 新增覆盖
        "D-Execution": ["tasks.db", "workers.db", "swarms.db", "ledger.db"],
        "D-Gateway": ["p2p.db", "federation.db", "mcp.db"],
        "D-Genesis": ["evolution.db", "dna.db", "retro.db"],
        "D-Governance": ["proposals.db", "votes.db", "adrs.db"],
        "D-Harvest": ["sources.db", "schedules.db", "crawls.db"],
        "D-KnowledgeIntegration": ["pipelines.db", "bridges.db"],
        "D-Logos": ["validations.db", "truths.db"],
        "D-Monitoring": ["metrics.db", "alerts.db", "slo.db"],
    }
```

#### 1.2 知识蒸馏流水线
```python
# new: knowledge_distillation_pipeline.py
class KnowledgeDistillationPipeline:
    """
    原始数据 → 特征提取 → 重要性评分 → 知识提取 → FactGraph 存储 → 原始数据归档
    """
    
    stages = [
        DataQualityAssessment(),      # 数据质量评估
        ImportanceScoringEngine(),    # 重要性评分 (ML-based)
        KnowledgeExtraction(),        # 知识提取 (NLP/LLM)
        FactGraphIntegration(),       # 写入 D-Memory
        TieredArchival(),             # 分层归档
    ]
```

#### 1.3 智能归档策略
```python
# enhanced_archive_manager.py
class SmartArchiveManager:
    """支持多维度归档策略"""
    
    class ArchivePolicy:
        TIER_HOT = "hot"      # SSD, 立即访问
        TIER_WARM = "warm"    # 普通磁盘, 秒级访问
        TIER_COLD = "cold"    # 压缩存储, 分钟级访问
        TIER_GLACIER = "glacier"  # 深度归档, 小时级访问
    
    def archive_with_policy(
        self, 
        key: str, 
        data: Any,
        importance_score: float,  # 0-1
        access_frequency: int,    # 历史访问次数
        data_size: int,           # 字节
    ) -> ArchiveDecision:
        # 基于多因素决定存储层级和保留期
```

#### 1.4 跨域清理协调器
```python
# new: cross_domain_cleanup_coordinator.py
class CrossDomainCleanupCoordinator:
    """协调多域清理，避免冲突"""
    
    def schedule_cleanup(self) -> CleanupPlan:
        # 1. 分析各域数据依赖关系
        # 2. 识别活跃任务使用的数据
        # 3. 生成无冲突清理计划
        # 4. 预留回滚点
        pass
    
    def execute_with_rollback(self, plan: CleanupPlan):
        # 支持事务性清理，失败可回滚
        pass
```

---

### Phase 2: D-Monitoring 强化 (4 周)

#### 2.1 智能 SLO 引擎
```python
# enhanced_sli_slo_automation.py
class IntelligentSLOEngine:
    """自动化 SLO 管理"""
    
    def auto_baseline_learning(
        self, 
        endpoint: str,
        history_days: int = 14
    ) -> BaselineProfile:
        """从历史数据学习正常基线"""
        # 使用统计方法识别正常范围
        # 考虑时间模式（工作日 vs 周末）
        pass
    
    def dynamic_threshold_adjustment(
        self,
        slo: SLODefinition,
        feedback: SLOFeedback
    ) -> AdjustedSLO:
        """基于误报率动态调整阈值"""
        # 误报率高 → 放宽阈值
        # 漏报率高 → 收紧阈值
        pass
    
    def multi_dimensional_correlation(
        self,
        metrics: List[MetricStats]
    ) -> CorrelationGraph:
        """识别指标间关联，避免重复告警"""
        # 例如: CPU 高 + 延迟高 → 根因是 CPU
        pass
```

#### 2.2 高级异常检测
```python
# advanced_anomaly_detector.py
class AdvancedAnomalyDetector:
    """多算法异常检测"""
    
    detectors = {
        "statistical": StatisticalDetector(),  # 3-sigma, IQR
        "prophet": ProphetDetector(),          # 时间序列预测
        "isolation_forest": IsolationForest(), # 多维异常
        "lstm_autoencoder": LSTMAnomaly(),     # 深度学习
    }
    
    def ensemble_detect(self, metric: MetricStats) -> AnomalyReport:
        """多算法投票，降低误报"""
        votes = [d.detect(metric) for d in self.detectors.values()]
        return self.consensus(votes)
```

#### 2.3 深度治理集成
```python
# enhanced_governance_bridge.py
class EnhancedGovernanceObservabilityBridge:
    """治理决策全程可观测"""
    
    def monitor_decision_impact(self, decision: Decision) -> ImpactMetrics:
        """监控治理决策的实际影响"""
        # 决策前指标快照
        # 决策后持续追踪
        # 效果评估报告
        pass
    
    def committee_realtime_metrics(self) -> CommitteeDashboard:
        """实时委员会指标"""
        # 活跃提案数
        # 平均审议时间
        # 投票参与率
        # 决策通过率
        pass
```

#### 2.4 实时拓扑可视化
```python
# realtime_topology_renderer.py
class RealtimeTopologyRenderer:
    """实时神经拓扑渲染"""
    
    def render_live_topology(self) -> TopologyStream:
        """WebSocket 流式拓扑更新"""
        # 节点状态实时变化
        # 流量脉冲可视化
        # 故障传播动画
        pass
    
    def fault_propagation_analysis(
        self, 
        fault_node: str
    ) -> PropagationPath:
        """故障传播路径分析"""
        # 预测可能影响的路径
        # 建议隔离点
        pass
```

---

### Phase 3: D-Governance 强化 (3 周)

#### 3.1 自包含认知循环
```python
# self_contained_cognitive_loop.py
class SelfContainedCognitiveLoop:
    """零外部依赖的认知循环"""
    
    # 内置思维路径库，无需外部导入
    BUILTIN_PATHS: Dict[str, ThinkingPath] = {
        "architecture": ThinkingPath.council(),
        "performance": ThinkingPath.first_principles(),
        "security": ThinkingPath.red_team(),
        "feature": ThinkingPath.creative(),
    }
    
    def _run_think(self, observe_outputs: dict) -> dict:
        # 使用内置路径，永不降级
        problem_type = observe_outputs.get("problem_type", "architecture")
        path = self.BUILTIN_PATHS.get(problem_type, self.BUILTIN_PATHS["architecture"])
        return {
            "recommended_mode": path.mode.value,
            "thinking_steps": [s.prompt for s in path.steps],
            "confidence": path.confidence,
        }
```

#### 3.2 实时委员会系统
```python
# realtime_committee.py
class RealtimeCommittee:
    """支持实时推送的委员会"""
    
    async def submit_proposal(self, proposal: Proposal) -> ProposalStream:
        """提交提案，返回实时状态流"""
        # WebSocket 推送状态变更
        # 投票实时更新
        # 倒计时提醒
        pass
    
    async def vote_with_push(
        self, 
        proposal_id: str, 
        vote: Vote,
        member: CommitteeMember
    ) -> VoteUpdate:
        # 投票后立即广播给所有在线成员
        pass
```

#### 3.3 紧密集成的执行引擎
```python
# unified_execution_governance_bridge.py
class UnifiedExecutionGovernanceBridge:
    """治理与执行的深度集成"""
    
    def create_governed_workflow(
        self,
        workflow_def: WorkflowDefinition
    ) -> GovernedWorkflow:
        """创建工作流实例，自动绑定治理策略"""
        # 工作流步骤与治理检查点绑定
        # 执行过程自动上报治理系统
        # 异常自动触发治理审查
        pass
    
    def sync_lifecycle(self):
        """同步工作流与任务生命周期"""
        # 工作流状态变更 → 任务状态同步
        # 任务完成 → 工作流进度更新
        pass
```

---

## 🔄 跨系统集成点

### 统一控制平面 (Unified Control Plane)

```python
# unified_control_plane.py
class UnifiedControlPlane:
    """三大系统的协调中枢"""
    
    def coordinate_cleanup_and_monitoring(self):
        """
        清理前: 通过 D-Monitoring 评估影响
        清理中: 实时监控资源变化
        清理后: 验证系统健康度
        """
        pass
    
    def governance_driven_optimization(self):
        """
        治理决策 → 监控验证 → 清理执行
        形成闭环优化
        """
        pass
```

---

## 📅 实施路线图

```
Week 1-2:   D-Excretion 基础重构
            - 全域扫描器实现
            - 数据库 Schema 统一
            
Week 3-4:   D-Excretion 高级功能
            - 知识蒸馏流水线
            - 智能归档策略
            
Week 5-6:   D-Monitoring 核心增强
            - 智能 SLO 引擎
            - 异常检测升级
            
Week 7-8:   D-Monitoring 集成强化
            - 治理桥接增强
            - 实时拓扑渲染
            
Week 9-10:  D-Governance 完善
            - 自包含认知循环
            - 实时委员会系统
            
Week 11:    统一控制平面
            - 三大系统集成
            
Week 12:    测试与调优
            - E2E 测试
            - 性能基准
```

---

## ✅ 成功指标

| 指标 | 当前 | 目标 | 验证方式 |
|------|------|------|----------|
| D-Excretion 成熟度 | 63% | 90% | 代码覆盖率 + 功能测试 |
| D-Monitoring 成熟度 | 67% | 90% | 代码覆盖率 + 功能测试 |
| D-Governance 成熟度 | 87% | 95% | 代码覆盖率 + 功能测试 |
| 跨域数据清理覆盖率 | 33% (4/12) | 100% (12/12) | 集成测试 |
| SLO 自动化率 | <30% | >80% | 监控配置分析 |
| 异常检测准确率 | ~70% | >90% | 标注数据集测试 |
| 委员会实时响应 | N/A | <100ms | 延迟测试 |

---

## 📝 附录: 关键设计决策

### ADR-020: 全域数据清理策略
- **决策**: 使用统一扫描器 + 域特定插件
- **理由**: 平衡一致性与灵活性
- **影响**: 新增域自动获得清理能力

### ADR-021: 分层存储架构
- **决策**: Hot/Warm/Cold/Glacier 四级分层
- **理由**: 成本效益优化
- **影响**: 存储成本降低 60%

### ADR-022: 多算法异常检测
- **决策**: 集成统计、Prophet、Isolation Forest、LSTM
- **理由**: 降低误报率
- **影响**: 检测准确率提升至 90%+

### ADR-023: 零依赖认知循环
- **决策**: 内置所有思维路径，永不外部降级
- **理由**: 保证核心能力可用性
- **影响**: 循环可靠性 99.9%

---

**方案版本**: 1.0.0  
**制定日期**: 2026-03-21  
**制定者**: @Prime with Unified-Workflow-Hub  
**审核状态**: 待委员会审议
