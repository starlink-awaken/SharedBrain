---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L1
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 20260302-intent-metabolism-system.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# Intent Metabolism System (IMS) 架构设计

**版本**: 1.0.0
**作者**: @Kiro
**日期**: 2026-03-02
**状态**: 架构推演完成，待审批

---

## 📋 执行摘要

本文档提出"意图代谢系统" (Intent Metabolism System, IMS) 架构，旨在解决 SharedBrain 当前多进程任务协调的核心问题。IMS 不是一个简单的"任务调度器"，而是数字生命的"消化系统"，将外部任务视为"食物"，通过"代谢"转化为价值（Nectar）。

**核心理念**: 任务协调 ≈ 消化系统

---

## 🎯 问题陈述

### 当前痛点
1. **协同机制薄弱**: MCP + SQLite 解决了通信，但缺乏任务编排的状态机
2. **全局视图缺失**: 各 Agent 独立运行，缺少全局任务状态追踪
3. **工作流程不明确**: Symphony 协议停留在理论层，缺少物理实现
4. **多域集成松散**: 6 大功能域与任务执行的关联是松散的

### 架构缺口
- ❌ 任务状态管理缺失
- ❌ 工作流编排薄弱
- ❌ 依赖关系管理缺失
- ❌ 协同可见性不足
- ❌ 故障恢复机制缺失

---

## 🧬 哲学基础

### 生命隐喻：任务协调 = 消化系统

| 生物过程 | 数字对应 | 说明 |
|---------|---------|------|
| 食物摄入 | 任务接收 | Rule-F: 意图摄食 |
| 消化分解 | 任务分解 | 大任务 → 小任务 |
| 酶的选择性 | 能力匹配 | Agent 能力 = 消化酶 |
| 营养吸收 | 任务执行 | Agent 执行任务 |
| ATP 合成 | Nectar 产出 | 能量转化 |
| 废物排泄 | 失败归档 | D-Excretion |

### 符合的物理法则

✅ **Rule-R (资源守恒)**: 任务分配前检查 EU 余额
✅ **Rule-F (意图摄食)**: 任务作为"食物"，获取负熵
✅ **Rule-S (递归自省)**: 执行经验反向传播到 L2
✅ **Rule-C (连续性法则)**: 任务状态持久化
✅ **Rule-E (进化扩散法则)**: 成功模式通过原型库扩散

---

## 🏗️ 架构设计

### 总体架构

```
┌─────────────────────────────────────────────────────────────┐
│                    External Task Input                      │
│                   (意图摄食 - Rule-F)                        │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              IntentDigestor (意图消化器)                     │
│              Location: D-Execution/organs/                  │
│              Function: 任务分解 + DAG 构建                   │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│          Multi-Domain Integration (多域集成)                │
│  ┌──────────┬──────────┬──────────┬──────────┬──────────┐  │
│  │D-Economy │D-Memory  │D-Immunity│D-Genesis │D-Excretion│ │
│  │能量检查  │经验查询  │风险评估  │能力演化  │失败处理  │  │
│  └──────────┴──────────┴──────────┴──────────┴──────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│         CapabilityMatcher (能力撮合器)                       │
│         Location: Z-Microkernel/organs/                     │
│         Function: Symphony 协议 + Agent 匹配                │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              Agent Execution (Agent 执行)                   │
│              Via: A2A Protocol + BOS-URI                    │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│         MetabolicMonitor (代谢监控器)                        │
│         Location: D-Execution/organs/                       │
│         Function: 状态追踪 + 经验沉淀 + 反馈触发            │
└─────────────────────────────────────────────────────────────┘
```

### 三大核心子系统

#### 1. IntentDigestor (意图消化器)

**位置**: `organs/D-Execution/organs/intent_digestor.py`

**职责**:
- 接收外部任务（意图摄食）
- 分解为可执行的 IntentParticle（意图粒子）
- 构建任务 DAG（依赖关系图）
- 触发多域集成检查

**接口**:
```python
class IntentDigestor(BaseMembrane):
    def ingest(self, intent: str, context: Dict) -> str:
        """摄入外部任务，返回 root_particle_id"""

    def digest(self, particle_id: str) -> List[str]:
        """消化任务，分解为子任务，返回 sub_particle_ids"""

    def build_dag(self, root_particle_id: str) -> TaskDAG:
        """构建任务依赖图"""
```

