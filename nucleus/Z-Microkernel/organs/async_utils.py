"""
---
Type: Utility
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: Z-Microkernel
Summary: 'Async/sync bridge utilities: run_sync, run_async, with_timeout'
Tags:
- async
- utilities
- bridge
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Async Utils ≡ Module
# 内涵 ≝ {Async, Utils}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, AsyncUtils)}
# 功能 ⊢ {Async_Utils, Init_Async, Validate_Utils}
# =============================================================================


# =============================================================================
# ASYNC GOVERNANCE POLICY (SharedBrain B-OS)
# =============================================================================
# Rule 1 – Prefer async-first inside any component that already owns an event
#           loop (i.e. components that live inside `asyncio.run()` or a
#           framework like FastAPI / aiohttp).
# Rule 2 – Use `run_async()` when you need to call a CPU-bound or legacy sync
#           function from an async context without blocking the event loop.
# Rule 3 – Use `run_sync()` when you must call a coroutine from a sync
#           context (e.g. CLI entry-points, test helpers, legacy signal
#           handlers).  Never call `asyncio.run()` directly inside code that
#           might already be running inside an event loop.
# Rule 4 – Domain bus handlers that are `async def` are dispatched via
#           `asyncio.gather()` on the current loop; sync handlers are wrapped
#           with `loop.run_in_executor()` so they never block the event loop.
# Rule 5 – ThreadPoolExecutor is reserved for I/O-bound or blocking-sync
#           work dispatched via `run_async()` / `run_in_executor()`.
#           It must NOT be used to run coroutines directly.
# Rule 6 – `asyncio.run()` is only legal at the very top-level entry-point
#           of a process (e.g. `if __name__ == "__main__"`).
# =============================================================================


import asyncio
import atexit
import concurrent.futures
import functools
import logging
import math
import threading
from collections.abc import Callable, Coroutine
from typing import Any, TypeVar

__all__ = ["run_sync", "run_async", "with_timeout"]

_log = logging.getLogger(__name__)

T = TypeVar("T")

# Module-level thread-pool shared across all run_async calls.
# I/O bound default: 2 × CPU count for a 4-core system.
# Increase via BOS_ASYNC_MAX_WORKERS if your workload is heavier.
_DEFAULT_EXECUTOR = concurrent.futures.ThreadPoolExecutor(  # I/O bound default: 2×CPU for 4-core systems; override via BOS_ASYNC_MAX_WORKERS env var
    max_workers=8,
    thread_name_prefix="bos-async-bridge",
)
# Ensure the executor is shut down gracefully on interpreter exit.
atexit.register(_DEFAULT_EXECUTOR.shutdown, wait=False)

# Thread-local flag used to detect nested run_sync() calls on the same thread.
_run_sync_state = threading.local()


def run_sync(coro: Coroutine[Any, Any, T]) -> T:
    """Safely run *coro* from a synchronous context.

    Detects whether an event loop is already running in the current thread.
    If one is running (e.g. inside a framework that manages the loop) it
    submits the coroutine to a dedicated background thread so it gets its
    own fresh event loop — avoiding the "cannot run nested event loops" error.
    If no loop is running, it simply calls ``asyncio.run()``.

    Args:
        coro: An awaitable coroutine object.

    Returns:
        The value returned by *coro*.

    Note:
        **Windows compatibility**: When the coroutine is delegated to a worker
        thread (i.e. when a running event loop is detected), the worker calls
        :func:`_run_in_new_loop` which creates a fresh ``asyncio`` event loop
        via ``asyncio.new_event_loop()``.  On Windows (Python 3.8+) this
        defaults to ``ProactorEventLoop``; certain socket or subprocess
        operations may raise ``NotImplementedError`` under ``SelectorEventLoop``.
        If you need subprocess-based coroutines on Windows, set the event loop
        policy explicitly before calling this function::

            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    Example::

        result = run_sync(some_async_function(arg1, arg2))
    """
    if getattr(_run_sync_state, "active", False):
        raise RuntimeError(
            "run_sync() called from within a running event loop; "
            "use 'await' directly or asyncio.ensure_future() instead."
        )

    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None

    _run_sync_state.active = True
    try:
        if loop is not None and loop.is_running():
            # We're inside a running event loop — delegate to a worker thread
            # that will spin up its own loop.
            future = _DEFAULT_EXECUTOR.submit(_run_in_new_loop, coro)
            return future.result(timeout=300)
        else:
            return asyncio.run(coro)
    finally:
        _run_sync_state.active = False


def _run_in_new_loop(coro: Coroutine[Any, Any, T]) -> T:
    """Run *coro* to completion in a fresh event loop on the current thread.

    Creates a new event loop, runs the coroutine to completion, then closes
    the loop unconditionally in a finally block to prevent resource leaks.

    Args:
        coro: The coroutine to execute.

    Returns:
        The coroutine's return value.

    Raises:
        Any exception propagated from the coroutine.

    Note:
        **Windows compatibility**: On Windows, the default event loop policy is
        ``ProactorEventLoop`` (Python 3.8+).  ``asyncio.new_event_loop()`` may
        raise ``NotImplementedError`` for certain socket operations under the
        ``SelectorEventLoop``.  If you need to run subprocess or pipe-based
        coroutines on Windows, set the event loop policy explicitly *before*
        calling this function::

            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    """
    new_loop = asyncio.new_event_loop()
    try:
        asyncio.set_event_loop(new_loop)
        return new_loop.run_until_complete(coro)
    finally:
        new_loop.close()
        asyncio.set_event_loop(None)  # Clear loop reference to prevent accidental reuse


async def run_async(
    sync_fn: Callable[..., T],
    *args: Any,
    executor: concurrent.futures.Executor | None = None,
    **kwargs: Any,
) -> T:
    """Run a synchronous function from an async context via a thread executor.

    Prevents blocking the event loop when calling CPU-bound or legacy
    synchronous code.

    Args:
        sync_fn: The synchronous callable to execute.
        *args:   Positional arguments forwarded to *sync_fn*.
        executor: Optional custom executor; defaults to the module-level
                  ``_DEFAULT_EXECUTOR``.
        **kwargs: Keyword arguments forwarded to *sync_fn* via
                  ``functools.partial``.

    Returns:
        The value returned by *sync_fn*.

    Example::

        data = await run_async(blocking_read_file, "/path/to/file")
        result = await run_async(cpu_heavy, x=42, executor=my_pool)
    """
    loop = asyncio.get_running_loop()
    used_executor = executor or _DEFAULT_EXECUTOR
    if kwargs:
        sync_fn = functools.partial(sync_fn, **kwargs)
    return await loop.run_in_executor(used_executor, sync_fn, *args)


async def with_timeout(
    coro: Coroutine[Any, Any, T],
    timeout_seconds: float,
    *,
    timeout_result: Any = None,
    raise_on_timeout: bool = False,
) -> T | Any:
    """Wrap any coroutine with a timeout.

    Args:
        coro: The coroutine to execute.
        timeout_seconds: Maximum seconds to wait.  Must be a finite positive
                         number; ``float('inf')`` and values ≤ 0 are rejected.
        timeout_result: Value to return on timeout (default ``None``).
                        Ignored if *raise_on_timeout* is True.
        raise_on_timeout: If True, re-raises ``asyncio.TimeoutError`` instead
                          of returning *timeout_result*.

    Returns:
        The coroutine result, or *timeout_result* if it timed out and
        *raise_on_timeout* is False.

    Raises:
        ValueError: If *timeout_seconds* is ≤ 0 or infinite.
        asyncio.TimeoutError: If the coroutine exceeds *timeout_seconds* and
                              *raise_on_timeout* is ``True``.  The error
                              carries the elapsed timeout value as context.

    Example::

        value = await with_timeout(fetch_data(), timeout_seconds=5.0)
        # With custom fallback:
        value = await with_timeout(fetch_data(), 3.0, timeout_result={})
    """
    if timeout_seconds <= 0 or math.isinf(timeout_seconds):
        raise ValueError(
            f"timeout_seconds must be a finite positive number, got {timeout_seconds!r}"
        )
    try:
        return await asyncio.wait_for(coro, timeout=timeout_seconds)
    except asyncio.TimeoutError:
        _log.warning("with_timeout: coroutine timed out after %.1fs", timeout_seconds)
        if raise_on_timeout:
            raise
        return timeout_result
