---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# D-Memory层知识集成设计方案

**版本**: 1.0.0
**作者**: worker-2 (知识架构集成团队)
**日期**: 2025-03-18
**状态**: 设计中

---

## 1. 概述

### 1.1 设计目标

让Agent能够检索和使用D_Harvest收割的外部知识，实现：
- Agent通过统一接口检索FactGraph中的知识
- 知识自动注入到Agent上下文中
- 知识时效性自动管理
- 与CognitiveLoop无缝集成

### 1.2 设计原则

- **KISS**: 简单的接口，清晰的职责
- **DRY**: 复用现有FactGraphImporter和MemoryGateway
- **SOLID-S**: 每个组件单一职责
- **SOLID-O**: 可扩展的查询接口

---

## 2. 组件架构设计

### 2.1 架构概览

```mermaid
graph TB
    subgraph "D_Harvest"
        A[HarvestOrchestrator] --> B[KnowledgeStore]
        B --> C[FactGraphImporter]
    end

    subgraph "D_Memory"
        C --> D[FactGraph]
        E[MemoryGateway] --> D
    end

    subgraph "集成层 (本设计)"
        F[KnowledgeQueryService]
        G[EnhancedContextInjector]
        H[FreshnessManager]
        I[CognitiveLoopIntegration]
    end

    subgraph "D_Governance"
        J[CognitiveLoop]
    end

    subgraph "D_Execution"
        K[Worker Agent]
    end

    D --> F
    F --> G
    D --> H
    H --> F
    J --> I
    I --> F
    G --> K

    style F fill:#e1f5ff
    style G fill:#e1f5ff
    style H fill:#e1f5ff
    style I fill:#e1f5ff
```

### 2.2 组件职责

| 组件 | 职责 | 依赖 |
|------|------|------|
| **KnowledgeQueryService** | 知识检索服务，提供统一查询接口 | FactGraph, FreshnessManager |
| **EnhancedContextInjector** | 上下文注入器，将知识注入Agent提示 | KnowledgeQueryService |
| **FreshnessManager** | 知识时效性管理，过滤过期知识 | FactGraph |
| **CognitiveLoopIntegration** | 认知循环集成，在OBSERVE阶段注入知识 | KnowledgeQueryService, CognitiveLoop |

---

## 3. 组件详细设计

### 3.1 KnowledgeQueryService

**职责**: 提供统一的知识检索接口，支持语义搜索和三元组查询。

