---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: API reference for UnifiedMemoryAPI and its memory subsystem integration points.
Tags:
- api
- memory
- unified-memory
- d-memory
---

## 0. 形式化摘要 ≝

```logic
Document(MemoryAPIReference) :
    Define(Goal)    : 描述 UnifiedMemoryAPI 的能力、注入方式与调用契约
    Define(Scope)   : store/query/search 与 HoloMemory、FactGraph、NKS 的协作关系
□ (Memory_API_Clear ↔ Developers_can_wire_and_call_unified_memory_surfaces_safely)
Constraint: "[!!] Memory API docs must separate optional integrations from required wiring"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户需要了解 UnifiedMemoryAPI 的装配、可选依赖与调用方式时，优先使用本页。
>
> **使用时机**:
> 1. 开发者接入 D-Memory 能力时
> 2. 解释统一记忆接口的最小 wiring 路径时
>
> **禁止行为**:
> - 不要把可选子系统描述成强制依赖

# Unified Memory API Reference

> **Domain**: `D-Memory` | **Layer**: L3 | **Status**: ACTIVE  
> **Source**: `organs/D_Memory/organs/unified_memory_api.py`  
> **BOS-URI**: `bos://D-Memory/...`
## Installation & Wiring

The `UnifiedMemoryAPI` requires subsystem instances to be injected at
construction time. Subsystems not provided are silently skipped.

```python
from organs.D_Memory.organs.unified_memory_api import UnifiedMemoryAPI

# Minimal: only HoloMemory available
from organs.D_Memory.organs.holo_memory.holo_memory import HoloMemory
holo = HoloMemory()

api = UnifiedMemoryAPI(
    holo_memory=holo,
    fact_graph=None,       # optional
    nks_query_engine=None, # optional
)
```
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
## `consolidate_all()`

**Async.** Trigger consolidation of **all** eligible WM nodes to LTM.
Useful during a planned maintenance window or before shutting down the daemon.

```python
await api.consolidate_all()
```
## `MemoryItem` Dataclass

```python
@dataclass
class MemoryItem:
    content:   str               # retrieved text content
    source:    str               # "holo" | "factgraph" | "nks"
    score:     float             # relevance score (higher = more relevant)
    metadata:  dict[str, Any]    # source-specific metadata (tags, timestamps, etc.)
```
## BOS-URI Access Pattern

The memory domain can be addressed via the standard BOS-URI routing layer:

```python
# Via uri_router (daemon required)
from nucleus.Z_Microkernel.gateways.uri_router import get_uri_router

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
