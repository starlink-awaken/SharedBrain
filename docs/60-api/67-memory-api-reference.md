# Unified Memory API Reference

> **Domain**: `D-Memory` | **Layer**: L3 | **Status**: ACTIVE  
> **Source**: `organs/D_Memory/organs/unified_memory_api.py`  
> **BOS-URI**: `bos://D-Memory/...`

---

## Overview

The `UnifiedMemoryAPI` is the single authoritative entry-point for all memory
operations in B-OS. It presents a unified read/write interface over three
underlying memory subsystems:

| Subsystem     | Key        | Best For                                         |
|---------------|------------|--------------------------------------------------|
| HoloMemory    | `"holo"`   | Working memory, recent context, short-lived data |
| FactGraph     | `"factgraph"` | Structured facts, entity relationships         |
| NKS           | `"nks"`    | Long-term knowledge, semantic search             |

Reads are **parallel** across all configured subsystems. Results are merged,
deduplicated by content fingerprint, and sorted by descending relevance score.
Individual subsystem failures do not propagate — the API returns results from
all healthy subsystems and logs warnings for the failed ones.

### Memory Tiers (HoloMemory)

When storing via `store()`, data lands in HoloMemory's **working memory (WM)**
tier. The consolidation pipeline (`consolidate()` / `consolidate_all()`) promotes
eligible WM nodes to **long-term memory (LTM)**. Nodes that expire TTL without
consolidation are evicted (hot → cold → archive → gc).

```
write() → Working Memory (WM)
              │
    consolidate() / TTL timer
              │
              ▼
         Long-Term Memory (LTM)   ← searchable via NKS
              │
    TTL expiry / forget()
              │
              ▼
         Evicted / archived
```

---

## Installation & Wiring

The `UnifiedMemoryAPI` requires subsystem instances to be injected at
construction time. Subsystems not provided are silently skipped.

```python
from organs.D_Memory.organs.unified_memory_api import UnifiedMemoryAPI

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# Minimal: only HoloMemory available
from organs.D_Memory.organs.holo_memory.holo_memory import HoloMemory
holo = HoloMemory()

api = UnifiedMemoryAPI(
    holo_memory=holo,
    fact_graph=None,       # optional
    nks_query_engine=None, # optional
)
```

---

## `query(q, memory_types=None, limit=10) → QueryResult`

**Async.** Parallel query across all configured subsystems.

```python
import asyncio
from organs.D_Memory.organs.unified_memory_api import UnifiedMemoryAPI

async def main():
    result = await api.query(
        q="what is the B-OS energy budget model",
        memory_types=["holo", "nks"],  # None = all subsystems
        limit=5,
    )
    for item in result.items:
        print(f"[{item.source}] score={item.score:.2f}  {item.content[:80]}")

asyncio.run(main())
```

| Parameter      | Type              | Default | Description                                                   |
|----------------|-------------------|---------|---------------------------------------------------------------|
| `q`            | `str`             | —       | Natural-language query string (non-empty, required)           |
| `memory_types` | `list[str] | None` | `None`  | Filter to subset of `{"holo", "factgraph", "nks"}`. `None` = all |
| `limit`        | `int`             | `10`    | Maximum items **per subsystem** before merge                  |

**Returns** `QueryResult`:

```python
@dataclass
class QueryResult:
    items:       list[MemoryItem]  # merged, deduped, score-sorted
    sources:     list[str]         # subsystems that contributed
    query:       str               # echo of input query
    latency_ms:  float             # total wall-clock time
```

**Raises** `ValueError` if `q` is empty or whitespace.

### Synchronous Variant

```python
result = api.query_sync(
    q="consciousness definition",
    memory_types=["holo"],
    limit=3,
)
```

`query_sync` uses `run_sync()` from `nucleus.Z_Microkernel.organs.async_utils`
to run the async query from a synchronous context without blocking an event loop.

---

