"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: D-Memory/rules/unified_memory.md
Layer: L3
Summary: 'UnifiedMemoryAPI — parallel multi-memory query bus (holo + factgraph + nks).'
---
"""
# 🧠 Unified Memory API (M3-T4)
# 职责: 提供统一的跨记忆查询接口，并行查询 HoloMemory / FactGraph / NKS，
#       合并、去重、排序结果，向调用方隐藏底层记忆子系统差异。

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass
class MemoryItem:
    """Single memory result from any subsystem."""
    content: str
    source: str        # "holo" | "factgraph" | "nks"
    score: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)

    def dedup_key(self) -> str:
        """Normalised key for deduplication."""
        return self.content.strip().lower()[:120]


@dataclass
class QueryResult:
    items: list[MemoryItem]
    sources: list[str]
    total: int
    elapsed_ms: float


# ---------------------------------------------------------------------------
# UnifiedMemoryAPI
# ---------------------------------------------------------------------------


class UnifiedMemoryAPI:
    """
    Parallel query across multiple memory subsystems.

    Usage::

        api = UnifiedMemoryAPI(
            holo_memory=holo,
            fact_graph=fact,
            nks_query_engine=nks,
        )
        result = await api.query("What is the B-OS architecture?")

    All subsystem arguments are optional — missing systems are silently skipped.
    """

    DEFAULT_LIMIT = 10

    def __init__(
        self,
        holo_memory=None,
        fact_graph=None,
        nks_query_engine=None,
    ):
        self._holo = holo_memory
        self._fact = fact_graph
        self._nks = nks_query_engine

    async def query(
        self,
        q: str,
        memory_types: list[str] | None = None,
        limit: int = DEFAULT_LIMIT,
    ) -> QueryResult:
        """
        Parallel query across all configured memory subsystems.

        Args:
            q:            Natural-language query string.
            memory_types: Optional filter list (subsets of {"holo", "factgraph", "nks"}).
                          None = query all available.
            limit:        Maximum items per subsystem before merging.

        Returns:
            QueryResult with merged, deduplicated, score-sorted items.
        """
        active = set(memory_types) if memory_types else {"holo", "factgraph", "nks"}
        t0 = time.monotonic()

        tasks: dict[str, asyncio.Task] = {}
        if "holo" in active and self._holo is not None:
            tasks["holo"] = asyncio.create_task(self._query_holo(q, limit))
        if "factgraph" in active and self._fact is not None:
            tasks["factgraph"] = asyncio.create_task(self._query_factgraph(q, limit))
        if "nks" in active and self._nks is not None:
            tasks["nks"] = asyncio.create_task(self._query_nks(q, limit))

        results: list[MemoryItem] = []
        sources_hit: list[str] = []

        if tasks:
            gathered = await asyncio.gather(*tasks.values(), return_exceptions=True)
            for source, outcome in zip(tasks.keys(), gathered, strict=False):
                if isinstance(outcome, Exception):
                    _log.warning("Memory subsystem %s failed: %s", source, outcome)
                    continue
                results.extend(outcome)
                if outcome:
                    sources_hit.append(source)

        merged = self._merge(results, limit * 3)
        elapsed_ms = (time.monotonic() - t0) * 1000
        return QueryResult(
            items=merged,
            sources=sources_hit,
            total=len(merged),
            elapsed_ms=elapsed_ms,
        )

    def query_sync(
        self,
        q: str,
        memory_types: list[str] | None = None,
        limit: int = DEFAULT_LIMIT,
    ) -> QueryResult:
        """Synchronous convenience wrapper."""
        return asyncio.run(self.query(q, memory_types, limit))

    # ── Per-subsystem adapters ────────────────────────────────────────────────

    async def _query_holo(self, q: str, limit: int) -> list[MemoryItem]:
        loop = asyncio.get_event_loop()
        raw = await loop.run_in_executor(
            None, self._holo.keyword_search, q, limit
        )
        items = []
        for r in raw or []:
            content = r.get("content") or r.get("title") or str(r)
            items.append(MemoryItem(content=content, source="holo", score=r.get("score", 0.5), metadata=r))
        return items

    async def _query_factgraph(self, q: str, limit: int) -> list[MemoryItem]:
        loop = asyncio.get_event_loop()
        try:
            raw = await loop.run_in_executor(None, self._fact.query, q, limit)
        except TypeError:
            # Some FactGraph.query() signatures differ
            raw = await loop.run_in_executor(None, self._fact.query, q)
        items = []
        for r in raw or []:
            content = r.get("content") or r.get("fact") or str(r)
            items.append(MemoryItem(content=content, source="factgraph", score=r.get("score", 0.5), metadata=r))
        return items

    async def _query_nks(self, q: str, limit: int) -> list[MemoryItem]:
        loop = asyncio.get_event_loop()
        try:
            # GraphQueryEngine.find_paths returns PathResult objects
            path_result = await loop.run_in_executor(None, self._nks.find_paths, q)
            if hasattr(path_result, "paths"):
                raw = [{"content": str(p), "score": 0.6} for p in (path_result.paths or [])[:limit]]
            else:
                raw = [{"content": str(path_result), "score": 0.5}]
        except (TypeError, ValueError, AttributeError, RuntimeError) as exc:
            _log.debug("NKS query fallback: %s", exc)
            raw = []
        items = []
        for r in raw or []:
            items.append(MemoryItem(content=r["content"], source="nks", score=r.get("score", 0.5), metadata=r))
        return items

    # ── Merge / dedup / sort ──────────────────────────────────────────────────

    @staticmethod
    def _merge(items: list[MemoryItem], cap: int) -> list[MemoryItem]:
        """Deduplicate by content key, then sort by score descending."""
        seen: dict[str, MemoryItem] = {}
        for item in items:
            key = item.dedup_key()
            if key not in seen or item.score > seen[key].score:
                seen[key] = item
        return sorted(seen.values(), key=lambda x: x.score, reverse=True)[:cap]
