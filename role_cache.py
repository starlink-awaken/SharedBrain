"""
role_cache — lightweight LRU cache for role profiles.

Provides RoleCache used by organs.D-Memory.organs.role_manager.
Simple in-memory LRU implementation with no external dependencies.
"""
from __future__ import annotations

from collections import OrderedDict
from threading import RLock
from typing import Any


class RoleCache:
    """Thread-safe LRU cache for role profile objects."""

    def __init__(self, max_size: int = 100) -> None:
        self._max_size = max(1, max_size)
        self._cache: OrderedDict[str, Any] = OrderedDict()
        self._lock = RLock()

    # ------------------------------------------------------------------
    # Core operations
    # ------------------------------------------------------------------

    def get(self, key: str) -> Any | None:
        with self._lock:
            if key not in self._cache:
                return None
            self._cache.move_to_end(key)
            return self._cache[key]

    def set(self, key: str, value: Any) -> None:
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
            self._cache[key] = value
            if len(self._cache) > self._max_size:
                self._cache.popitem(last=False)

    def delete(self, key: str) -> bool:
        with self._lock:
            if key in self._cache:
                del self._cache[key]
                return True
            return False

    def clear(self) -> None:
        with self._lock:
            self._cache.clear()

    def __contains__(self, key: str) -> bool:
        with self._lock:
            return key in self._cache

    def __len__(self) -> int:
        with self._lock:
            return len(self._cache)

    def stats(self) -> dict:
        with self._lock:
            return {"size": len(self._cache), "max_size": self._max_size}
