from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Shared_Utility ≡ Cache_System
# 内涵 ≝ {LRU, Eviction, Statistics}
# 外延 ≝ {c | c ∈ Z-Microkernel ∧ provides(c, Caching)}
# 功能 ⊢ {CacheGet, CachePut, CacheEvict}
# =============================================================================

"""
---
Type: Utility
Status: ACTIVE
Version: 1.0.0
Owner: '@System'
Layer: L0
Constraint: "[!!] SHARED_UTILITY"
Summary: 'LRU Cache implementation for route resolution'
Tags:
- cache
- lru
- performance
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""

from collections import OrderedDict
from collections.abc import Callable
from threading import RLock
from typing import Any


class LRUCache:
    """LRU Cache for route resolution results."""

    def __init__(self, max_size: int = 128):
        self.max_size = max_size
        self._cache: OrderedDict[str, Callable] = OrderedDict()
        self._lock = RLock()
        self._hits = 0
        self._misses = 0

    def get(self, key: str) -> Callable | None:
        """Get a cached route handler."""
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
                self._hits += 1
                return self._cache[key]
            else:
                self._misses += 1
                return None

    def put(self, key: str, value: Callable) -> None:
        """Put a route handler in cache."""
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
            else:
                if len(self._cache) >= self.max_size:
                    self._cache.popitem(last=False)

            self._cache[key] = value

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

    def get_stats(self) -> dict[str, Any]:
        """Get cache statistics."""
        with self._lock:
            total = self._hits + self._misses
            hit_rate = self._hits / total if total > 0 else 0.0

            return {
                "size": len(self._cache),
                "max_size": self.max_size,
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate": hit_rate,
            }
