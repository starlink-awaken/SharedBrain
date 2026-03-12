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

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Unified Memory Api ≡ API
# 内涵 ≝ {Unified, Memory, Api}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, UnifiedMemoryApi)}
# 功能 ⊢ {Unified_Memory, Memory_Api, Api_Init}
# =============================================================================
# 🧠 Unified Memory API (M3-T4)
# 职责: 提供统一的跨记忆查询接口，并行查询 HoloMemory / FactGraph / NKS，
#       合并、去重、排序结果，向调用方隐藏底层记忆子系统差异。
import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from nucleus.Z_Microkernel.organs.async_utils import run_sync

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import (
            BaseMembrane,  # type: ignore[no-redef]
        )
    except ImportError:
        class BaseMembrane:  # type: ignore[no-redef]
            """Fallback stub when nucleus is not importable."""
            def __init__(self, metadata_path: str = "unknown", **kwargs) -> None:
                pass
            def validate_internal_state(self) -> bool:
                return True


_log = logging.getLogger(__name__)

__all__ = ["UnifiedMemoryAPI", "MemoryItem", "QueryResult"]

# Canonical set of supported memory subsystem identifiers.
MEMORY_TYPES: frozenset[str] = frozenset({"holo", "factgraph", "nks"})

# Maximum length for dedup keys — prevents unbounded memory growth when
# query results contain very large content strings.
_DEDUP_KEY_MAX_LEN: int = 120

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
        """Normalised key for deduplication.

        Truncates to :data:`_DEDUP_KEY_MAX_LEN` characters to prevent unbounded
        memory growth when content strings are very large (e.g. full documents).
        """
        return self.content.strip().lower()[:_DEDUP_KEY_MAX_LEN]


@dataclass
class QueryResult:
    items: list[MemoryItem]
    sources: list[str]
    total: int
    elapsed_ms: float


# ---------------------------------------------------------------------------
# Subsystem interface contract (documentation-only Protocol)
# ---------------------------------------------------------------------------


@runtime_checkable
class _SubsystemProtocol(Protocol):
    """Structural interface that every memory subsystem adapter must satisfy.

    This Protocol is used for documentation and optional ``isinstance`` checks
    only — :class:`UnifiedMemoryAPI` does **not** enforce it at runtime, which
    allows third-party subsystems that satisfy the duck-typed interface without
    explicitly subclassing this Protocol.

    Methods
    -------
    keyword_search(q: str, limit: int) -> list[dict]
        Search the subsystem for *q*, returning up to *limit* result dicts.
        Each dict should contain at least a ``"content"`` key (str) and
        optionally ``"score"`` (float, 0–1) and ``"metadata"`` (dict).

    query(q: str, limit: int) -> list[dict]
        Alternative entry-point used by fact-graph style subsystems.
        Same return contract as :meth:`keyword_search`.
    """

    def keyword_search(self, q: str, limit: int) -> list[dict]: ...  # noqa: E704
    def query(self, q: str, limit: int) -> list[dict]: ...  # noqa: E704


# ---------------------------------------------------------------------------
# UnifiedMemoryAPI
# ---------------------------------------------------------------------------


