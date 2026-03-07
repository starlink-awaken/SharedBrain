---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# B-OS Async Governance Policy

> **Status:** ACTIVE · **Version:** 1.0.0 · **Owner:** @Architect

---

## Overview

This document defines the authoritative async/sync policy for all code in
`nucleus/` and `organs/`.  Follow these rules when writing new code or
reviewing pull-requests.

---

## Six Rules

### Rule 1 — Async-First Inside Event-Loop Owners

Any component that _owns_ an event loop (i.e. is started with `asyncio.run()`,
FastAPI, aiohttp, etc.) must use `async def` for I/O operations and `await`
all coroutines.  Do **not** call blocking code on the event-loop thread.

### Rule 2 — Use `run_async()` for Sync Code Called from Async

When you must call a CPU-bound or legacy synchronous function from an async
context, use the helper:

```python
from nucleus.Z_Microkernel.organs.async_utils import run_async

result = await run_async(blocking_fn, arg1, arg2)
```

This routes the call through a `ThreadPoolExecutor` so the event loop stays
unblocked.

### Rule 3 — Use `run_sync()` Instead of `asyncio.run()` Inside Libraries

`asyncio.run()` is **only** legal at the very top-level entry-point of a
process (e.g. `if __name__ == "__main__"`).  Library code and organs that need
to call a coroutine from a synchronous context must use:

```python
from nucleus.Z_Microkernel.organs.async_utils import run_sync

result = run_sync(some_coroutine(arg))
```

`run_sync()` detects whether an event loop is already running and dispatches
to a background thread if necessary.

### Rule 4 — Domain Bus Handler Dispatch

`DomainBus.publish()` follows a **mixed-mode** policy:

- `async def` handlers → awaited via `asyncio.gather()` on the current loop.
- Sync handlers → offloaded via `loop.run_in_executor()`.

Never submit coroutines directly to `ThreadPoolExecutor`.

### Rule 5 — ThreadPoolExecutor is for Sync Work Only

`ThreadPoolExecutor` must **not** be used to run coroutines.  To run sync
blocking work from async code, use `loop.run_in_executor(executor, fn, *args)`
or `run_async(fn, *args)`.

### Rule 6 — Sync-First Components

Some components are intentionally fully synchronous (e.g. `ExecutionScheduler`,
`CapabilityRegistry`).  They must stay sync.  If you need to call them from
async code, wrap with `run_async()`.  Adding `async def` to a sync-first
component requires explicit architecture approval.

---

## Helper Reference (`nucleus/Z-Microkernel/organs/async_utils.py`)

| Helper | When to Use |
|---|---|
| `run_sync(coro)` | Call a coroutine from sync context (safe, loop-aware) |
| `run_async(fn, *args)` | Call sync function from async context via executor |
| `with_timeout(coro, secs)` | Wrap any coroutine with a timeout |

---

## Anti-Patterns ❌

```python
# BAD — asyncio.run() inside library/organ code
asyncio.run(my_coroutine())

# BAD — blocking the event loop with future.result()
future = executor.submit(some_fn)
result = future.result()  # called inside async def → blocks loop

# BAD — new event loop per handler
loop = asyncio.new_event_loop()
loop.run_until_complete(handler(event))

# BAD — asyncio.run() inside a running loop
loop = asyncio.get_event_loop()
if loop.is_running():
    asyncio.run(coro)  # will raise RuntimeError
```

## Correct Patterns ✅

```python
# GOOD — async handler in DomainBus (handled by publish() automatically)
async def my_handler(event: Event) -> None:
    await do_work(event.payload)

# GOOD — call sync scheduler from async context
result = await run_async(scheduler.submit_task, agent_id, cmd, ctx)

# GOOD — call async helper from sync CLI
result = run_sync(fetch_data(url))

# GOOD — timeout guard on any coroutine
data = await with_timeout(fetch_data(url), timeout_seconds=10.0)
```

---

*Last updated by the async governance refactor — see commit history for details.*
