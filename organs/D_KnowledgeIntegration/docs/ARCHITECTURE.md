---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# D_KnowledgeIntegration 架构文档

**Version**: 1.0.0
**Last Updated**: 2026-03-18

---

## 1. 系统架构概览

### 1.1 整体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                    External Knowledge Sources                    │
│              (Documentation, APIs, Research Papers)           │
└──────────────────────────┬──────────────────────────────────────┘
                           │ Harvest
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                         D_Harvest                               │
│               Knowledge Acquisition Layer                         │
│   ┌──────────────┐    ┌──────────────┐    ┌───────────────┐ │
│   │   Harvest    │───▶│KnowledgeStore│───▶│FactGraph      │ │
│   │ Orchestrator │    │              │    │Importer        │ │
│   └──────────────┘    └──────────────┘    └───────┬───────┘ │
└─────────────────────────────────────────────────────┼───────────┘
                                                      │ Import
                                                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                          D_Memory                               │
│                   Knowledge Storage Layer                        │
│   ┌──────────────────────────────────────────────────────────┐  │
│   │                    FactGraph                             │  │
│   │         (三元组存储 + 向量索引 + 时效性管理)              │  │
│   └──────────────────────────────────────────────────────────┘  │
└──────────────────────────────┬───────────────────────────────────┘
                               │
                               │ Phase 3: Memory Integration
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                   D_KnowledgeIntegration                         │
│                    Integration Layer                             │
│   ┌───────────────┐  ┌───────────────┐  ┌─────────────────┐  │
│   │KnowledgeQuery │  │Freshness     │  │EnhancedContext  │  │
│   │Service         │  │Manager       │  │Injector         │  │
│   └───────┬───────┘  └───────┬───────┘  └────────┬────────┘  │
│           │                   │                     │            │
│           └───────────────────┼─────────────────────┘            │
│                               ▼                                  │
│   ┌───────────────┐  ┌───────────────┐  ┌─────────────────┐  │
│   │Pattern        │  │Behavior       │  │ADR              │  │
│   │Extractor      │──▶│Optimizer     │──▶│Generator       │  │
│   └───────────────┘  └───────┬───────┘  └────────┬────────┘  │
│                               │                     │            │
│                               └──────────┬──────────┘            │
│                                          ▼                       │
└─────────────────────────────────────────────────────────────────┘
                               │
                               │ Phase 5: Evolution Engine
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                         D_Genesis                                │
│                     Evolution Engine Layer                       │
│   ┌──────────────────────────────────────────────────────────┐  │
│   │                   EvolutionLoop                          │  │
│   │        extract → evaluate → audit → apply               │  │
│   └──────────────────────────────────────────────────────────┘  │
└──────────────────────────────┬───────────────────────────────────┘
                               │
                               │ Phase 6: Feedback Loop
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Feedback Loop                               │
│   ┌──────────────────────────────────────────────────────────┐  │
│   │              FeedbackRecorder                            │  │
│   │        (进化结果写回FactGraph，形成增强循环)              │  │
│   └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### 1.2 组件依赖关系

```
KnowledgeQueryService ──┬──▶ FactGraph
                        │      │
                        │      ├── query()
                        │      ├── recursive_query()
                        │      └── add_fact()
                        │
                        └──▶ FreshnessManager
                               │
                               ├── is_fresh()
                               ├── filter_by_time_window()
                               └── get_freshness_stats()

EnhancedContextInjector ──┬──▶ KnowledgeQueryService
                         │      │
                         │      ├── semantic_search()
                         │      ├── triple_query()
                         │      └── subject_query()
                         │
                         └──▶ ContextInjector (D_Execution)
                                │
                                └── generate_hifi_prompt()

PatternExtractor ─────────┬──▶ KnowledgeQueryService
                        │      │
                        └──▶ FactGraph
                               │
                               ├── extract_patterns()
                               ├── _mine_frequent_patterns()
                               ├── _mine_sequence_patterns()
                               └── _mine_causal_patterns()

BehaviorOptimizer ──────┬──▶ PatternExtractor
                        │      │
                        ├──▶ EvolutionLoop (D_Genesis)
                        │      │
                        └──▶ FactGraph
                               │
                               ├── generate_proposals()
                               ├── evaluate_impact()
                               └── assess_risk()

ADRGenerator ───────────┬──▶ BehaviorOptimizer
                        │      │
                        └──▶ EvolutionLoop
                               │
                               ├── generate_adr()
                               └── approve_adr()
```

---

## 2. 核心组件设计

### 2.1 KnowledgeQueryService

**职责**: 提供统一的知识检索接口

**接口定义**:
```python
class KnowledgeQueryService:
    async def semantic_search(
        query_text: str,
        limit: int = 100,
        time_window_hours: int | None = None
    ) -> KnowledgeResult:
        """语义搜索"""

    async def triple_query(
        subject: str | None = None,
        predicate: str | None = None,
        object: str | None = None,
        limit: int = 100
    ) -> list[tuple[str, str, str, dict]]:
        """三元组查询"""

    async def subject_query(
        subject: str,
        max_depth: int = 2,
        direction: str = "forward"
    ) -> list[tuple[str, str, str, dict]]:
        """主体查询"""
```

### 2.2 FreshnessManager

**职责**: 管理知识的时效性

**接口定义**:
```python
class FreshnessManager:
    def is_fresh(
        subject: str,
        category: str = "default"
    ) -> bool:
        """检查知识是否新鲜"""

    def filter_by_time_window(
        triples: list[tuple],
        hours: int
    ) -> list[tuple]:
        """按时间窗口过滤"""

    def get_freshness_stats() -> dict:
        """获取时效性统计"""
```

### 2.3 EnhancedContextInjector

**职责**: 将知识注入Agent上下文

