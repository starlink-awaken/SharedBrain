"""
Thread safety utilities - Mixins for thread-safe operations.
"""
import asyncio
import threading
from contextlib import contextmanager
from typing import Any


class ThreadSafeMixin:
    """Mixin class providing common thread-safe operations."""

    def __init__(self: Any, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._lock = threading.RLock()

    @property
    def lock(self) -> threading.RLock:
        return self._lock

    @contextmanager
    def synchronized(self: Any) -> None:
        """Context manager for synchronized access."""
        with self._lock:
            yield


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

    @contextmanager
    async def async_synchronized(self: Any) -> None:
        """Async context manager for synchronized access."""
        async with await self.async_lock:
            yield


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

    @contextmanager
    def read_lock(self) -> None:
        self.acquire_read()
        try:
            yield
        finally:
            self.release_read()

    @contextmanager
    def write_lock(self) -> None:
        self.acquire_write()
        try:
            yield
        finally:
            self.release_write()