## `store(key, value, importance=0.5, ttl=3600.0, sacred=False, tags=None)`

**Async.** Store a memory fragment into HoloMemory working memory.

```python
await api.store(
    key="session:2026-03-07:decision-001",
    value="Chose parallel_workstreams strategy for Wave 4 rollout.",
    importance=0.8,   # 0.0 (low) – 1.0 (high); drives LTM consolidation priority
    ttl=86400.0,      # seconds until eviction from WM (default: 1 hour)
    sacred=False,     # if True, never auto-evicted
    tags=["architecture", "decision", "wave4"],
)
```

| Parameter    | Type           | Default  | Description                                              |
|--------------|----------------|----------|----------------------------------------------------------|
| `key`        | `str`          | —        | Unique identifier (URI-style recommended)                |
| `value`      | `str`          | —        | Memory content                                           |
| `importance` | `float`        | `0.5`    | Consolidation priority (0.0–1.0)                         |
| `ttl`        | `float`        | `3600.0` | Seconds before WM eviction                               |
| `sacred`     | `bool`         | `False`  | If `True`, immune to automatic eviction                  |
| `tags`       | `list[str] \| None` | `None` | Metadata tags for filtered retrieval                |

---

## `update(key, value, importance=0.5, ttl=3600.0, sacred=False, tags=None)`

**Async.** Update an existing memory fragment (upsert — same as `store`).

```python
await api.update(
    key="session:2026-03-07:decision-001",
    value="Updated: chose gate_driven strategy after design review.",
    importance=0.9,
)
```

---

## `forget(key) → bool`

**Async.** Explicitly delete a memory fragment by key. Returns `True` if the
key was found and removed, `False` otherwise.

```python
removed = await api.forget("session:2026-03-07:decision-001")
if removed:
    print("Memory fragment deleted.")
else:
    print("Key not found (already evicted or wrong key).")
```

This is B-OS's contradiction-resolution primitive: when a new fact supersedes
an old one, call `forget(old_key)` before `store(new_key, ...)`.

---

## `consolidate(key) → bool`

**Async.** Manually promote a WM node to LTM. Returns `True` on success.

```python
promoted = await api.consolidate("session:2026-03-07:decision-001")
```

Use this when you know a fragment is important and should not wait for the
automatic TTL-based consolidation sweep.

---

## `consolidate_all()`

**Async.** Trigger consolidation of **all** eligible WM nodes to LTM.
Useful during a planned maintenance window or before shutting down the daemon.

```python
await api.consolidate_all()
```

---

## `health_check() → dict`

**Sync.** Return the health status of each configured subsystem.

```python
health = api.health_check()
# {"holo": "ok", "factgraph": "unavailable", "nks": "ok"}
```

---

## `MemoryItem` Dataclass

```python
@dataclass
class MemoryItem:
    content:   str               # retrieved text content
    source:    str               # "holo" | "factgraph" | "nks"
    score:     float             # relevance score (higher = more relevant)
    metadata:  dict[str, Any]    # source-specific metadata (tags, timestamps, etc.)
```

---

## Memory Lifecycle & TTL

```
store(key, value, ttl=3600)
        │
        ▼
  Working Memory (WM)
  ┌─────────────────────────────┐
  │  TTL countdown begins       │
  │  importance drives          │
  │  consolidation priority     │
  └──────┬──────────────────────┘
         │ consolidate() called, OR
         │ TTL/2 elapsed + importance ≥ 0.7
         ▼
  Long-Term Memory (LTM)       ← survives daemon restart
  ┌─────────────────────────────┐
  │  Indexed for semantic       │
  │  search via NKS             │
  │  sacred=True → never evict  │
  └──────┬──────────────────────┘
         │ forget() OR TTL expired in LTM
         ▼
        Evicted
```

**TTL guidelines**:

| Use Case                  | Recommended TTL   | `sacred` |
|---------------------------|-------------------|----------|
| Session context           | `3600` (1 hour)   | `False`  |
| Daily work decisions      | `86400` (1 day)   | `False`  |
| Architectural decisions   | `604800` (1 week) | `True`   |
| Permanent knowledge base  | any               | `True`   |

---

## BOS-URI Access Pattern

The memory domain can be addressed via the standard BOS-URI routing layer:

```python
# Via uri_router (daemon required)
from nucleus.interfaces.uri_router import get_uri_router

router = get_uri_router()
result = await router.call("bos://D-Memory/query", {"q": "energy budget", "limit": 5})
```

Direct BOS-URI paths:

| URI                         | Equivalent Method              |
|-----------------------------|-------------------------------|
| `bos://D-Memory/query`      | `api.query(q=..., limit=...)`  |
| `bos://D-Memory/store`      | `api.store(key=..., value=...)` |
| `bos://D-Memory/forget`     | `api.forget(key=...)`          |
| `bos://D-Memory/consolidate`| `api.consolidate(key=...)`     |
| `bos://D-Memory/health`     | `api.health_check()`           |

---

## Working Examples

### Example 1 — Store and query a decision log

```python
import asyncio
from organs.D_Memory.organs.unified_memory_api import UnifiedMemoryAPI
from organs.D_Memory.organs.holo_memory.holo_memory import HoloMemory

async def main():
    api = UnifiedMemoryAPI(holo_memory=HoloMemory())

    # Store an architectural decision
    await api.store(
        key="adr:0042:auth-strategy",
        value="Use JWT with 1-hour expiry and Redis-backed revocation list.",
        importance=0.9,
        ttl=604800.0,   # 1 week
        sacred=True,
        tags=["adr", "auth", "security"],
    )

    # Query it back
    result = await api.query("authentication strategy JWT", limit=3)
    for item in result.items:
        print(f"[{item.source}] {item.content}")
    print(f"Query latency: {result.latency_ms:.1f}ms")

asyncio.run(main())
```

### Example 2 — Contradiction resolution with forget()

```python
import asyncio
from organs.D_Memory.organs.unified_memory_api import UnifiedMemoryAPI
from organs.D_Memory.organs.holo_memory.holo_memory import HoloMemory

async def main():
    api = UnifiedMemoryAPI(holo_memory=HoloMemory())

    # Record initial fact
    await api.store("fact:db-choice", "Using PostgreSQL for primary storage.", importance=0.7)

    # Decision changed — resolve contradiction
    removed = await api.forget("fact:db-choice")
    assert removed, "Old fact must be explicitly removed before storing contradiction"

    await api.store(
        "fact:db-choice",
        "Using CockroachDB for primary storage (changed 2026-03-07 for geo-distribution).",
        importance=0.9,
        tags=["database", "architecture"],
    )
    print("Contradiction resolved. New fact stored.")

asyncio.run(main())
```

### Example 3 — Synchronous usage in a CLI handler

```python
from organs.D_Memory.organs.unified_memory_api import UnifiedMemoryAPI
from organs.D_Memory.organs.holo_memory.holo_memory import HoloMemory

# No async/await needed — works from argparse handlers, scripts, etc.
api = UnifiedMemoryAPI(holo_memory=HoloMemory())

result = api.query_sync("what happened in Wave 4", limit=5)
if not result.items:
    print("No memories found.")
else:
    for item in result.items:
        print(f"  [{item.source}] {item.content[:100]}")
```

---

## `bos memory` CLI

```bash
# Query memory from the terminal
bos memory query "energy budget model"

# Show memory tiers and subsystem health
bos memory tiers

# For full memory CLI options
bos memory --help
```

---

## See Also

- `organs/D_Memory/organs/holo_memory/` — HoloMemory WM/LTM implementation
- `organs/D_Memory/organs/factgraph/` — FactGraph structured knowledge
- `docs/60-api/61-nks-api-reference.md` — Neural Knowledge Store reference
- `nucleus/interfaces/trace_context.py` — tracing integration
