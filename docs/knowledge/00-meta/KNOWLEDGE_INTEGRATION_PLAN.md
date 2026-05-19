---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Knowledge 集成方案

## 概述

将新整理的 `docs/docs/knowledge/` 目录作为 D_KnowledgeIntegration 的数据上游，实现知识文件的自动收割、索引和注入。

## 数据流向

```
docs/docs/knowledge/ (Markdown文件)
    ↓
KnowledgeHarvester (新增)
    ↓ 解析、提取、向量化
FactGraph (存储三元组)
    ↓
KnowledgeQueryService (查询)
    ↓
ContextInjector (注入)
    ↓
Agent Workers (使用)
```

## 集成架构

### 1. 数据模型

```python
# knowledge 文件结构
{
    "path": "02-skills/theory/anthropic_skills_essence.md",
    "frontmatter": {
        "source": "zhihu",
        "tags": ["skills", "anthropic"],
        "date": "2026-03-25"
    },
    "content": "# 文章标题\n\n...",
    "metadata": {
        "category": "02-skills",
        "subcategory": "theory",
        "word_count": 2500,
        "last_modified": "2026-03-25T22:00:00Z"
    }
}
```

### 2. 核心组件

#### KnowledgeHarvester (新建)

```python
# organs/D_KnowledgeIntegration/organs/knowledge_harvester.py

from pathlib import Path
from typing import List, Dict, Any
import frontmatter
from datetime import datetime

class KnowledgeHarvester:
    """知识文件收割器"""

    def __init__(self, knowledge_root: Path):
        self.knowledge_root = knowledge_root
        self.categories = {
            "01-agent": "agent_frameworks",
            "02-skills": "skills_system",
            "03-harness": "harness_engineering",
            "04-memory": "memory_systems",
            "05-context": "context_engineering",
            "06-models": "models_deep_learning",
            "07-tools": "tools_cli",
            "08-evaluation": "evaluation",
            "09-evolution": "evolution_learning",
            "10-production": "production_systems",
            "11-research": "research_papers",
            "12-trends": "trends"
        }

    def harvest(self) -> List[Dict[str, Any]]:
        """收割所有知识文件"""
        articles = []
        for md_file in self.knowledge_root.rglob("*.md"):
            if self._should_skip(md_file):
                continue
            article = self._parse_article(md_file)
            if article:
                articles.append(article)
        return articles

    def _parse_article(self, path: Path) -> Dict[str, Any]:
        """解析单个文章文件"""
        post = frontmatter.load(path)

        return {
            "path": str(path.relative_to(self.knowledge_root)),
            "frontmatter": post.metadata,
            "content": post.content,
            "metadata": {
                "category": self._extract_category(path),
                "word_count": len(post.content.split()),
                "last_modified": datetime.fromtimestamp(
                    path.stat().st_mtime
                ).isoformat()
            }
        }

    def _should_skip(self, path: Path) -> bool:
        """跳过不需要处理的文件"""
        return (
            "00-meta" in str(path) or  # 跳过元数据目录
            path.name.startswith("_") or  # 跳过隐藏文件
            path.suffix != ".md"  # 非 Markdown 文件
        )
```

#### TripleExtractor (新建)

```python
# organs/D_KnowledgeIntegration/organs/triple_extractor.py

from typing import List, Tuple
import re

class TripleExtractor:
    """从知识文件中提取三元组"""

    def extract(self, article: Dict[str, Any]) -> List[Tuple[str, str, str]]:
        """提取知识三元组"""
        triples = []
        content = article["content"]
        path = article["path"]

        # 1. 提取分类关系
        category = article["metadata"]["category"]
        for tag in article["frontmatter"].get("tags", []):
            triples.append((tag, "belongs_to", category))

        # 2. 提取关键概念 (使用简单的 NLP)
        concepts = self._extract_concepts(content)
        for concept in concepts:
            triples.append((concept, "mentioned_in", path))

        # 3. 提取来源关系
        source = article["frontmatter"].get("来源", article["frontmatter"].get("source"))
        if source:
            triples.append((path, "sourced_from", source))

        return triples

    def _extract_concepts(self, content: str) -> List[str]:
        """从内容中提取关键概念"""
        # 简单实现：提取加粗的术语
        pattern = r"\*\*([^*]+)\*\*"
        matches = re.findall(pattern, content)
        return list(set(matches))
```

#### VectorIndexer (扩展现有)

```python
# organs/D_KnowledgeIntegration/services/vector_search_adapter.py (扩展)

from typing import List, Dict
import numpy as np

class VectorIndexer:
    """知识向量索引"""

    def __init__(self, vector_adapter):
        self.adapter = vector_adapter
        self.index = {}  # path -> embedding

    def index_articles(self, articles: List[Dict[str, Any]]):
        """为所有文章建立向量索引"""
        for article in articles:
            # 组合标题和内容
            text = self._prepare_text(article)
            # 生成嵌入向量
            embedding = self.adapter.embed_text(text)
            # 存储索引
            self.index[article["path"]] = {
                "embedding": embedding,
                "metadata": article["metadata"],
                "frontmatter": article["frontmatter"]
            }

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """语义搜索知识文章"""
        query_embedding = self.adapter.embed_text(query)

        # 计算相似度
        results = []
        for path, data in self.index.items():
            similarity = self._cosine_similarity(
                query_embedding,
                data["embedding"]
            )
            results.append({
                "path": path,
                "similarity": similarity,
                "metadata": data["metadata"]
            })

        # 排序并返回 top_k
        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:top_k]

    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """计算余弦相似度"""
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
```

