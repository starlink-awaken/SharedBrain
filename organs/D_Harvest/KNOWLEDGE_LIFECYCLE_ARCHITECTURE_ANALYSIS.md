---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Knowledge Lifecycle Architecture - Status Analysis

**Version:** 1.0.0
**Date:** 2025-03-18
**Status:** DRAFT
**Owner:** worker-3 (知识架构集成团队)

---

## Executive Summary

本文档分析D-Harvest知识在系统中的完整生命周期，识别关键断裂点和集成需求。

### 关键发现

**✅ 已实现组件:**
- D_Harvest知识获取层 (KnowledgeStore + FactGraphImporter)
- D_Memory FactGraph存储
- D_Memory MemoryGateway (HMAC token-based)
- D_Genesis EvolutionForge (ROI评分 + 技能蒸馏基础)
- D_Execution ContextInjector (基础上下文注入)

**❌ 缺失组件 (需要新建):**
- KnowledgeQueryService (统一知识检索接口)
- FreshnessManager (知识时效性管理)
- PatternExtractor (模式提取器)
- BehaviorOptimizer (行为优化器)
- ADRGenerator (ADR自动生成器)
- EnhancedContextInjector (知识驱动的上下文注入)

**🔗 断裂点识别:**
1. **记忆层断裂** - Agent无法检索FactGraph知识
2. **进化层断裂** - 知识无法驱动系统进化
3. **反馈断裂** - 进化结果无法反馈到知识图谱

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Layer-by-Layer Analysis](#layer-by-layer-analysis)
3. [Integration Gaps](#integration-gaps)
4. [Dependency Graph](#dependency-graph)
5. [Remediation Plan](#remediation-plan)

---

## 1. Architecture Overview

### 1.1 Current State (ASCII)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         EXTERNAL KNOWLEDGE                            │
│                    (Documentation, Research, APIs)                    │
└──────────────────────────────────────┬──────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           D_Harvest                                   │
│  ┌───────────────┐      ┌───────────────┐      ┌───────────────┐      │
│  │HarvestOrchestrator│───▶│KnowledgeStore │───▶│FactGraphImporter│     │
│  └───────────────┘      └───────────────┘      └───────┬───────┘      │
└─────────────────────────────────────────────────┼───────────────────────┘
                                                  │
                                                  ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         D_Memory                                      │
│  ┌─────────────────────────────────────────────────────────────┐     │
│  │                      FactGraph                              │     │
│  │        (sub, pred, obj) + metadata + embeddings           │     │
│  └───────────────┬─────────────────┬───────────────────────────┘     │
│                  │                 │                                  │
│  ┌───────────────▼───────┐  ┌─────▼──────────────┐                  │
│  │  MemoryGateway        │  │  HoloMemory        │                  │
│  │  (HMAC token-based)    │  │  (WM/LTM storage)  │                  │
│  └───────────────────────┘  └────────────────────┘                  │
└─────────────────────────────────────────────────────────────────────────┘
                                                  │
                                                  ▼ [❌ BREAKPOINT #1]
┌─────────────────────────────────────────────────────────────────────────┐
│                        Missing Layer                                   │
│  ┌───────────────────────────────────────────────────────────────┐    │
│  │              ❌ KnowledgeQueryService                        │    │
│  │              ❌ FreshnessManager                            │    │
│  │              ❌ EnhancedContextInjector                     │    │
│  └───────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
                                                  │
                                                  ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         D_Execution                                   │
│  ┌───────────────┐      ┌───────────────┐                           │
│  │Worker Agents  │◀────▶│ContextInjector│  [仅基础实现]            │
│  └───────────────┘      └───────────────┘                           │
└─────────────────────────────────────────────────────────────────────────┘
                                                  │
                                                  ▼ [❌ BREAKPOINT #2]
┌─────────────────────────────────────────────────────────────────────────┐
│                        Missing Layer                                   │
│  ┌───────────────────────────────────────────────────────────────┐    │
│  │              ❌ PatternExtractor                             │    │
│  │              ❌ BehaviorOptimizer                            │    │
│  │              ❌ ADRGenerator                                 │    │
│  └───────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
                                                  │
                                                  ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         D_Genesis                                     │
│  ┌─────────────────────────────────────────────────────────────┐     │
│  │                   EvolutionForge                             │     │
│  │  [ROI评分 + 技能蒸馏基础]                                      │     │
│  │  - evaluate_and_update_roster()                             │     │
│  │  - analyze_and_propose_healing()                             │     │
│  │  - synthesize_new_tool()                                     │     │
│  └───────────────────────────┬─────────────────────────────────┘     │
└──────────────────────────────┼───────────────────────────────────────┘
                               │
                               ▼ [❌ BREAKPOINT #3]
┌─────────────────────────────────────────────────────────────────────────┐
│                        Missing Feedback Loop                           │
│  [进化结果 → FactGraph 更新 ❌]                                        │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.2 Legend

| Symbol | Meaning |
|--------|---------|
| ✅ | Component exists and functional |
| ❌ | Component missing (needs implementation) |
| 🔗 | Integration gap/breakpoint |
| ───▶ | Data flow (working) |
│ ──▶ | Data flow (broken) |

---

## 2. Layer-by-Layer Analysis

### 2.1 D_Harvest - Knowledge Acquisition Layer

**Status:** ✅ 完整实现

**Components:**
- `HarvestOrchestrator` - 协调收割任务
- `KnowledgeStore` - SQLite知识存储
- `FactGraphImporter` - 导出到FactGraph
- `connectors/api.py` - API连接器
- `connectors/web.py` - Web连接器

**Data Flow:**
```
External Sources → Connectors → KnowledgeStore → FactGraphImporter → FactGraph
```

**Integration Status:**
- ✅ KnowledgeStore可以存储知识
- ✅ FactGraphImporter可以导出到FactGraph
- ✅ 支持批量导入和同步标记
- ⚠️ 向量化集成存在但不完整

**Key Files:**
- `organs/D_Harvest/storage/knowledge_store.py`
- `organs/D_Harvest/organs/factgraph_importer.py`

**API Contract:**
```python
class KnowledgeStore:
    async def add_knowledge(self, uri, title, body, metadata, ...) -> int
    async def get_knowledge(self, knowledge_id) -> dict
    async def list_knowledge(self, ...) -> list[dict]
    async def mark_factgraph_synced(self, ids: list[int])

class FactGraphImporter:
    async def import_unsynced_knowledge(self, min_quality, limit) -> ImportResult
    async def sync_specific_items(self, item_ids) -> ImportResult
    async def get_import_stats(self) -> dict
```

---

### 2.2 D_Memory - Storage Layer

**Status:** ✅ 基本实现，需要增强

**Components:**
- `FactGraph` - 三元组知识图谱
- `HoloMemory` - WM/LTM双级存储
- `MemoryGateway` - HMAC token-based访问控制
- `EmbeddingEngine` - 向量化引擎

**Data Flow:**
```
FactGraphImporter → FactGraph.add_fact() → SQLite存储
                                      ↓
                               EmbeddingEngine (可选)
                                      ↓
                               向量索引 (用于语义搜索)
```

**Integration Status:**
- ✅ FactGraph可以存储三元组
- ✅ MemoryGateway提供安全的访问控制
- ✅ HoloMemory支持FTS语义搜索
- ⚠️ 缺少统一的查询服务接口
- ❌ 没有时效性管理

**Key Files:**
- `organs/D_Memory/organs/fact_graph.py`
- `organs/D_Memory/organs/holo_memory.py`
- `organs/D_Memory/organs/memory_gateway.py`

**API Contract:**
```python
# ✅ 实际FactGraph API (已验证)
class FactGraph:
    def add_fact(self, sub: str, pred: str, obj: str, metadata: dict = None) -> str
    def add_facts(self, facts: list, _remote_sync: bool = False) -> list
    def query(self, sub: str = None, pred: str = None, obj: str = None) -> list[dict]
    def recursive_query(self, start_node: str, max_depth: int = 5) -> list[dict]

# ⚠️ 设计文档假设的API (需要适配器实现)
# def query_by_type(type: str) -> list[dict]  # 可通过query()实现
# def get_time_series(domain, time_window)     # 需要新建或避免使用

class HoloMemory:
    def write(self, key, value, importance, ttl, sacred, tags)
    def read(self, key) -> str | None
    def semantic_search(self, query, limit) -> list[dict]
    def keyword_search(self, query, limit) -> list[dict]

class MemoryGateway:
    def issue_access_pass(self, worker_id, role) -> tuple[uri, token]
    def read_memory(self, uri, token, limit) -> list[dict]
    def write_memory(self, uri, token, content) -> str
```

**Gaps:**
1. ❌ 没有KnowledgeQueryService统一查询接口
2. ❌ 没有FreshnessManager管理知识时效性
3. ⚠️ 没有与CognitiveLoop的集成

---

### 2.3 D_Execution - Agent Layer

**Status:** ⚠️ 基础实现，需要增强

**Components:**
- `ContextInjector` - 基础上下文注入
- Worker Agents - 执行任务的Agent

**Current Implementation:**
```python
class ContextInjector:
    @staticmethod
    def generate_hifi_prompt(persona, task_msg, workspace_path) -> str:
        # 生成高保真提示
        # - 基础身份信息
        # - 工作空间边界
        # - 项目内存指针
        # - 退出协议

    @staticmethod
    def prepare_environment(persona, workspace_path) -> dict:
        # 环境变量注入
        # - BOS_ROLE_NAME
        # - BOS_WORKSPACE
        # - MCP_SERVER_URL
```

**Gaps:**
1. ❌ 没有从FactGraph检索知识
2. ❌ 没有FreshnessManager集成
3. ❌ 没有知识触发机制

---

### 2.4 D_Genesis - Evolution Layer

**Status:** ⚠️ 基础实现，需要扩展

**Components:**
- `EvolutionForge` - 进化锻造厂
- `EvolutionLoop` - 进化循环
- `MetaLearningEngine` - 元学习引擎

**Current Implementation:**
```python
class EvolutionForge:
    def evaluate_and_update_roster(self, msg_id, source, content, consumed_eu, ...)
    def analyze_and_propose_healing(self, health_score, context) -> dict
    def synthesize_new_tool(self, tool_name, failure_context) -> dict
    def analyze_failures_for_growth(self) -> dict
```

**Gaps:**
1. ❌ 没有PatternExtractor从FactGraph提取模式
2. ❌ 没有BehaviorOptimizer基于知识优化行为
3. ❌ 没有ADRGenerator自动生成架构决策
4. ❌ 没有反馈回路将进化结果写回FactGraph

---

### 2.5 D_Governance - Governance Layer

**Status:** ✅ 完整实现

**Components:**
- `CognitiveLoop` - observe→think→act→learn循环
- `ADRStorage` - 架构决策记录存储
- `Committee` - 治理委员会

**Integration Status:**
- ✅ CognitiveLoop工作正常
- ✅ ADR可以创建和管理
- ⚠️ 没有与知识检索的集成
- ❌ 没有自动ADR生成

---

## 3. Integration Gaps

### 3.1 Breakpoint #1: Memory Layer - Knowledge Retrieval

**问题:** Agent无法检索FactGraph中的知识

**现状:**
- FactGraph存储了知识三元组
- MemoryGateway提供了访问控制
- 但没有统一的KnowledgeQueryService供Agent使用

**影响:**
- Agent无法利用外部知识
- 知识孤岛问题
- 无法实现知识驱动决策

**解决方案:**
```
需要创建: KnowledgeQueryService
职责:
- 提供统一的查询接口 (语义搜索 + 三元组查询)
- 与FreshnessManager集成过滤过期知识
- 与MemoryGateway集成处理权限
```

**优先级:** P0 (Critical)

---

### 3.2 Breakpoint #2: Context Injection

**问题:** Agent上下文注入不包含FactGraph知识

**现状:**
- ContextInjector只提供基础上下文(身份、工作空间、规则)
- 没有从FactGraph检索相关知识
- 没有时效性管理

**影响:**
- Agent决策基于不完整信息
- 无法利用历史知识
- 知识 investments 浪费

**解决方案:**
```
需要创建: EnhancedContextInjector
职责:
- 根据任务上下文查询相关知识
- 过滤和格式化知识
- 注入到Agent提示中
- 与FreshnessManager集成
```

**优先级:** P0 (Critical)

---

### 3.3 Breakpoint #3: Evolution - Knowledge-Driven

**问题:** 知识无法驱动系统进化

**现状:**
- EvolutionForge有ROI评分和技能蒸馏基础
- 但没有从FactGraph提取模式
- 没有基于知识生成优化提案
- 没有自动ADR生成

**影响:**
- 系统无法自我优化
- 知识积累但无法利用
- 需要人工干预

**解决方案:**
```
需要创建: PatternExtractor, BehaviorOptimizer, ADRGenerator
职责:
- PatternExtractor: 从FactGraph提取进化模式
- BehaviorOptimizer: 基于模式生成优化提案
- ADRGenerator: 自动生成架构决策记录
```

**优先级:** P1 (High)

---

### 3.4 Breakpoint #4: Feedback Loop

**问题:** 进化结果无法反馈回知识图谱

**现状:**
- 进化结果没有被记录到FactGraph
- 没有形成增强循环
- 知识无法自我进化

**影响:**
- 无法验证进化效果
- 无法学习成功/失败模式
- 系统无法持续改进

**解决方案:**
```
需要实现: FeedbackRecorder
职责:
- 记录进化结果到FactGraph
- 标记成功/失败模式
- 更新模式置信度
```

**优先级:** P1 (High)

---

## 4. Dependency Graph

### 4.1 Component Dependencies

```
┌──────────────────────────────────────────────────────────────────────┐
│                         DEPENDENCY GRAPH                            │
│                                                                        │
│  [D_Harvest]                                                           │
│      KnowledgeStore ──┐                                                 │
│      FactGraphImporter ─┼──────▶ [D_Memory]                          │
│                          │            │                                │
│                          │            ▼                                │
│                          │      ┌─────────────────────┐               │
│                          │      │   FactGraph        │               │
│                          │      │   MemoryGateway     │               │
│                          │      │   HoloMemory        │               │
│                          │      └─────────┬───────────┘               │
│                          │                │                           │
│                          │                │ [❌ MISSING]              │
│                          │                ▼                           │
│                          │      ┌─────────────────────┐               │
│                          │      │KnowledgeQueryService│◀────────────┤
│                          │      │FreshnessManager      │              │
│                          │      └──────────┬──────────┘               │
│                          │                 │                          │
│                          │                 ▼                          │
│                          │      ┌─────────────────────┐               │
│                          │      │EnhancedContextInjector│───▶ [D_Execution]│
│                          │      └─────────────────────┘               │
│                          │                                            │
│                          │                │ [❌ MISSING]              │
│                          │                ▼                           │
│                          │      ┌─────────────────────┐               │
│                          │      │PatternExtractor       │               │
│                          │      │BehaviorOptimizer       │               │
│                          │      │ADRGenerator           │               │
│                          │      └──────────┬──────────┘               │
│                          │                 │                          │
│                          ▼                 ▼                          │
│                   [D_Genesis] ◀──────────────────────────────────┤
│                   EvolutionForge                                    │
│                    │                                              │
│                    ▼ [❌ MISSING]                                │
│              ┌──────────────────┐                                 │
│              │FeedbackRecorder │                                 │
│              └────────┬─────────┘                                 │
│                       │                                            │
│                       └───────────────────────────────────────────┘
│                                                                    │
└──────────────────────────────────────────────────────────────────────┘
```

### 4.2 Integration Dependencies

| 组件 | 依赖 | 被依赖 | 优先级 |
|------|------|--------|--------|
| KnowledgeQueryService | FactGraph, MemoryGateway, FreshnessManager | EnhancedContextInjector, PatternExtractor | P0 |
| FreshnessManager | FactGraph | KnowledgeQueryService | P0 |
| EnhancedContextInjector | KnowledgeQueryService | D_Execution Agents | P0 |
| PatternExtractor | FactGraph, KnowledgeQueryService | BehaviorOptimizer | P1 |
| BehaviorOptimizer | PatternExtractor, EvolutionLoop | ADRGenerator | P1 |
| ADRGenerator | BehaviorOptimizer, EvolutionLoop | D_Governance | P1 |
| FeedbackRecorder | EvolutionLoop, ADRGenerator | FactGraph | P1 |

### 4.3 Critical Path

```
Phase 1: Foundation
├── FactGraph schema extension
└── API framework

Phase 2: Knowledge Acquisition
├── KnowledgeStore enhancement
└── FactGraphImporter optimization

Phase 3: Memory Integration [Critical Path]
├── KnowledgeQueryService (P0) ──┐
├── FreshnessManager (P0)         ├──▶ EnhancedContextInjector (P0)
└── HoloMemory integration       ┘

Phase 4: Pattern Recognition
└── PatternExtractor (P1)

Phase 5: Evolution Engine
├── BehaviorOptimizer (P1)
├── ADRGenerator (P1)
└── EvolutionLoop integration

Phase 6: Feedback Loop
└── FeedbackRecorder (P1)
```

---

## 5. Remediation Plan

### 5.1 Priority Matrix

| 缺失组件 | 优先级 | 复杂度 | 依赖 | 预估工期 |
|----------|--------|--------|------|----------|
| KnowledgeQueryService | P0 | 中 | MemoryGateway, FactGraph | 1周 |
| FreshnessManager | P0 | 低 | FactGraph | 3天 |
| EnhancedContextInjector | P0 | 中 | KnowledgeQueryService | 1周 |
| PatternExtractor | P1 | 高 | KnowledgeQueryService | 2周 |
| BehaviorOptimizer | P1 | 高 | PatternExtractor, EvolutionLoop | 2周 |
| ADRGenerator | P1 | 中 | BehaviorOptimizer | 1周 |
| FeedbackRecorder | P1 | 低 | EvolutionLoop, ADRGenerator | 3天 |

### 5.2 Implementation Sequence

**Wave 1 (Week 1-2): Memory Layer Integration**
1. FreshnessManager - 知识时效性管理
2. KnowledgeQueryService - 统一查询接口
3. EnhancedContextInjector - 知识驱动上下文注入

**Wave 2 (Week 3-4): Pattern Recognition**
4. PatternExtractor核心功能
5. 与FactGraph集成测试

**Wave 3 (Week 5-6): Evolution Engine**
6. BehaviorOptimizer实现
7. ADRGenerator实现
8. EvolutionLoop集成

**Wave 4 (Week 7): Feedback Loop**
9. FeedbackRecorder实现
10. 端到端集成测试

### 5.3 Reusability Analysis

**可复用组件:**
- ✅ `FactGraph` - 核心图谱功能完整
- ✅ `MemoryGateway` - 访问控制机制完善
- ✅ `HoloMemory.semantic_search()` - 语义搜索可用
- ✅ `EvolutionForge.evaluate_and_update_roster()` - ROI评分可用
- ✅ `FactGraphImporter` - 批量导入功能完整

**需要新建组件:**
- ❌ `KnowledgeQueryService` - 全新组件
- ❌ `FreshnessManager` - 全新组件
- ❌ `EnhancedContextInjector` - 扩展现有ContextInjector
- ❌ `PatternExtractor` - 全新组件
- ❌ `BehaviorOptimizer` - 全新组件
- ❌ `ADRGenerator` - 全新组件
- ❌ `FeedbackRecorder` - 全新组件

---

## 6. Recommendations

### 6.1 Immediate Actions (This Sprint)

1. **创建KnowledgeQueryService**
   - 定义查询接口Protocol
   - 实现语义搜索和三元组查询
   - 与MemoryGateway集成

2. **实现FreshnessManager**
   - 定义知识时效性数据模型
   - 实现过期检测
   - 实现新鲜度评分

3. **扩展ContextInjector**
   - 集成KnowledgeQueryService
   - 实现知识检索和格式化
   - 更新提示模板

### 6.2 Technical Debts

| 技术债务 | 影响 | 建议解决时间 |
|----------|------|--------------|
| FactGraph性能问题 | 知识检索慢 | Phase 2优化 |
| 向量化索引不完整 | 语义搜索不准确 | Phase 2完成 |
| 没有知识验证 | 低质量知识进入 | Phase 1增加验证 |
| 没有监控告警 | 问题难以发现 | Phase 1建立监控 |

### 6.3 Success Metrics

| 指标 | 当前值 | 目标值 | 测量方式 |
|------|--------|--------|----------|
| Agent可检索知识数量 | 0 | > 1000 | 查询API调用统计 |
| 上下文注入包含知识比例 | 0% | > 80% | 提示内容分析 |
| 知识驱动进化次数 | 0 | > 10 | 进化日志统计 |
| ADR自动生成比例 | 0% | > 50% | ADR创建来源统计 |

---

## Appendix

### A. File Inventory

**Existing Files:**
- `organs/D_Harvest/organs/factgraph_importer.py`
- `organs/D_Harvest/storage/knowledge_store.py`
- `organs/D_Memory/organs/fact_graph.py`
- `organs/D_Memory/organs/holo_memory.py`
- `organs/D_Memory/organs/memory_gateway.py`
- `organs/D-Execution/organs/engine/context_injector.py`
- `organs/D-Genesis/organs/evolution_forge.py`
- `organs/D_Governance/organs/cognitive_loop.py`
- `organs/D_Governance/organs/adr_storage.py`

**Files to Create:**
- `organs/D_KnowledgeIntegration/services/knowledge_query_service.py`
- `organs/D_KnowledgeIntegration/services/freshness_manager.py`
- `organs/D_KnowledgeIntegration/services/enhanced_context_injector.py`
- `organs/D_KnowledgeIntegration/evolution/pattern_extractor.py`
- `organs/D_KnowledgeIntegration/evolution/behavior_optimizer.py`
- `organs/D_KnowledgeIntegration/evolution/adr_generator.py`
- `organs/D_KnowledgeIntegration/feedback/feedback_recorder.py`

### B. API Interface Definitions

**IKnowledgeQuery (Protocol):**
```python
from typing import Protocol

class IKnowledgeQuery(Protocol):
    async def semantic_search(self, query: str, limit: int) -> list[dict]:
        """语义搜索"""
    async def triple_query(self, sub: str | None, pred: str | None,
                          obj: str | None) -> list[tuple]:
        """三元组查询"""
    async def hybrid_query(self, query: str, filters: dict) -> list[dict]:
        """混合查询"""
    async def get_related_entities(self, entity: str, depth: int) -> list[dict]:
        """获取关联实体"""
```

**IFreshnessManager (Protocol):**
```python
class IFreshnessManager(Protocol):
    async def is_fresh(self, fact_id: str) -> bool:
        """检查知识是否新鲜"""
    async def get_freshness_score(self, fact_id: str) -> float:
        """获取新鲜度分数"""
    async def mark_stale(self, fact_id: str) -> None:
        """标记知识为过期"""
    async def cleanup_stale(self, threshold_days: int) -> int:
        """清理过期知识"""
```

### C. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2025-03-18 | Initial architecture analysis |

---

**审批:**

| 角色 | 姓名 | 签名 | 日期 |
|------|------|------|------|
| 架构师 | | | |
| 技术负责人 | | | |
| 产品负责人 | | | |