```python
"""
知识检索服务 - KnowledgeQueryService

提供统一的FactGraph知识检索接口，支持多种查询模式。
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any

from organs.D_Memory.organs.fact_graph import FactGraph

_log = logging.getLogger(__name__)


@dataclass
class KnowledgeQuery:
    """知识查询请求"""
    query: str                    # 查询文本或节点ID
    query_type: str = "semantic"  # semantic | triple | subject
    max_depth: int = 2            # 三元组遍历深度
    limit: int = 100              # 结果数量限制
    min_quality: float = 0.6      # 最低质量分数
    time_window_hours: int | None = None  # 时间窗口（小时）


@dataclass
class KnowledgeResult:
    """知识查询结果"""
    triples: list[tuple[str, str, str, dict]]  # (subject, predicate, object, metadata)
    metadata: dict[str, Any] = field(default_factory=dict)
    total_count: int = 0
    query_time_ms: float = 0.0


class KnowledgeQueryService:
    """
    知识检索服务

    职责：
    - 提供统一的FactGraph查询接口
    - 支持语义搜索、三元组查询、主体查询
    - 集成FreshnessManager进行时效性过滤
    - 返回结构化的知识结果

    遵循原则：
    - KISS: 简单的查询接口，不实现复杂推理
    - SRP: 只负责查询，不负责注入
    """

    def __init__(
        self,
        factgraph: FactGraph,
        freshness_manager: FreshnessManager | None = None
    ):
        """
        初始化查询服务

        Args:
            factgraph: FactGraph实例
            freshness_manager: 时效性管理器（可选）
        """
        self.fg = factgraph
        self.freshness = freshness_manager or FreshnessManager(factgraph)

    async def query_knowledge(
        self,
        query: KnowledgeQuery
    ) -> KnowledgeResult:
        """
        执行知识查询

        Args:
            query: KnowledgeQuery查询请求

        Returns:
            KnowledgeResult查询结果
        """
        start_time = datetime.now(UTC)

        try:
            if query.query_type == "semantic":
                results = await self._semantic_search(query)
            elif query.query_type == "triple":
                results = await self._triple_query(query)
            elif query.query_type == "subject":
                results = await self._subject_query(query)
            else:
                _log.warning(f"Unknown query_type: {query.query_type}")
                results = []

            # 时效性过滤
            if query.time_window_hours:
                results = self.freshness.filter_by_time_window(
                    results,
                    hours=query.time_window_hours
                )

            # 质量过滤
            results = self._filter_by_quality(results, query.min_quality)

            # 限制数量
            results = results[:query.limit]

            elapsed = (datetime.now(UTC) - start_time).total_seconds() * 1000

            return KnowledgeResult(
                triples=results,
                total_count=len(results),
                query_time_ms=elapsed
            )

        except Exception as e:
            _log.error(f"Query failed: {e}", exc_info=True)
            return KnowledgeResult(triples=[], query_time_ms=0.0)

    async def semantic_search(
        self,
        query_text: str,
        limit: int = 100,
        time_window_hours: int | None = None
    ) -> KnowledgeResult:
        """
        语义搜索接口

        Args:
            query_text: 搜索文本
            limit: 结果数量限制
            time_window_hours: 时间窗口（小时）

        Returns:
            KnowledgeResult搜索结果
        """
        query = KnowledgeQuery(
            query=query_text,
            query_type="semantic",
            limit=limit,
            time_window_hours=time_window_hours
        )
        return await self.query_knowledge(query)

    async def _semantic_search(
        self,
        query: KnowledgeQuery
    ) -> list[tuple[str, str, str, dict]]:
        """
        执行语义搜索

        简化实现：基于文本匹配搜索KnowledgeItem节点
        完整实现可使用向量嵌入相似度搜索
        """
        # 这里简化实现，实际可集成向量搜索
        return await self._search_by_text(query.query, query.limit)

    async def _triple_query(
        self,
        query: KnowledgeQuery
    ) -> list[tuple[str, str, str, dict]]:
        """执行三元组查询

        使用实际FactGraph API: query(sub=None, pred=None, obj=None)
        """
        # 解析查询为 S-P-O 模式
        parts = query.query.split()
        if len(parts) >= 1:
            subject = parts[0] if len(parts) > 0 else None
            predicate = parts[1] if len(parts) > 1 else None
            # 使用实际FactGraph.query API
            results = self.fg.query(sub=subject, pred=predicate)
            # 转换为三元组格式
            return [(r.get('sub', ''), r.get('pred', ''), r.get('obj', ''), r) for r in results]
        return []

    async def _subject_query(
        self,
        query: KnowledgeQuery
    ) -> list[tuple[str, str, str, dict]]:
        """执行主体查询

        使用实际FactGraph API: recursive_query(start_node, max_depth)
        """
        # 使用实际FactGraph.recursive_query API
        results = self.fg.recursive_query(
            query.query,
            max_depth=query.max_depth
        )
        # 转换为三元组格式
        return [(r.get('sub', ''), r.get('pred', ''), r.get('obj', ''), r) for r in results]

    async def _search_by_text(
        self,
        text: str,
        limit: int
    ) -> list[tuple[str, str, str, dict]]:
        """基于文本搜索（简化实现）"""
        # 搜索标题或描述包含text的KnowledgeItem
        results = []
        for item in self.fg.query_by_type("KnowledgeItem"):
            title = item.get("dct_title", "")
            desc = item.get("dct_description", "")
            if text.lower() in title.lower() or text.lower() in desc.lower():
                results.append(item)
            if len(results) >= limit:
                break
        return results

    def _filter_by_quality(
        self,
        results: list[tuple[str, str, str, dict]],
        min_quality: float
    ) -> list[tuple[str, str, str, dict]]:
        """按质量分数过滤"""
        filtered = []
        for subj, pred, obj, meta in results:
            quality = float(meta.get("bos_qualityScore", 0.0))
            if quality >= min_quality:
                filtered.append((subj, pred, obj, meta))
        return filtered
```