### 3. 集成流程

```python
# organs/D_KnowledgeIntegration/services/knowledge_integration_service.py

class KnowledgeIntegrationService:
    """知识集成服务"""

    def __init__(self, knowledge_root: Path, fact_graph: "FactGraph"):
        self.harvester = KnowledgeHarvester(knowledge_root)
        self.extractor = TripleExtractor()
        self.indexer = VectorIndexer(vector_adapter)
        self.fact_graph = fact_graph

    def integrate(self):
        """执行完整集成流程"""
        # 1. 收割知识文件
        articles = self.harvester.harvest()
        _log.info(f"收割了 {len(articles)} 篇知识文章")

        # 2. 提取三元组并存储到 FactGraph
        for article in articles:
            triples = self.extractor.extract(article)
            for subj, pred, obj in triples:
                self.fact_graph.add_triple(subj, pred, obj)

        # 3. 建立向量索引
        self.indexer.index_articles(articles)

        # 4. 更新时效性标记
        self._update_freshness(articles)

        return len(articles)

    def _update_freshness(self, articles: List[Dict[str, Any]]):
        """更新知识的时效性"""
        for article in articles:
            path = article["path"]
            last_modified = article["metadata"]["last_modified"]
            # 存储时效性信息到 FactGraph
            self.fact_graph.add_triple(
                path,
                "last_modified",
                last_modified
            )
```

### 4. 上下文注入

```python
# organs/D_KnowledgeIntegration/services/context_injector.py (扩展)

def inject_knowledge_context(
    self,
    query: str,
    top_k: int = 3
) -> str:
    """注入相关知识上下文

    Args:
        query: 用户查询
        top_k: 返回前 K 个相关知识

    Returns:
        格式化的知识上下文
    """
    # 搜索相关知识
    results = self.vector_indexer.search(query, top_k)

    # 构建上下文
    context_parts = []
    for result in results:
        path = result["path"]
        similarity = result["similarity"]
        metadata = result["metadata"]

        # 加载文章内容
        article = self.harvester.load_article(path)

        context_parts.append(f"""
## 来源: {path}
## 相关度: {similarity:.2f}
## 分类: {metadata['category']}

{article['frontmatter'].get('核心观点', '')}

### 关键内容
{self._extract_key_content(article['content'], query)}
""")

    return "\n---\n".join(context_parts)
```

## 实施步骤

### Phase 1: 基础集成 (1-2 天)

1. **创建 KnowledgeHarvester**
   - 实现 Markdown 文件解析
   - 提取 frontmatter 元数据
   - 生成文章元数据

2. **扩展 VectorSearchAdapter**
   - 添加批量索引方法
   - 实现语义搜索

3. **集成到现有服务**
   - 修改 `knowledge_query_service.py`
   - 添加知识文件查询接口

### Phase 2: 三元组提取 (2-3 天)

1. **创建 TripleExtractor**
   - 实现基础三元组提取
   - 支持分类关系、来源关系

2. **存储到 FactGraph**
   - 扩展 FactGraph schema
   - 批量导入三元组

### Phase 3: 上下文注入 (2-3 天)

1. **扩展 ContextInjector**
   - 实现知识上下文注入
   - 支持动态查询

2. **集成到 Agent Workers**
   - 修改 Worker 初始化流程
   - 自动注入相关知识

### Phase 4: 实时更新 (3-5 天)

1. **文件监控**
   - 使用 watchdog 监控 docs/docs/knowledge/ 目录
   - 自动触发重新索引

2. **增量更新**
   - 只处理变更的文件
   - 更新向量索引和三元组

## 配置文件

```yaml
# config/knowledge_integration.yaml

knowledge_root: "/Volumes/Work/Workspace/SharedBrain/knowledge"

harvester:
  ignore_patterns:
    - "00-meta/*"
    - "_*"
  file_extensions: [".md"]

vector_index:
  model: "text-embedding-3-small"  # 或使用本地模型
  batch_size: 32
  dimension: 1536

triple_extraction:
  enabled: true
  extractors:
    - category_relation
    - tag_relation
    - source_relation
    - concept_mention

context_injection:
  top_k: 3
  similarity_threshold: 0.3
  max_context_length: 5000

freshness:
  check_interval: 3600  # 1小时
  stale_threshold: 7  # 7天
```

## API 端点