class UnifiedMemoryAPI(BaseMembrane):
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

    Subsystem Return Format
    -----------------------
    Each per-subsystem adapter normalises raw results into :class:`MemoryItem`
    objects.  The table below shows the raw dict keys expected from each
    subsystem **before** normalisation:

    ============  ================================  ==========  ===========
    Subsystem     Content key(s)                    Score key   Notes
    ============  ================================  ==========  ===========
    ``holo``      ``"content"`` → ``"title"``       ``"score"`` full dict stored in ``metadata``; default score **0.5**
    ``factgraph`` ``"content"`` → ``"fact"``         ``"score"`` full dict stored in ``metadata``; default score **0.5**
    ``nks``       ``str(path)`` (PathResult.paths)   ``"score"`` constructed dict; default score **0.6** for paths, **0.5** for scalar result
    ============  ================================  ==========  ===========

    When a key is absent the fallback key (``→``) is tried, then ``str(r)``
    is used as the last resort.  All scores are normalised to the ``[0, 1]``
    range by convention; values outside that range are accepted but may sort
    unexpectedly.
    """

    DEFAULT_LIMIT = 10

    def __init__(
        self,
        holo_memory=None,
        fact_graph=None,
        nks_query_engine=None,
    ):
        super().__init__(metadata_path="organs/D-Memory/organs/unified_memory_api.py")
        self._holo = holo_memory
        self._fact = fact_graph
        self._nks = nks_query_engine
        # Lazy-init MemorySifter (P-10-01: Think-and-Rank before inference).
        try:
            from organs.D_Memory.organs.services.memory_sifter import MemorySifter  # noqa: PLC0415
            self._sifter: MemorySifter | None = MemorySifter()
        except Exception:  # noqa: BLE001
            self._sifter = None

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

            **Fault-tolerance guarantee**: if *all* subsystems fail their
            individual queries, an empty :class:`QueryResult` is returned
            (``items=[]``) rather than raising an exception.  When only a
            *subset* of subsystems fail, the results from the successful
            subsystems are returned and the failed ones are logged and skipped.
            Callers can inspect :attr:`QueryResult.sources` to determine which
            subsystems contributed results.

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
        # Apply MemorySifter (Think-and-Rank) to compress context before returning.
        if self._sifter is not None and len(merged) > limit:
            try:
                from organs.D_Memory.organs.holo_memory import MNode  # noqa: PLC0415
                nodes = [
                    MNode(key=item.dedup_key(), value=item.content or "", importance=item.score or 0.0)
                    for item in merged
                ]
                sifted_nodes = await self._sifter.sift(q, nodes)
                sifted_keys = {n.key for n in sifted_nodes[:limit]}
                merged = [item for item in merged if item.dedup_key() in sifted_keys]
            except Exception as exc:  # noqa: BLE001
                _log.debug("MemorySifter unavailable (fail-open): %s", exc)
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
        timeout: float = 30.0,
    ) -> QueryResult:
        """Synchronous wrapper for :meth:`query`. Safe to call from any context.

        Delegates to :func:`nucleus.Z_Microkernel.organs.async_utils.run_sync`
        which handles nested-loop scenarios (e.g. Jupyter, FastAPI) without
        raising "cannot run a new event loop while another loop is running".

        Args:
            q:            Natural-language query string.
            memory_types: Optional subsystem filter (see :meth:`query`).
            limit:        Maximum items per subsystem before merging.
            timeout:      Maximum seconds to wait for the async query to
                          complete.  Defaults to ``30.0``.  Raises
                          :exc:`asyncio.TimeoutError` if the deadline is
                          exceeded before all subsystems respond.
        """
        return run_sync(asyncio.wait_for(self.query(q, memory_types, limit), timeout=timeout))

    def health_check(self) -> dict:
        """Return operational health metrics for this unified memory bus.

        Delegates to the underlying HoloMemory instance when available;
        otherwise returns a minimal status dict reflecting subsystem
        availability without raising.
        """
        status: dict = {
            "status": "healthy",
            "holo_available": self._holo is not None,
            "factgraph_available": self._fact is not None,
            "nks_available": self._nks is not None,
        }
        if self._holo is not None and hasattr(self._holo, "health_check"):
            try:
                holo_health = self._holo.health_check()
                status.update(holo_health)
            except Exception as exc:  # noqa: BLE001
                _log.warning("[UnifiedMemory] health_check: holo subsystem error: %s", exc)
                status["status"] = "degraded"
        return status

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
        except AttributeError:
            # FactGraph implementation does not expose a .query() method —
            # subsystem is unavailable; skip gracefully.
            _log.warning(
                "[UnifiedMemory] FactGraph subsystem missing .query() method — skipping"
            )
            return []
        except (TypeError, ValueError) as exc:
            # Gracefully degrade: return empty list on query failure.
            # fault-tolerance: all subsystems degrade independently — a bad
            # call signature or unexpected data shape must not take down the
            # whole query bus.
            _log.error("[UnifiedMemory] FactGraph query error: %s", exc)
            return []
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
            if not raw:
                _log.debug("[UnifiedMemory] NKS query returned empty result set for %r", q)
        except RuntimeError as exc:
            # Infrastructure/subsystem failure — unknown error level
            _log.error("[UnifiedMemory] NKS subsystem error: %s", exc)
            raw = []
        except (TypeError, ValueError) as exc:
            # Gracefully degrade: return empty result on bad data / unexpected
            # NKS API shape.
            # fault-tolerance: all subsystems degrade independently — failures
            # in one subsystem never affect results from the others.
            _log.error("[UnifiedMemory] NKS query unexpected error: %s", exc)
            raw = []
        except AttributeError as exc:
            # Subsystem completely unavailable (method does not exist)
            _log.warning("[UnifiedMemory] NKS subsystem unavailable (missing attribute): %s", exc)
            raw = []
        items = []
        for r in raw or []:
            items.append(MemoryItem(content=r["content"], source="nks", score=r.get("score", 0.5), metadata=r))
        return items

    # ── Agentic Memory Management ──────────────────────────────────────────────

    async def store(
        self,
        key: str,
        value: str,
        importance: float = 0.5,
        ttl: float = 3600.0,
        sacred: bool = False,
        tags: list[str] | None = None,
    ) -> None:
        """
        Store a memory fragment into the primary memory store (HoloMemory WM).
        """
        if self._holo is not None:
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(
                None,
                lambda: self._holo.write(
                    key=key,
                    value=value,
                    importance=importance,
                    ttl=ttl,
                    sacred=sacred,
                    tags=tags,
                ),
            )

    async def update(
        self,
        key: str,
        value: str,
        importance: float = 0.5,
        ttl: float = 3600.0,
        sacred: bool = False,
        tags: list[str] | None = None,
    ) -> None:
        """
        Update an existing memory fragment (currently same as store/upsert).
        """
        await self.store(key, value, importance, ttl, sacred, tags)

    async def forget(self, key: str) -> bool:
        """
        Explicitly forget a memory fragment by key.
        """
        if self._holo is not None:
            loop = asyncio.get_running_loop()
            return await loop.run_in_executor(None, self._holo.forget, key)
        return False

    async def consolidate(self, key: str) -> bool:
        """
        Manually trigger consolidation of a WM node to LTM.
        """
        if self._holo is not None:
            loop = asyncio.get_running_loop()
            return await loop.run_in_executor(None, self._holo.consolidate, key)
        return False

    async def consolidate_all(self) -> None:
        """
        Trigger consolidation of all eligible nodes in WM to LTM.
        """
        if self._holo is not None:
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(None, self._holo.consolidate_to_ltm)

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