### 3.2 Enhanced ContextInjector

**职责**: 在现有ContextInjector基础上，增加Harvest知识注入能力。

```python
"""
增强版上下文注入器 - EnhancedContextInjector

在现有ContextInjector基础上，集成知识检索和注入能力。
"""
from __future__ import annotations

import logging
from typing import Any

from organs.D_Execution.organs.engine.context_injector import ContextInjector

_log = logging.getLogger(__name__)


class EnhancedContextInjector(ContextInjector):
    """
    增强版上下文注入器

    职责：
    - 继承原有ContextInjector功能
    - 集成KnowledgeQueryService检索知识
    - 将检索到的知识注入Agent提示
    - 控制注入内容的长度，避免超出token限制

    遵循原则：
    - OCP: 扩展而非修改原有ContextInjector
    - KISS: 简单的文本拼接，不处理复杂格式
    """

    def __init__(
        self,
        query_service: KnowledgeQueryService,
        max_knowledge_tokens: int = 2000
    ):
        """
        初始化增强注入器

        Args:
            query_service: KnowledgeQueryService实例
            max_knowledge_tokens: 知识内容最大token数估算
        """
        # 不调用super().__init__()因为父类只有静态方法
        self.query_service = query_service
        self.max_tokens = max_knowledge_tokens

    async def inject_harvest_context(
        self,
        persona: str,
        task_msg: dict,
        workspace_path: str,
        knowledge_query: str | None = None
    ) -> str:
        """
        生成包含Harvest知识的高保真提示

        Args:
            persona: Agent角色
            task_msg: 任务消息
            workspace_path: 工作空间路径
            knowledge_query: 知识查询关键词（可选）

        Returns:
            完整的提示字符串
        """
        # 获取基础提示
        base_prompt = self.generate_hifi_prompt(persona, task_msg, workspace_path)

        # 如果提供了知识查询，检索知识
        if knowledge_query:
            knowledge_section = await self._retrieve_and_format_knowledge(
                knowledge_query
            )
        else:
            knowledge_section = ""

        # 组合提示
        enhanced_prompt = f"""{base_prompt}

[EXTERNAL KNOWLEDGE BASE]
{knowledge_section}
---
"""

        return enhanced_prompt

    async def _retrieve_and_format_knowledge(
        self,
        query: str
    ) -> str:
        """
        检索并格式化知识

        Args:
            query: 查询关键词

        Returns:
            格式化的知识文本
        """
        try:
            result = await self.query_service.semantic_search(
                query_text=query,
                limit=20,
                time_window_hours=168  # 一周内的知识
            )

            if not result.triples:
                return "No relevant knowledge found."

            # 格式化为可读文本
            formatted = self._format_triples(result.triples)

            # 如果超出token限制，截断
            if len(formatted) > self.max_tokens * 3:  # 粗略估算
                formatted = formatted[:self.max_tokens * 3] + "\n...[truncated]"

            return formatted

        except Exception as e:
            _log.error(f"Failed to retrieve knowledge: {e}")
            return "[Error retrieving knowledge]"

    def _format_triples(
        self,
        triples: list[tuple[str, str, str, dict]]
    ) -> str:
        """
        将三元组格式化为可读文本

        Args:
            triples: 三元组列表

        Returns:
            格式化文本
        """
        lines = []
        for subj, pred, obj, meta in triples:
            # 跳过内部类型三元组
            if pred in ["rdf_type", "bos_harvestedAt"]:
                continue

            # 格式化为可读形式
            readable_pred = self._readable_predicate(pred)
            lines.append(f"- {subj}: {readable_pred} = {obj}")

        return "\n".join(lines)

    def _readable_predicate(self, predicate: str) -> str:
        """将谓词转换为可读形式"""
        mapping = {
            "dct_title": "标题",
            "dct_source": "来源",
            "dct_description": "描述",
            "bos_qualityScore": "质量分数",
            "bos_visibility": "可见性",
        }
        return mapping.get(predicate, predicate)

    async def prepare_environment_with_knowledge(
        self,
        persona: str,
        workspace_path: str,
        knowledge_query: str | None = None
    ) -> dict:
        """
        准备包含知识访问的环境变量

        Args:
            persona: Agent角色
            workspace_path: 工作空间路径
            knowledge_query: 知识查询关键词（可选）

        Returns:
            环境变量字典
        """
        env = self.prepare_environment(persona, workspace_path)

        # 添加知识查询参数
        if knowledge_query:
            env["BOS_KNOWLEDGE_QUERY"] = knowledge_query

        return env
```

