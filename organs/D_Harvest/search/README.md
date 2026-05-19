---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# BM25 智能搜索模块

D-Harvest 的 BM25 全文搜索实现，支持中英文混合分词。

## 特性

- **BM25 算法**: 基于概率检索框架的相关性评分
- **中英文分词**: 支持中文单字/词组分割和英文单词分割
- **索引缓存**: 自动持久化索引到磁盘
- **增量更新**: 支持动态添加文档
- **后备模式**: 索引未构建时自动回退到 LIKE 查询

## 快速开始

### 1. 直接使用 BM25 搜索器

```python
from organs.D_Harvest.storage.knowledge_store import KnowledgeStore
from organs.D_Harvest.search.bm25_searcher import BM25Searcher

# 初始化
store = KnowledgeStore()
searcher = BM25Searcher()

# 构建索引
await searcher.build_index(store, min_quality=0.5)

# 搜索
results = await searcher.search("深度学习", top_k=10)
for r in results:
    print(f"{r.title}: {r.bm25_score:.4f}")
```

### 2. 通过 KnowledgeStore 使用

```python
from organs.D_Harvest.storage.knowledge_store import KnowledgeStore

store = KnowledgeStore()

# 启用 BM25 搜索
results = await store.search_knowledge(
    query="神经网络",
    limit=10,
    use_bm25=True
)

# 每个结果包含 bm25_score 和 matched_terms
for r in results:
    print(f"{r['title']}: BM25={r['bm25_score']:.4f}")
```

### 3. CognitiveProvider 自动使用 BM25

```python
from organs.D_Harvest.integration.cognitive_provider import (
    CognitiveLoopKnowledgeProvider
)

provider = CognitiveLoopKnowledgeProvider()

# 自动使用 BM25 进行搜索
context = await provider.query_for_thinking(
    context={"topic": "人工智能"},
    max_results=5
)
```

## 分词器

```python
from organs.D_Harvest.search.bm25_searcher import Tokenizer

tokenizer = Tokenizer()

# 中文分词
tokens = tokenizer.tokenize("深度学习是机器学习的子集")
# 结果: ['深度学习', '深', '度', '学', '习', ...]

# 英文分词
tokens = tokenizer.tokenize("Deep Learning")
# 结果: ['deep', 'learning', 'lea', 'lear']
```

## 配置参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `K1` | 1.5 | 词频饱和参数 |
| `B` | 0.75 | 长度归一化参数 |
| `EPSILON` | 0.25 | IDF 平滑参数 |

## 文件结构

```
organs/D_Harvest/search/
├── __init__.py          # 模块入口
├── bm25_searcher.py     # BM25 实现
└── README.md            # 本文档
```

## 缓存位置

索引缓存默认存储在 `.omc/cache/bm25/bm25_index.pkl`