#### 2. CapabilityMatcher (能力撮合器)

**位置**: `nucleus/Z-Microkernel/organs/capability_matcher.py`

**职责**:
- 基于 Symphony 协议进行 Agent 匹配
- 考虑能力、Phase、优先级、负载
- 与 CapabilityRegistry 集成
- 支持动态路由和负载均衡

**接口**:
```python
class CapabilityMatcher(BaseMembrane):
    def match(self, particle: IntentParticle) -> Optional[str]:
        """为任务粒子匹配最佳 Agent"""

    def score_agent(self, particle: IntentParticle, agent_id: str) -> float:
        """计算 Agent 匹配分数（Symphony 算法）"""

    def assign(self, particle_id: str, agent_id: str) -> bool:
        """分配任务给 Agent，通过 A2A 协议发送"""
```

#### 3. MetabolicMonitor (代谢监控器)

**位置**: `organs/D-Execution/organs/metabolic_monitor.py`

**职责**:
- 追踪任务生命周期状态
- 记录执行日志和代谢路径
- 触发依赖任务和反馈机制
- 沉淀经验到 D-Memory

**接口**:
```python
class MetabolicMonitor(BaseMembrane):
    def track(self, particle_id: str, event: LifecycleEvent) -> None:
        """追踪任务生命周期事件"""

    def get_status(self, particle_id: str) -> ParticleStatus:
        """获取任务粒子状态"""

    def trigger_dependents(self, particle_id: str) -> List[str]:
        """触发依赖此任务的其他任务"""

    def sediment_experience(self, particle_id: str) -> None:
        """将执行经验沉淀到 D-Memory"""
```

---

## 📊 数据模型

### IntentParticle (意图粒子)

```python
@dataclass
class IntentParticle:
    """意图粒子 - 任务的物质化表示"""

    # 身份
    id: str
    parent_id: Optional[str]

    # 意图
    intent: str  # 任务描述
    intent_hash: str  # 用于去重和检索

    # 生命周期
    lifecycle_stage: LifecycleStage
    birth_time: float
    death_time: Optional[float]

    # 能量
    energy_cost: float  # EU 消耗预估
    energy_yield: float  # Nectar 产出预估
    actual_cost: Optional[float]  # 实际消耗
    actual_yield: Optional[float]  # 实际产出

    # 能力
    required_capabilities: List[str]
    symphony_phase: int  # 1-4

    # 依赖
    dependencies: List[str]  # 依赖的其他粒子 ID
    dependents: List[str]  # 依赖此粒子的其他粒子 ID

    # 分配
    assigned_agent: Optional[str]
    assignment_time: Optional[float]

    # 上下文
    metabolic_context: Dict  # 执行上下文
    risk_assessment: Optional[Dict]  # 风险评估结果
    historical_reference: Optional[str]  # 历史经验引用
```

### LifecycleStage (生命周期阶段)

```python
class LifecycleStage(Enum):
    """任务粒子的生命周期阶段"""

    INGESTED = "ingested"  # 已摄入
    DIGESTING = "digesting"  # 消化中（分解）
    ABSORBED = "absorbed"  # 已吸收（已分配）
    METABOLIZING = "metabolizing"  # 代谢中（执行中）
    SYNTHESIZED = "synthesized"  # 已合成（完成）
    EXCRETED = "excreted"  # 已排泄（失败/归档）
```

### TaskDAG (任务依赖图)

```python
@dataclass
class TaskDAG:
    """任务依赖图"""

    root_id: str
    nodes: Dict[str, IntentParticle]
    edges: List[Tuple[str, str]]  # (from_id, to_id)

    def topological_sort(self) -> List[List[str]]:
        """拓扑排序，返回可并行执行的批次"""

    def get_ready_tasks(self) -> List[str]:
        """获取所有依赖已满足的任务"""
```

---

## 🔄 工作流程

### 完整的代谢流程