### 3.3 FreshnessManager

**职责**: 管理知识的时效性，过滤过期知识。

```python
"""
知识时效性管理器 - FreshnessManager

基于harvested_at时间戳管理知识时效性。
"""
from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta

from organs.D_Memory.organs.fact_graph import FactGraph

_log = logging.getLogger(__name__)


class FreshnessManager:
    """
    知识时效性管理器

    职责：
    - 检查知识是否新鲜
    - 按时间窗口过滤知识
    - 更新知识时效性状态

    遵循原则：
    - KISS: 简单的时间窗口策略
    - SRP: 只负责时效性，不负责检索
    """

    # 默认时效性规则（小时）
    DEFAULT_FRESHNESS_HOURS = {
        "default": 168,      # 默认7天
        "news": 24,          # 新闻1天
        "documentation": 720,  # 文档30天
        "research": 168,     # 研究论文7天
    }

    def __init__(self, factgraph: FactGraph):
        """
        初始化时效性管理器

        Args:
            factgraph: FactGraph实例
        """
        self.fg = factgraph

    def is_fresh(
        self,
        subject: str,
        category: str = "default"
    ) -> bool:
        """
        检查知识是否新鲜

        Args:
            subject: 知识节点ID
            category: 知识类别

        Returns:
            是否新鲜
        """
        try:
            # 获取harvested_at时间
            harvested_at = self._get_harvest_time(subject)
            if not harvested_at:
                return False

            # 获取时效性规则
            hours = self.DEFAULT_FRESHNESS_HOURS.get(category, 168)
            threshold = datetime.now(UTC) - timedelta(hours=hours)

            return harvested_at > threshold

        except Exception as e:
            _log.warning(f"Failed to check freshness for {subject}: {e}")
            return False

    def update_freshness(
        self,
        subject: str,
        category: str = "default"
    ) -> bool:
        """
        更新知识时效性（实际上是更新harvested_at）

        Args:
            subject: 知识节点ID
            category: 知识类别

        Returns:
            是否成功更新
        """
        # 这个方法在重新收割时调用
        # 实际的更新由FactGraphImporter完成
        _log.debug(f"Freshness update requested for {subject}")
        return True

    def filter_by_time_window(
        self,
        triples: list[tuple[str, str, str, dict]],
        hours: int
    ) -> list[tuple[str, str, str, dict]]:
        """
        按时间窗口过滤三元组

        Args:
            triples: 三元组列表
            hours: 时间窗口（小时）

        Returns:
            过滤后的三元组列表
        """
        threshold = datetime.now(UTC) - timedelta(hours=hours)

        filtered = []
        for subj, pred, obj, meta in triples:
            harvested_at_str = meta.get("created_at", "")
            if harvested_at_str:
                try:
                    harvested_at = datetime.fromisoformat(harvested_at_str)
                    if harvested_at > threshold:
                        filtered.append((subj, pred, obj, meta))
                except ValueError:
                    _log.debug(f"Invalid datetime: {harvested_at_str}")
            else:
                # 没有时间戳，保留
                filtered.append((subj, pred, obj, meta))

        return filtered

    def _get_harvest_time(self, subject: str) -> datetime | None:
        """获取知识的收割时间"""
        try:
            triples = self.fg.recursive_query(subject, max_depth=1)
            for subj, pred, obj, meta in triples:
                if pred == "bos_harvestedAt":
                    return datetime.fromisoformat(obj)
            return None
        except Exception:
            return None

    def get_freshness_stats(self) -> dict:
        """获取时效性统计信息"""
        stats = {
            "total_items": 0,
            "fresh_items": 0,
            "stale_items": 0,
            "categories": {}
        }
        # 实现统计逻辑
        return stats
```