```python
# organs/D_KnowledgeIntegration/api/knowledge_routes.py

from fastapi import APIRouter, Query

router = APIRouter(prefix="/knowledge", tags=["knowledge"])

@router.post("/reindex")
async def reindex_knowledge():
    """重新索引所有知识文件"""
    service = get_knowledge_integration_service()
    count = service.integrate()
    return {"indexed": count}

@router.get("/search")
async def search_knowledge(
    query: str,
    top_k: int = Query(default=5, le=10)
):
    """语义搜索知识"""
    service = get_knowledge_integration_service()
    results = service.vector_indexer.search(query, top_k)
    return {"query": query, "results": results}

@router.get("/context/{query}")
async def get_knowledge_context(query: str):
    """获取知识上下文"""
    injector = get_context_injector()
    context = injector.inject_knowledge_context(query)
    return {"query": query, "context": context}
```

## 测试计划

```python
# tests/integration/test_knowledge_integration.py

import pytest
from pathlib import Path

def test_harvester_loads_all_articles():
    """测试收割器加载所有文章"""
    harvester = KnowledgeHarvester(Path("docs/docs/knowledge/"))
    articles = harvester.harvest()
    assert len(articles) > 50  # 至少50篇文章
    assert all("content" in a for a in articles)

def test_triple_extractor():
    """测试三元组提取"""
    extractor = TripleExtractor()
    article = {
        "path": "02-skills/theory/test.md",
        "frontmatter": {"tags": ["skills", "test"]},
        "content": "**Skills** are important"
    }
    triples = extractor.extract(article)
    assert ("skills", "belongs_to", "02-skills") in triples

def test_vector_search():
    """测试向量搜索"""
    indexer = VectorIndexer(adapter)
    results = indexer.search("什么是 Skills 系统？", top_k=3)
    assert len(results) == 3
    assert all("similarity" in r for r in results)

def test_context_injection():
    """测试上下文注入"""
    injector = ContextInjector()
    context = injector.inject_knowledge_context("Agent 编排")
    assert "来源:" in context
    assert "相关度:" in context
```

## 数据流图

```
┌─────────────────────────────────────────────────────────────┐
│                    docs/docs/knowledge/ Directory                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│  │ 01-agent/    │  │ 02-skills/   │  │ 03-harness/  │  ...   │
│  │ (Markdown)   │  │ (Markdown)   │  │ (Markdown)   │        │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘        │
└─────────┼──────────────────┼──────────────────┼──────────────────┘
          │                  │                  │
          ▼                  ▼                  ▼
┌─────────────────────────────────────────────────────────────┐
│              KnowledgeHarvester (新增)                       │
│  - 解析 Markdown                                           │
│  - 提取 frontmatter                                         │
│  - 生成元数据                                              │
└────────────────────────────┬────────────────────────────────┘
                             │
          ┌──────────────────┼──────────────────┐
          ▼                  ▼                  ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│ TripleExtractor │  │ VectorIndexer   │  │FreshnessManager │
│  (提取三元组)    │  │  (建立向量索引)  │  │  (管理时效性)    │
└────────┬────────┘  └────────┬────────┘  └─────────────────┘
         │                   │
         ▼                   ▼
┌─────────────────────────────────────────────────┐
│              FactGraph (D-Memory)             │
│  - 存储三元组                                   │
│  - 存储向量嵌入                                │
│  - 存储时效性信息                               │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│         KnowledgeQueryService (查询)            │
│  - 语义搜索                                     │
│  - 三元组查询                                   │
│  - 主体查询                                     │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│         ContextInjector (注入)                  │
│  - 动态上下文注入                               │
│  - 相关知识推荐                                 │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│         Agent Workers (使用)                    │
│  - Claude Worker                                │
│  - Codex Worker                                 │
│  - Gemini Worker                                │
└─────────────────────────────────────────────────┘
```

## 优势分析

### 1. 结构化数据

- ✅ **分类清晰**: 12 个主题分类，易于导航
- ✅ **元数据完整**: 每个文件包含 frontmatter
- ✅ **命名统一**: 规范的文件命名

### 2. 易于集成

- ✅ **Markdown 格式**: 易于解析和处理
- ✅ **本地文件**: 无需外部 API 调用
- ✅ **版本控制**: Git 追踪所有变更

### 3. 实时更新

- ✅ **文件监控**: 可实时检测新增/修改
- ✅ **增量索引**: 只处理变更的文件
- ✅ **自动同步**: Git hooks 触发重新索引

### 4. 语义检索

- ✅ **向量索引**: 支持语义搜索
- ✅ **多模态**: 可扩展到图片、视频
- ✅ **相似度排序**: 返回最相关的知识

## 后续优化

1. **智能分类**: 使用 LLM 自动为文章分类
2. **知识图谱**: 构建完整的知识关系图谱
3. **问答系统**: 基于 RAG 构建知识问答
4. **多语言支持**: 支持中英文混合检索
5. **权限管理**: 敏感知识访问控制

---

**创建时间**: 2026-03-25
**状态**: 设计方案
**优先级**: P0 (核心功能)