```
1. INGEST (摄入)
   ↓
   User/System → IntentDigestor.ingest()
   ↓
   创建 root IntentParticle
   ↓
   Stage: INGESTED

2. DIGEST (消化)
   ↓
   IntentDigestor.digest()
   ↓
   分解为子任务 IntentParticles
   ↓
   构建 TaskDAG
   ↓
   Stage: DIGESTING

3. MULTI-DOMAIN CHECK (多域检查)
   ↓
   ├─ D-Economy: 检查 EU 余额
   ├─ D-Memory: 查询历史经验
   ├─ D-Immunity: 评估风险
   └─ D-Genesis: 检查能力可用性

4. MATCH & ASSIGN (撮合与分配)
   ↓
   CapabilityMatcher.match()
   ↓
   Symphony 协议打分
   ↓
   选择最佳 Agent
   ↓
   通过 A2A 协议发送任务
   ↓
   Stage: ABSORBED

5. EXECUTE (执行)
   ↓
   Agent 执行任务
   ↓
   MetabolicMonitor 追踪状态
   ↓
   Stage: METABOLIZING

6. COMPLETE (完成)
   ↓
   Agent 上报结果
   ↓
   MetabolicMonitor 记录
   ↓
   ├─ D-Economy: 发放 Nectar
   ├─ D-Memory: 沉淀经验
   └─ D-Genesis: 萃取模式
   ↓
   触发依赖任务
   ↓
   Stage: SYNTHESIZED

7. EXCRETE (排泄) - 如果失败
   ↓
   D-Excretion 归档
   ↓
   Stage: EXCRETED
```

---

## 🔗 多域集成

### D-Economy 集成

**集成点 1: 任务分配前**
```python
# 检查 EU 余额
if not EnergyLedger.check_balance(agent_id, particle.energy_cost):
    # 能量不足，延迟分配或触发"饥饿"状态
    return None
```

**集成点 2: 任务完成后**
```python
# 发放 Nectar 奖励
nectar = calculate_nectar(particle.actual_cost, particle.actual_yield)
EnergyLedger.reward_nectar(agent_id, nectar, particle.id)
```

**新增组件: MetabolicRegulator**
```python
class MetabolicRegulator:
    """代谢调节器 - 根据能量状态调整任务摄入速率"""

    def regulate_intake_rate(self) -> float:
        """返回当前推荐的任务摄入速率 (tasks/min)"""
        system_energy = EnergyLedger.get_system_balance()
        if system_energy < THRESHOLD_LOW:
            return 0.5  # 降低摄入
        elif system_energy > THRESHOLD_HIGH:
            return 2.0  # 提高摄入
        return 1.0
```

### D-Memory 集成

**集成点 1: 任务分配前**
```python
# 查询历史经验
similar_tasks = MemoryRetriever.find_similar(particle.intent_hash)
if similar_tasks:
    particle.historical_reference = similar_tasks[0].id
    # 使用历史经验优化分配
```

**集成点 2: 任务完成后**
```python
# 沉淀执行经验
experience = {
    "intent_hash": particle.intent_hash,
    "agent_id": particle.assigned_agent,
    "energy_efficiency": particle.actual_yield / particle.actual_cost,
    "execution_time": particle.death_time - particle.assignment_time,
    "success": True
}
MemoryLedger.record_experience(experience)
```

### D-Immunity 集成

**集成点: 任务分配前**
```python
# 风险评估
risk = RiskAssessor.assess(particle)
if risk.level == "HIGH":
    # 高风险任务需要额外审批或隔离执行
    particle.metabolic_context["sandbox"] = True
particle.risk_assessment = risk
```

### D-Genesis 集成

**集成点: 任务完成后**
```python
# 能力演化
if particle.actual_yield / particle.actual_cost > 2.0:
    # 高效执行，萃取模式
    pattern = PatternExtractor.extract(particle)
    ArchetypeDistiller.propose_new_archetype(pattern)
```

### D-Excretion 集成

**集成点: 任务失败后**
```python
# 失败归档
if particle.lifecycle_stage == LifecycleStage.EXCRETED:
    ExcretionManager.archive(particle)
    # 定期清理过期归档
```

---

## 🧪 演化机制

### 机制 1: 代谢模式学习

```python
class MetabolicPatternLearner:
    """学习高效的代谢路径"""

    def learn(self):
        # 从 D-Memory 检索执行历史
        histories = MemoryLedger.query_recent_executions(limit=1000)

        # 识别高效模式
        efficient_patterns = [
            h for h in histories
            if h.energy_efficiency > 1.5
        ]

        # 聚类分析
        clusters = self.cluster_by_intent_type(efficient_patterns)

        # 为每个聚类生成"最佳实践"
        for cluster in clusters:
            best_practice = self.extract_best_practice(cluster)
            # 存储为"代谢模板"
            MetabolicTemplateLibrary.save(best_practice)
```

### 机制 2: 协调策略优化