### 3.4 CognitiveLoop集成

**职责**: 在CognitiveLoop的OBSERVE阶段注入外部知识。

```python
"""
CognitiveLoop知识集成 - CognitiveLoopIntegration

在认知循环的OBSERVE阶段注入外部知识。
"""
from __future__ import annotations

import logging
from typing import Any

from organs.D_Governance.organs.cognitive_loop import (
    CognitiveLoop,
    CognitiveLoopPhase,
    LoopIteration
)

_log = logging.getLogger(__name__)


class CognitiveLoopIntegration:
    """
    认知循环知识集成

    职责：
    - 在OBSERVE阶段注入外部知识
    - 将知识检索结果添加到循环输入
    - 不干扰原有的认知循环逻辑

    遵循原则：
    - OCP: 扩展而非修改CognitiveLoop
    - KISS: 简单的包装器，不改变原有流程
    """

    def __init__(
        self,
        cognitive_loop: CognitiveLoop,
        query_service: KnowledgeQueryService
    ):
        """
        初始化集成

        Args:
            cognitive_loop: CognitiveLoop实例
            query_service: KnowledgeQueryService实例
        """
        self.loop = cognitive_loop
        self.query_service = query_service

    async def observe_with_knowledge(
        self,
        inputs: dict[str, Any],
        knowledge_query: str | None = None
    ) -> LoopIteration:
        """
        带知识检索的OBSERVE阶段

        Args:
            inputs: 原始输入
            knowledge_query: 知识查询关键词（可选）

        Returns:
            LoopIteration迭代结果
        """
        # 如果提供了知识查询，检索知识
        if knowledge_query:
            knowledge_result = await self.query_service.semantic_search(
                query_text=knowledge_query,
                limit=50,
                time_window_hours=168
            )

            # 将知识添加到输入
            enhanced_inputs = {
                **inputs,
                "external_knowledge": {
                    "query": knowledge_query,
                    "results_count": knowledge_result.total_count,
                    "triples": knowledge_result.triples[:20]  # 限制数量
                }
            }
        else:
            enhanced_inputs = inputs

        # 执行原有的OBSERVE阶段
        return await self.loop.run_iteration(
            phase=CognitiveLoopPhase.OBSERVE,
            inputs=enhanced_inputs
        )

    async def run_full_loop_with_knowledge(
        self,
        initial_inputs: dict[str, Any],
        knowledge_query: str | None = None
    ) -> list[LoopIteration]:
        """
        运行完整认知循环，并在OBSERVE阶段注入知识

        Args:
            initial_inputs: 初始输入
            knowledge_query: 知识查询关键词（可选）

        Returns:
            所有迭代的列表
        """
        iterations = []

        # OBSERVE with knowledge
        observe_result = await self.observe_with_knowledge(
            initial_inputs,
            knowledge_query
        )
        iterations.append(observe_result)

        # THINK, ACT, LEARN (without knowledge injection)
        for phase in [CognitiveLoopPhase.THINK, CognitiveLoopPhase.ACT, CognitiveLoopPhase.LEARN]:
            result = await self.loop.run_iteration(
                phase=phase,
                inputs=observe_result.outputs
            )
            iterations.append(result)
            observe_result = result

        return iterations
```

