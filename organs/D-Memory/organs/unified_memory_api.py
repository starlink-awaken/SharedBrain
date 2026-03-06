"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: AGENTS.md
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

from nucleus.Z_Microkernel.organs.async_utils import run_sync

_log = logging.getLogger(__name__)

__all__ = ["UnifiedMemoryAPI", "MemoryItem", "QueryResult"]

# Canonical set of supported memory subsystem identifiers.
MEMORY_TYPES: frozenset[str] = frozenset({"holo", "factgraph", "nks"})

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
            memory_types: Optional filter list (subsets of ``MEMORY_TYPES``).
                          ``None`` = query all available subsystems.
            limit:        Maximum items per subsystem before merging.

        Returns:
            :class:`QueryResult` with merged, deduplicated, score-sorted items.

        Raises:
            ValueError: If *q* is empty or contains only whitespace.

        Example::

            result = await api.query("what is consciousness", limit=5, memory_types=["holo"])
            for item in result.items:
                print(item.content)
        """
        if not q or not q.strip():
            raise ValueError("query must be a non-empty string")

        active = set(memory_types) if memory_types else set(MEMORY_TYPES)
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
        """Synchronous wrapper for :meth:`query`. Safe to call from any context.

        Delegates to :func:`nucleus.Z_Microkernel.organs.async_utils.run_sync`
        which handles nested-loop scenarios (e.g. Jupyter, FastAPI) without
        raising "cannot run a new event loop while another loop is running".
        """
        return run_sync(self.query(q, memory_types, limit))

    # ── Per-subsystem adapters ────────────────────────────────────────────────

    async def _query_holo(self, q: str, limit: int) -> list[MemoryItem]:
        loop = asyncio.get_running_loop()
        raw = await loop.run_in_executor(
            None, self._holo.keyword_search, q, limit
        )
        items = []
        for r in raw or []:
            content = r.get("content") or r.get("title") or str(r)
            items.append(MemoryItem(content=content, source="holo", score=r.get("score", 0.5), metadata=r))
        return items

    async def _query_factgraph(self, q: str, limit: int) -> list[MemoryItem]:
        loop = asyncio.get_running_loop()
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
        loop = asyncio.get_running_loop()
        try:
            # GraphQueryEngine.find_paths returns PathResult objects
            path_result = await loop.run_in_executor(None, self._nks.find_paths, q)
            if hasattr(path_result, "paths"):
                raw = [{"content": str(p), "score": 0.6} for p in (path_result.paths or [])[:limit]]
            else:
                raw = [{"content": str(path_result), "score": 0.5}]
        except RuntimeError as exc:
            # Infrastructure/subsystem failure — log at error level
            _log.error("[UnifiedMemory] NKS subsystem error: %s", exc)
            raw = []
        except (TypeError, ValueError) as exc:
            # Bad data or unexpected NKS API shape — log at warning level
            _log.warning("[UnifiedMemory] NKS query data error: %s", exc)
            raw = []
        except AttributeError as exc:
            _log.debug("NKS query fallback (missing attribute): %s", exc)
            raw = []
        items = []
        for r in raw or []:
            items.append(MemoryItem(content=r["content"], source="nks", score=r.get("score", 0.5), metadata=r))
        return items

    # ── Merge / dedup / sort ──────────────────────────────────────────────────

    @staticmethod
    def _merge(items: list[MemoryItem], cap: int) -> list[MemoryItem]:
        """Deduplicate by content key, then sort by score descending.

        Deduplication algorithm:
          1. Each item is keyed by :meth:`MemoryItem.dedup_key` — a normalised,
             lowercased, 120-char prefix of the content string.
          2. When two items share the same key the one with the *higher* score
             wins, ensuring cross-subsystem duplicates always surface the most
             confident hit.
          3. After deduplication the surviving items are sorted by ``score``
             descending and truncated to *cap* entries.
        """
        seen: dict[str, MemoryItem] = {}
        for item in items:
            key = item.dedup_key()
            # Keep the higher-scoring item when duplicates collide.
            if key not in seen or item.score > seen[key].score:
                seen[key] = item
        return sorted(seen.values(), key=lambda x: x.score or 0.0, reverse=True)[:cap]