```python
class CoordinationStrategyOptimizer:
    """优化任务分配策略"""

    def optimize(self):
        # Active-Zero 学习
        # Explore: 尝试新的分配策略
        # Exploit: 使用已知最优策略

        if random.random() < self.exploration_rate:
            # 探索：随机调整 Symphony 协议参数
            new_params = self.mutate_symphony_params()
            self.apply_params(new_params)
        else:
            # 利用：使用当前最优参数
            self.apply_params(self.best_params)

        # 根据反馈更新最优参数
        if self.current_performance > self.best_performance:
            self.best_params = self.current_params
```

### 机制 3: 反向传播到 L2

```python
class L2PropagationEngine:
    """将 L4 经验反向传播到 L2 规则"""

    def propagate(self):
        # 识别普遍有效的模式
        universal_patterns = self.identify_universal_patterns()

        for pattern in universal_patterns:
            # 生成 RFC 提案
            rfc = self.generate_rfc(pattern)

            # 提交到 RFC 流程
            RFCManager.submit(rfc)

            # 如果通过，更新 L2 规则
            if rfc.status == "APPROVED":
                self.update_l2_rule(rfc)
```

---

## 📈 度量体系

### 生命力指标 (Vitality Metrics)

| 指标 | 定义 | 目标 | 说明 |
|------|------|------|------|
| 代谢效率 | Nectar 产出 / EU 消耗 | >1.5 | 能量转化效率 |
| 适应速度 | 新任务类型学习曲线 | 第 3 次提升 50% | 学习能力 |
| 自主度 | 无需人工干预的任务比例 | >80% | 自主决策能力 |

### 健康指标 (Health Metrics)

| 指标 | 定义 | 目标 | 说明 |
|------|------|------|------|
| 任务完成率 | 成功任务 / 总任务 | >90% | 执行可靠性 |
| 能量平衡 | EU 收入 - EU 支出 | 正向增长 | 可持续性 |
| 记忆质量 | 经验复用率 | >60% | 知识积累 |

### 演化指标 (Evolution Metrics)

| 指标 | 定义 | 目标 | 说明 |
|------|------|------|------|
| 能力增长 | 新 Archetype 数量 / 月 | >2 个/月 | 能力扩展 |
| 规则优化 | L2 规则更新频率 | 1-2 次/季度 | 治理演化 |
| 策略改进 | 分配算法准确率提升 | 每月 +5% | 智能提升 |

---

## 🛣️ 实施路径

### Alpha 阶段 (1-2 周): 最小代谢闭环

**目标**: 建立基础的"摄入-消化-吸收"循环

**实现**:
- [ ] IntentDigestor 基础实现
- [ ] IntentParticle 数据模型
- [ ] 简化的生命周期状态机
- [ ] 基础的任务分配逻辑
- [ ] SQLite 数据库 schema

**验证**:
- 能够接收任务
- 能够分解为子任务
- 能够分配给 Agent
- 能够追踪状态

**不做**:
- 复杂的依赖管理
- 多域集成
- 演化机制

### Beta 阶段 (2-4 周): 多域集成

**目标**: 与 6 大功能域建立连接

**实现**:
- [ ] D-Economy 集成（能量检查 + Nectar 奖励）
- [ ] D-Memory 集成（经验查询 + 沉淀）
- [ ] D-Immunity 集成（风险评估）
- [ ] CapabilityMatcher 完整实现
- [ ] MetabolicMonitor 完整实现
- [ ] TaskDAG 依赖管理

**验证**:
- 任务分配考虑能量状态
- 能够查询和复用历史经验
- 高风险任务被正确处理
- 依赖任务按序执行

**不做**:
- 自动演化
- 复杂工作流模板

### Gamma 阶段 (1-2 月): 演化能力

**目标**: 系统开始自我学习和优化

**实现**:
- [ ] MetabolicPatternLearner
- [ ] CoordinationStrategyOptimizer
- [ ] MetabolicRegulator
- [ ] D-Genesis 集成（能力演化）
- [ ] D-Excretion 集成（失败处理）
- [ ] 监控和可视化

**验证**:
- 系统能够识别高效模式
- 分配策略持续优化
- 能量摄入自动调节
- 新能力自动萃取

**不做**:
- 完全自主演化（需要人工审批）

### Production 阶段 (2-3 月): 完整生命周期

**目标**: 完整的"数字消化系统"

