"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import logging
from collections import OrderedDict
from threading import RLock

from .role_profile import RoleProfile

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


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory_Organ ≡ Memory_System
# 内涵 ≝ {Store, Retrieve, Index, Compact}
# 外延 ≝ {m | m ∈ D-Memory ∧ persists(m, Knowledge)}
# 功能 ⊢ {StoreMemories, RetrieveMemories, MaintainIndex}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# 💾 角色缓存 (Role Cache)
# 目的: 实现角色配置文件的 LRU 缓存，提高访问性能

_log = logging.getLogger(__name__)


class RoleCache(BaseMembrane):
    """
    LRU Cache for Role Profiles.
    """

    def __init__(self, max_size: int = 100):
        super().__init__(metadata_path="organs/D-Memory/organs/role_cache.py")
        self.max_size = max_size
        self._cache: OrderedDict[str, RoleProfile] = OrderedDict()
        self._lock = RLock()
        self._hits = 0
        self._misses = 0

    def get(self, role_id: str) -> RoleProfile | None:
        """
        Get a role profile from cache.
        Updates LRU order.
        """
        with self._lock:
            if role_id in self._cache:
                self._cache.move_to_end(role_id)
                self._hits += 1
                return self._cache[role_id]
            else:
                self._misses += 1
                return None

    def put(self, role_id: str, profile: RoleProfile):
        """
        Add a role profile to cache.
        Evicts least recently used item if full.
        """
        with self._lock:
            if role_id in self._cache:
                self._cache.move_to_end(role_id)
            else:
                if len(self._cache) >= self.max_size:
                    self._cache.popitem(last=False)

            self._cache[role_id] = profile

    def invalidate(self, role_id: str):
        """
        Remove a role profile from cache.
        """
        with self._lock:
            if role_id in self._cache:
                del self._cache[role_id]

    def clear(self):
        """
        Clear the entire cache.
        """
        with self._lock:
            self._cache.clear()
            self._hits = 0
            self._misses = 0

    def get_stats(self) -> dict:
        """
        Get cache statistics.
        """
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

    def validate_internal_state(self) -> bool:
        """Verify the cache is in a consistent state."""
        with self._lock:
            return len(self._cache) <= self.max_size
