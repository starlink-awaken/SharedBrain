"""
---
Type: Plugin
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Execution
Summary: 'Cache plugin — simple in-memory key-value store with optional TTL'
Tags: [plugin, example, cache, storage]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

import os
import sys
import time
from typing import Any

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from organs.D_Execution.organs.plugin_base import BosPlugin


class CachePlugin(BosPlugin):
    """In-memory key-value cache with optional TTL support."""

    plugin_id = "cache"
    plugin_version = "0.0.1"
    plugin_tags = ["storage", "example", "cache"]
    plugin_author = "Forge"
    plugin_description = "Simple in-memory KV cache with optional TTL."

    def _on_activate(self) -> None:
        self._store: dict[str, tuple[Any, float | None]] = {}  # key -> (value, expires_at)
        self._default_ttl: float | None = self._config.get("default_ttl")

    def set(self, key: str, value: Any, ttl: float | None = None) -> None:
        effective_ttl = ttl if ttl is not None else self._default_ttl
        expires_at = time.time() + effective_ttl if effective_ttl is not None else None
        self._store[key] = (value, expires_at)

    def get(self, key: str, default: Any = None) -> Any:
        if key not in self._store:
            return default
        value, expires_at = self._store[key]
        if expires_at is not None and time.time() > expires_at:
            del self._store[key]
            return default
        return value

    def delete(self, key: str) -> bool:
        return self._store.pop(key, None) is not None

    def clear(self) -> int:
        count = len(self._store)
        self._store.clear()
        return count

    def size(self) -> int:
        return len(self._store)

    def health_check(self) -> dict:
        base = super().health_check()
        if self.is_active:
            base["entries"] = len(self._store)
        return base