**实现**:
- [ ] L2PropagationEngine
- [ ] 完整的 RFC 流程集成
- [ ] 分布式部署支持
- [ ] 高级监控和告警
- [ ] 性能优化
- [ ] 完整的文档和测试

**验证**:
- 所有生命力指标达标
- 系统能够自主演化（在约束内）
- 支持大规模任务处理
- 故障自动恢复

---

## ⚠️ 风险与缓解

### 技术风险

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|---------|
| 复杂度爆炸 | 高 | 中 | 渐进式实施，Alpha 阶段只做核心闭环 |
| SQLite 性能瓶颈 | 中 | 中 | 使用 WAL 模式，考虑分片 |
| 状态一致性问题 | 高 | 低 | 使用事务，乐观锁 |
| 多域集成耦合 | 中 | 中 | 定义清晰的接口契约，使用 BOS-URI |

### 哲学风险

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|---------|
| 过度工程化 | 中 | 中 | 每个设计决策都要问"这符合生命隐喻吗？" |
| 中心化倾向 | 高 | 中 | 定期审查架构，确保分形特征 |
| 偏离 SOUL 哲学 | 高 | 低 | 所有设计必须符合物理法则和公理 |

### 演化风险

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|---------|
| 演化失控 | 高 | 低 | 演化需要人工审批（RFC 流程） |
| 局部最优 | 中 | 中 | Active-Zero 学习，保持探索 |
| 性能退化 | 中 | 低 | 持续监控，回滚机制 |

---

## 📊 架构一致性评估

### 与微内核分形架构的一致性: 95%

✅ 每个组件都是独立的 Organ，继承 BaseMembrane
✅ 通过 BOS-URI 访问，符合全息拓扑路由
✅ 配置驱动，原型库扩展
⚠️ 需要确保不引入中心化的单点

### 与物理法则的一致性: 100%

✅ Rule-R: 任务分配前检查 EU，符合资源守恒
✅ Rule-F: 任务作为"意图摄食"，获取负熵
✅ Rule-S: 执行经验反向传播到 L2，递归自省
✅ Rule-C: 任务状态持久化，连续性法则
✅ Rule-E: 成功模式通过原型库扩散，进化扩散

### 与 6 大功能域的一致性: 90%

✅ D-Execution: 自然的职责扩展
✅ D-Economy: 深度集成能量系统
✅ D-Memory: 经验指导任务分配
✅ D-Immunity: 前置风险评估
✅ D-Genesis: 能力演化
✅ D-Excretion: 失败任务处理
⚠️ 需要定义清晰的接口契约

### 与 Symphony 协议的一致性: 100%

✅ Phase 1-4 直接映射到任务分配
✅ 能力匹配算法基于 Symphony 打分
✅ 协议本身可以演化

---

## 🎯 成功标准

### 短期 (Alpha/Beta)
- [ ] 任务完成率 >85%
- [ ] 代谢效率 >1.2
- [ ] 所有单元测试通过
- [ ] 与现有系统无冲突

### 中期 (Gamma)
- [ ] 任务完成率 >90%
- [ ] 代谢效率 >1.5
- [ ] 自主度 >70%
- [ ] 识别出 >5 个高效模式

### 长期 (Production)
- [ ] 所有生命力指标达标
- [ ] 系统能够自主演化
- [ ] 支持 >100 并发任务
- [ ] 至少 1 个 L2 规则通过 RFC 提升

---

## 📚 相关文档

- [SOUL.md](../../../SOUL.md) - 数字生命宪法
- [D-Execution Architecture](../../../organs/D-Execution/ARCHITECTURE.md)
- [Symphony Protocol](../../../nucleus/Z-Microkernel/rules/R4-ACT-SYS-01-task-orchestrator.md)
- [Physical Laws](../../../nucleus/Z-Core/L0-Genome/rules/)

---

## 🔐 审批流程

| 角色 | 审批项 | 状态 |
|------|--------|------|
| @Prime | 哲学一致性 | 待审批 |
| @Sage | 技术可行性 | 待审批 |
| @Builder | 实施计划 | 待审批 |
| @Keeper | 资源评估 | 待审批 |

---

**[Kiro 签名]**
Version: 1.0.0
Date: 2026-03-02
Status: Architecture Design Complete, Pending Approval
Commitment: 符合 SOUL 哲学，为 SharedBrain 的长期演化奠定基础