**接口定义**:
```python
class EnhancedContextInjector(ContextInjector):
    async def inject_harvest_context(
        persona: str,
        task_msg: dict,
        workspace_path: str,
        knowledge_query: str | None = None
    ) -> str:
        """生成包含知识的高保真提示"""
```

### 2.4 PatternExtractor

**职责**: 从FactGraph提取进化模式

**接口定义**:
```python
class PatternExtractor:
    def extract_patterns(
        domain: str | None = None,
        time_window: tuple[float, float] | None = None
    ) -> list[EvolutionPattern]:
        """提取进化模式"""

    def validate_pattern(
        pattern: EvolutionPattern,
        test_data: list[tuple]
    ) -> bool:
        """验证模式有效性"""
```

### 2.5 BehaviorOptimizer

**职责**: 基于模式生成优化提案

**接口定义**:
```python
class BehaviorOptimizer:
    def generate_proposals(
        target_component: str,
        patterns: list[EvolutionPattern] | None = None
    ) -> list[OptimizationProposal]:
        """生成优化提案"""

    def evaluate_impact(
        proposal: OptimizationProposal
    ) -> ImpactAssessment:
        """评估影响"""

    def assess_risk(
        proposal: OptimizationProposal
    ) -> RiskLevel:
        """评估风险"""
```

### 2.6 ADRGenerator

**职责**: 自动生成架构决策记录

**接口定义**:
```python
class ADRGenerator:
    def generate_adr(
        proposal: OptimizationProposal
    ) -> ADR:
        """生成ADR草案"""

    def submit_for_review(
        adr: ADR
    ) -> str:
        """提交审核"""

    def apply_adr(
        adr_id: str
    ) -> bool:
        """应用ADR"""
```

---

## 3. 数据流设计

### 3.1 知识获取流程

```
1. External Sources (API, Web, File)
       │
       ▼
2. HarvestOrchestrator
       │ schedule_harvest()
       ▼
3. Connectors (API, Web)
       │ fetch()
       ▼
4. Content Extractors
       │ extract()
       ▼
5. Quality Gate
       │ validate()
       ▼
6. KnowledgeStore
       │ store_knowledge()
       ▼
7. FactGraphImporter
       │ import_unsynced_knowledge()
       ▼
8. FactGraph
       │ add_fact()
```

### 3.2 知识检索流程

```
1. Agent Request
       │
       ▼
2. KnowledgeQueryService
       │ semantic_search() / triple_query()
       ▼
3. FreshnessManager
       │ filter_by_time_window()
       ▼
4. Quality Filter
       │ filter_by_quality()
       ▼
5. KnowledgeResult
       │
       ▼
6. EnhancedContextInjector
       │ inject_harvest_context()
       ▼
7. Agent Prompt (Enhanced)
```

### 3.3 进化优化流程

```
1. Scheduled Trigger / Manual Trigger
       │
       ▼
2. PatternExtractor
       │ extract_patterns()
       ▼
3. BehaviorOptimizer
       │ generate_proposals()
       ▼
4. Risk Assessment
       │ assess_risk()
       ▼
5. ADRGenerator
       │ generate_adr()
       ▼
6. Governance Approval
       │ approve_adr()
       ▼
7. EvolutionLoop
       │ apply_evolution()
       ▼
8. FeedbackRecorder
       │ record_result()
       ▼
9. FactGraph (Updated)
```

---

## 4. 技术决策

### 4.1 架构决策记录 (ADRs)

| ADR ID | 标题 | 状态 | 决定日期 |
|--------|------|------|----------|
| ADR-001 | 使用异步架构 | Accepted | 2026-03-18 |
| ADR-002 | 知识时效性管理策略 | Accepted | 2026-03-18 |
| ADR-003 | 模式提取算法选择 | Proposed | 2026-03-18 |

### 4.2 设计原则遵循

- **KISS**: 所有组件接口保持简单
- **DRY**: 复用现有的FactGraph和MemoryGateway
- **SOLID**: 每个组件单一职责
- **YAGNI**: 只实现当前所需功能

---

## 5. 性能考虑

### 5.1 性能目标

| 指标 | 目标值 | 测量方式 |
|------|--------|----------|
| 知识查询延迟 | < 50ms | Prometheus metrics |
| 模式提取时间 | < 30s/10万facts | Benchmark test |
| 端到端进化延迟 | < 5min | Integration test |

### 5.2 优化策略

- **缓存**: 对频繁查询的结果进行缓存
- **索引**: FactGraph添加适当的索引
- **异步**: 使用async/await提高并发性能
- **批量**: 批量操作减少数据库交互

---

## 6. 安全考虑

### 6.1 认证与授权

- MemoryGateway HMAC token认证
- KnowledgeQueryService需要有效的token访问
- ADR生成需要经过审核流程

### 6.2 数据安全

- 敏感知识需要加密存储
- 知识来源需要验证
- 操作需要审计日志

---

## 7. 监控与可观测性

### 7.1 关键指标

- `dki_query_total` - 查询总数
- `dki_query_duration_seconds` - 查询延迟
- `dki_pattern_extracted_total` - 提取的模式数
- `dki_adr_generated_total` - 生成的ADR数
- `dki_evolution_applied_total` - 应用的进化数

### 7.2 告警规则

- 查询延迟 > 100ms: P1告警
- 模式提取失败 > 10%: P1告警
- ADR审核超时 > 24h: P2告警

---

## 8. 扩展性设计

### 8.1 插件化架构

- 新的知识源可以通过插件方式添加
- 新的模式提取算法可以作为插件实现
- ADR审核流程可以自定义

### 8.2 水平扩展

- KnowledgeQueryService可以部署多个实例
- PatternExtractor可以使用分布式计算
- FactGraph可以使用分片策略
