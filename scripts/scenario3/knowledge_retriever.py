# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario3.knowledge_retriever`."""
from __future__ import annotations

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