---

## 4. 接口定义汇总

### 4.1 KnowledgeQueryService接口

```python
class KnowledgeQueryService:
    async def query_knowledge(query: KnowledgeQuery) -> KnowledgeResult
    async def semantic_search(query_text: str, limit: int, time_window_hours: int) -> KnowledgeResult
```

### 4.2 EnhancedContextInjector接口

```python
class EnhancedContextInjector(ContextInjector):
    async def inject_harvest_context(persona: str, task_msg: dict, workspace_path: str, knowledge_query: str) -> str
    async def prepare_environment_with_knowledge(persona: str, workspace_path: str, knowledge_query: str) -> dict
```

### 4.3 FreshnessManager接口

```python
class FreshnessManager:
    def is_fresh(subject: str, category: str) -> bool
    def update_freshness(subject: str, category: str) -> bool
    def filter_by_time_window(triples: list, hours: int) -> list
```

### 4.4 CognitiveLoopIntegration接口

```python
class CognitiveLoopIntegration:
    async def observe_with_knowledge(inputs: dict, knowledge_query: str) -> LoopIteration
    async def run_full_loop_with_knowledge(initial_inputs: dict, knowledge_query: str) -> list[LoopIteration]
```

---

## 5. 集成流程

### 5.1 知识检索流程

```mermaid
sequenceDiagram
    participant Agent
    participant KQS as KnowledgeQueryService
    participant FG as FactGraph
    participant FM as FreshnessManager

    Agent->>KQS: semantic_search(query)
    KQS->>FG: query_by_type("KnowledgeItem")
    FG-->>KQS: triples

    KQS->>FM: filter_by_time_window(triples)
    FM-->>KQS: filtered_triples

    KQS->>KQS: _filter_by_quality()
    KQS-->>Agent: KnowledgeResult
```

### 5.2 上下文注入流程

```mermaid
sequenceDiagram
    participant Orchestrator
    participant ECI as EnhancedContextInjector
    participant KQS as KnowledgeQueryService
    participant Worker

    Orchestrator->>ECI: inject_harvest_context()
    ECI->>KQS: semantic_search(knowledge_query)
    KQS-->>ECI: KnowledgeResult
    ECI->>ECI: _format_triples()
    ECI-->>Orchestrator: enhanced_prompt
    Orchestrator->>Worker: spawn(enhanced_prompt)
```

### 5.3 时效性检查流程

```mermaid
flowchart TD
    A[知识查询] --> B{有时间窗口?}
    B -->|是| C[获取harvested_at]
    B -->|否| F[返回所有结果]
    C --> D{harvested_at > 阈值?}
    D -->|是| E[保留结果]
    D -->|否| G[过滤掉]
    E --> F
    G --> F
```

### 5.4 CognitiveLoop集成流程

```mermaid
sequenceDiagram
    participant CLI as CognitiveLoopIntegration
    participant CL as CognitiveLoop
    participant KQS as KnowledgeQueryService
    participant Worker

    CLI->>KQS: semantic_search(knowledge_query)
    KQS-->>CLI: KnowledgeResult

    CLI->>CL: observe_with_knowledge(enhanced_inputs)
    CL-->>CLI: LoopIteration(OBSERVE)

    CLI->>CL: run_iteration(THINK)
    CL-->>CLI: LoopIteration(THINK)

    CLI->>CL: run_iteration(ACT)
    CL-->>CLI: LoopIteration(ACT)

    CLI->>CL: run_iteration(LEARN)
    CL-->>CLI: LoopIteration(LEARN)
```

---

## 6. 实施清单

### 阶段一：核心组件实现 (2-3天)

