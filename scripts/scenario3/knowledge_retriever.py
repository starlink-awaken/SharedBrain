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
# Knowledge Retriever ≡ Module
# 内涵 ≝ {Knowledge, Retriever}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, KnowledgeRetriever)}
# 功能 ⊢ {Knowledge_Retriever, Init_Knowledge, Validate_Retriever}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario3.knowledge_retriever`."""

from workflows.scenario3.knowledge_retriever import (
    format_ranked_results,
    format_retrieval,
    main,
    query_factgraph,
    ranked_query,
    retrieve,
    scan_raw_sources,
)

__all__ = [
    "format_ranked_results",
    "format_retrieval",
    "main",
    "query_factgraph",
    "ranked_query",
    "retrieve",
    "scan_raw_sources",
]


if __name__ == "__main__":
    main()
