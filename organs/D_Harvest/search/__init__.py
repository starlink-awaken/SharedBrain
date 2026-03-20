# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---
from __future__ import annotations

"""
D-Harvest 智能搜索模块

提供 BM25 全文搜索能力，支持中文和英文分词，
为 CognitiveLoopKnowledgeProvider 提供高质量的知识检索。

特性：
- BM25 相关性评分
- 中英双语分词
- 索引缓存机制
- 增量更新支持
"""

from .bm25_searcher import BM25Searcher, SearchResult

__all__ = ["BM25Searcher", "SearchResult"]
