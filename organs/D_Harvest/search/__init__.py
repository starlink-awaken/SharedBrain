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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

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