- [ ] **T1.1**: 实现KnowledgeQueryService类
  - 创建文件：`organs/D_Memory/organs/knowledge_query_service.py`
  - 实现query_knowledge方法
  - 实现semantic_search方法
  - 实现_triple_query和_subject_query私有方法

- [ ] **T1.2**: 实现FreshnessManager类
  - 创建文件：`organs/D_Memory/organs/freshness_manager.py`
  - 实现is_fresh方法
  - 实现filter_by_time_window方法
  - 实现get_freshness_stats方法

- [ ] **T1.3**: 实现EnhancedContextInjector类
  - 创建文件：`organs/D_Execution/organs/engine/enhanced_context_injector.py`
  - 继承ContextInjector
  - 实现inject_harvest_context方法
  - 实现_retrieve_and_format_knowledge私有方法

- [ ] **T1.4**: 单元测试
  - KnowledgeQueryService测试
  - FreshnessManager测试
  - EnhancedContextInjector测试

### 阶段二：集成与验证 (2-3天)

- [ ] **T2.1**: 实现CognitiveLoopIntegration
  - 创建文件：`organs/D_Governance/organs/cognitive_knowledge_integration.py`
  - 实现observe_with_knowledge方法
  - 实现run_full_loop_with_knowledge方法

- [ ] **T2.2**: 集成测试
  - KnowledgeQueryService + FactGraph集成测试
  - EnhancedContextInjector + Worker集成测试
  - CognitiveLoop + Knowledge集成测试

- [ ] **T2.3**: 端到端测试
  - Harvest -> FactGraph -> Agent完整流程测试
  - 验证知识正确注入Agent上下文

- [ ] **T2.4**: 性能优化
  - 查询性能基准测试
  - 缓存策略实现（如果需要）

### 阶段三：文档与部署 (1天)

- [ ] **T3.1**: API文档生成
  - 使用pydoc生成接口文档
  - 补充使用示例

- [ ] **T3.2**: 部署配置
  - 环境变量配置
  - 服务启动脚本

- [ ] **T3.3**: 监控配置
  - 添加日志输出
  - 配置Prometheus指标（如果需要）

---

## 7. 依赖项

### 7.1 运行时依赖

```txt
# 现有依赖（无需新增）
- organs.D_Memory.organs.fact_graph
- organs.D_Memory.organs.memory_gateway
- organs.D_Execution.organs.engine.context_injector
- organs.D_Governance.organs.cognitive_loop
- organs.D_Harvest.storage.knowledge_store
- organs.D_Harvest.organs.factgraph_importer
```

### 7.2 开发依赖

```txt
# 测试
pytest>=9.0.0
pytest-asyncio>=0.24.0

# 代码质量
ruff>=0.9.0
mypy>=1.14.0
```

---

## 8. 风险与缓解

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|----------|
| FactGraph schema不匹配 | 高 | 低 | 提前验证schema兼容性 |
| 查询性能问题 | 中 | 中 | 实现查询缓存 |
| 上下文超出token限制 | 中 | 高 | 实现内容截断和摘要 |
| CognitiveLoop接口变化 | 低 | 低 | 使用适配器模式隔离变化 |

---

## 9. 附录

### 9.1 文件结构

```
organs/
├── D_Memory/
│   └── organs/
│       ├── knowledge_query_service.py      # 新增
│       └── freshness_manager.py            # 新增
├── D_Execution/
│   └── organs/
│       └── engine/
│           └── enhanced_context_injector.py # 新增
├── D_Governance/
│   └── organs/
│       └── cognitive_knowledge_integration.py # 新增
└── D_Harvest/
    └── D_MEMORY_LAYER_INTEGRATION_DESIGN.md # 本文档
```

### 9.2 配置示例

```yaml
# config/knowledge_integration.yaml
knowledge_query:
  default_limit: 100
  max_depth: 2
  min_quality: 0.6

freshness:
  default_hours: 168
  news_hours: 24
  documentation_hours: 720

context_injection:
  max_knowledge_tokens: 2000
  enabled: true
```

---

**文档结束**
