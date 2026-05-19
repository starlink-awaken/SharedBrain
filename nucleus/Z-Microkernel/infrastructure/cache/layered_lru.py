"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Summary: Layered LRU Cache with memory bounds protection.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Layered Lru ≡ Module
# 内涵 ≝ {Layered, Lru}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LayeredLru)}
# 功能 ⊢ {Layered_Lru, Init_Layered, Validate_Lru}
# =============================================================================


import collections
import logging
import threading
import time
from typing import Any

import psutil

_log = logging.getLogger(__name__)


class LayeredLRUCache:
    """
    [RFC-030] 具备内存熔断保护的分层 LRU 缓存。
    用于存放高频跨域联想模式。
    """

    def __init__(self, max_items: int = 10000, mem_limit_mb: float = 512.0):
        self.max_items = max_items
        self.mem_limit_mb = mem_limit_mb
        self._cache: collections.OrderedDict[str, tuple[float, Any]] = collections.OrderedDict()
        self._lock = threading.RLock()
        self.hits = 0
        self.misses = 0

    def get(self, key: str) -> Any | None:
        with self._lock:
            if key in self._cache:
                # 刷新 LRU
                item = self._cache.pop(key)
                self._cache[key] = item
                self.hits += 1
                return item[1]
            self.misses += 1
            return None

    def put(self, key: str, value: Any, ttl: float = 3600.0) -> None:
        with self._lock:
            # 内存保护熔断
            mem_usage = psutil.Process().memory_info().rss / 1024 / 1024
            if mem_usage > self.mem_limit_mb:
                _log.warning(
                    f"⚠️ [LRUCache] Memory limit exceeded ({mem_usage:.1f}MB > {self.mem_limit_mb}MB). Forcing eviction."
                )
                self._force_evict(fraction=0.3)

            if key in self._cache:
                self._cache.pop(key)
            elif len(self._cache) >= self.max_items:
                # 移除最久未使用
                self._cache.popitem(last=False)

            self._cache[key] = (time.time() + ttl, value)

    def _force_evict(self, fraction: float = 0.3):
        """强制清理一定比例的缓存以释放内存。"""
        evict_count = int(len(self._cache) * fraction)
        for _ in range(max(1, evict_count)):
            if self._cache:
                self._cache.popitem(last=False)

    def stats(self) -> dict:
        with self._lock:
            return {
                "size": len(self._cache),
                "hits": self.hits,
                "misses": self.misses,
                "hit_rate": self.hits / max(1, self.hits + self.misses),
            }
