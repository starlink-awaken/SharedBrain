from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L0-L2
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for nucleus/Z-Microkernel/shared/thread_utils.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Thread Utils ≡ Module
# 内涵 ≝ {Thread, Utils}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ThreadUtils)}
# 功能 ⊢ {Thread_Utils, Init_Thread, Validate_Utils}
# =============================================================================


"""
Thread safety utilities - Mixins for thread-safe operations.
"""
import asyncio
import threading
from typing import Any


class ThreadSafeMixin:
    """Mixin class providing common thread-safe operations."""

    def __init__(self: Any, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._lock = threading.RLock()

    @property
    def lock(self) -> threading.RLock:
        return self._lock


class AsyncSafeMixin:
    """Mixin class providing common async thread-safe operations."""

    def __init__(self: Any, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._async_lock: asyncio.Lock | None = None

    @property
    async def async_lock(self) -> asyncio.Lock:
        """Lazy initialization of async lock."""
        if self._async_lock is None:
            self._async_lock = asyncio.Lock()
        return self._async_lock


class ReadWriteLock:
    """Read-Write lock implementation."""

    def __init__(self) -> None:
        self._read_ready = threading.Condition(threading.Lock())
        self._readers = 0

    def acquire_read(self) -> None:
        with self._read_ready:
            self._readers += 1

    def release_read(self) -> None:
        with self._read_ready:
            self._readers -= 1
            if self._readers == 0:
                self._read_ready.notify_all()

    def acquire_write(self) -> None:
        self._read_ready.acquire()
        while self._readers > 0:
            self._read_ready.wait()
        self._read_ready.release()

    def release_write(self) -> None:
        pass  # No-op for single writer
