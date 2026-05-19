from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Shared_Utility ≡ Cache_System
# 内涵 ≝ {LRU, TTL, Eviction, Statistics}
# 外延 ≝ {c | c ∈ Z-Microkernel ∧ provides(c, Caching)}
# 功能 ⊢ {CacheGet, CachePut, CacheEvict, TTLExpiry}
# =============================================================================

"""
---
Type: Utility
Status: ACTIVE
Version: 2.0.0
Owner: '@System'
Layer: L0
Constraint: "[!!] SHARED_UTILITY"
Summary: 'TTL-enabled LRU Cache for high-performance route resolution'
Tags:
- cache
- lru
- ttl
- performance
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---

Performance Features:
- TTL-based cache invalidation (default: 600s)
- Thread-safe LRU eviction
- Pre-warming support for common routes
"""

import time
from collections import OrderedDict
from collections.abc import Callable
from threading import RLock
from typing import Any


class LRUCache:
    """TTL-enabled LRU Cache for route resolution results."""

    def __init__(self, max_size: int = 128, ttl: float = 600.0):
        """
        Initialize TTL-enabled LRU cache.

        Args:
            max_size: Maximum number of cached entries
            ttl: Time-to-live for cache entries in seconds (default: 600s)
        """
        self.max_size = max_size
        self.ttl = ttl
        self._cache: OrderedDict[str, tuple[Callable, float]] = (
            OrderedDict()
        )  # key -> (handler, expiry_time)
        self._lock = RLock()
        self._hits = 0
        self._misses = 0
        self._evictions = 0
        self._ttl_expiries = 0

    def get(self, key: str) -> Callable | None:
        """
        Get a cached route handler with TTL check.

        Returns None if entry expired or not found.
        """
        with self._lock:
            entry = self._cache.get(key)
            if entry is not None:
                handler, expiry_time = entry
                current_time = time.time()

                # Check TTL expiry
                if current_time > expiry_time:
                    del self._cache[key]
                    self._ttl_expiries += 1
                    self._misses += 1
                    return None

                # Cache hit - move to end (most recently used)
                self._cache.move_to_end(key)
                self._hits += 1
                return handler
            else:
                self._misses += 1
                return None

    def put(self, key: str, value: Callable) -> None:
        """Put a route handler in cache with TTL."""
        with self._lock:
            current_time = time.time()
            expiry_time = current_time + self.ttl

            if key in self._cache:
                self._cache.move_to_end(key)
            else:
                if len(self._cache) >= self.max_size:
                    self._cache.popitem(last=False)
                    self._evictions += 1

            self._cache[key] = (value, expiry_time)

    def invalidate(self, key: str) -> None:
        """Remove a route handler from cache."""
        with self._lock:
            if key in self._cache:
                del self._cache[key]

    def clear(self) -> None:
        """Clear the entire cache."""
        with self._lock:
            self._cache.clear()
            self._hits = 0
            self._misses = 0
            self._evictions = 0
            self._ttl_expiries = 0

    def get_stats(self) -> dict[str, Any]:
        """Get cache statistics including TTL metrics."""
        with self._lock:
            total = self._hits + self._misses
            hit_rate = self._hits / total if total > 0 else 0.0

            return {
                "size": len(self._cache),
                "max_size": self.max_size,
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate": hit_rate,
                "evictions": self._evictions,
                "ttl_expiries": self._ttl_expiries,
                "ttl_seconds": self.ttl,
            }

    def pre_warm(self, entries: dict[str, Callable]) -> None:
        """
        Pre-warm cache with common route entries.

        Args:
            entries: Dictionary of URI -> handler mappings
        """
        with self._lock:
            current_time = time.time()
            expiry_time = current_time + self.ttl

            for key, handler in entries.items():
                if key not in self._cache:
                    if len(self._cache) >= self.max_size:
                        self._cache.popitem(last=False)
                        self._evictions += 1
                    self._cache[key] = (handler, expiry_time)
