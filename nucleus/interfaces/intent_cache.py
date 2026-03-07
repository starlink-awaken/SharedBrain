from __future__ import annotations

"""
---
Type: interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer-WS-F'
Layer: nucleus/interfaces
Constraint: '[!!] INTENT_CACHE_THREAD_SAFETY'
Summary: 'Thread-safe LRU cache with TTL=1h for intent classification results.'
Authority: nucleus/Z-Microkernel/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# IntentCache ≡ Module
# 内涵 ≝ {Cache, LRU, TTL, ThreadSafe}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, IntentCache)}
# 功能 ⊢ {Get_Intent, Put_Intent, Invalidate, Stats}
# =============================================================================

import hashlib
import logging
import re
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)


@dataclass
class CacheEntry:
    """A single cached intent classification result."""

    result: Any
    created_at: float = field(default_factory=time.monotonic)
    hits: int = 0


class IntentCache:
    """Thread-safe LRU cache with TTL for intent classification results.

    Keys are normalised and hashed to guard against whitespace/case variance.
    Eviction follows strict LRU ordering; expired entries are evicted lazily
    on access as well as eagerly during ``put`` when the cache is full.
    """

    def __init__(
        self,
        max_size: int = 1000,
        ttl_seconds: float = 3600.0,
    ) -> None:
        if max_size < 1:
            raise ValueError("max_size must be >= 1")
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be > 0")

        self._max_size = max_size
        self._ttl = ttl_seconds
        self._store: OrderedDict[str, CacheEntry] = OrderedDict()
        self._lock = threading.Lock()

        # Counters
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get(self, key: str) -> Any | None:
        """Return cached result for *key*, or ``None`` on miss / expiry."""
        cache_key = self._make_key(key)
        with self._lock:
            entry = self._store.get(cache_key)
            if entry is None:
                self._misses += 1
                return None
            if self._is_expired(entry):
                # Lazy eviction of stale entry
                del self._store[cache_key]
                self._evictions += 1
                self._misses += 1
                return None
            # Move to end (most recently used)
            self._store.move_to_end(cache_key)
            entry.hits += 1
            self._hits += 1
            return entry.result

    def put(self, key: str, value: Any) -> None:
        """Store *value* under *key*.

        If the cache is at capacity the least-recently-used entry is evicted
        first.  Already-expired entries are also pruned to make room.
        """
        cache_key = self._make_key(key)
        with self._lock:
            # If updating an existing key, remove it first so insertion
            # order reflects the latest access.
            if cache_key in self._store:
                del self._store[cache_key]

            # Evict expired entries before checking capacity
            self._evict_expired_locked()

            # Evict LRU if still at capacity
            while len(self._store) >= self._max_size:
                self._store.popitem(last=False)
                self._evictions += 1

            self._store[cache_key] = CacheEntry(result=value)

    def invalidate(self, key: str) -> None:
        """Remove a specific key from the cache (no-op if absent)."""
        cache_key = self._make_key(key)
        with self._lock:
            self._store.pop(cache_key, None)

    def stats(self) -> dict[str, int]:
        """Return cache statistics: hits, misses, evictions, size."""
        with self._lock:
            return {
                "hits": self._hits,
                "misses": self._misses,
                "evictions": self._evictions,
                "size": len(self._store),
            }

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _make_key(text: str) -> str:
        """Normalise *text* and return a stable hex digest.

        Normalisation: lowercase, collapse whitespace, strip punctuation
        variants that don't change semantic intent.
        """
        normalised = re.sub(r"\s+", " ", text.strip().lower())
        return hashlib.sha256(normalised.encode("utf-8")).hexdigest()

    def _is_expired(self, entry: CacheEntry) -> bool:
        return (time.monotonic() - entry.created_at) >= self._ttl

    def _evict_expired_locked(self) -> None:
        """Remove all expired entries.  Must be called with ``_lock`` held."""
        expired_keys = [k for k, v in self._store.items() if self._is_expired(v)]
        for k in expired_keys:
            del self._store[k]
            self._evictions += 1

    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        with self._lock:
            return len(self._store)

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"IntentCache(max_size={self._max_size}, ttl={self._ttl}s, "
            f"size={len(self)})"
        )
