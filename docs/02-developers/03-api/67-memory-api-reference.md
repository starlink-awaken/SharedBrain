---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/api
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

## 🗺️ 位置与职责

本页位于 `docs/02-developers/03-api/`，为开发者提供 `UnifiedMemoryAPI` 的人类可读参考接口。
它覆盖默认装配、直接注入、同步/异步查询契约，以及与 `HoloMemory`、`FactGraph`、`NKS` 的边界关系。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `67-memory-api-reference.md` | UnifiedMemoryAPI 主参考 | 需要理解默认 wiring、query/store/forget surface 时 |
| `../../01-users/03-guides/cli-guide.md` | CLI 入口说明 | 需要从 `bos` CLI 视角调用 memory / approval / task surface 时 |
| `../../../organs/D_Memory/README.md` | D-Memory 域入口 | 需要查看域级 quick start 与运行时约束时 |
| `../../../organs/D_Memory/organs/unified_memory_api.py` | 实现单一真相源 | 需要核对真实方法签名与返回结构时 |
| `61-nks-api-reference.md` | NKS 参考 | 需要查看图/检索子系统细节时 |

## ✍️ 操作规范

- 运行时调用优先使用 `get_default_unified_memory_api()`，不要把裸 `UnifiedMemoryAPI()` 写成默认 wiring。
- 同步检索路径优先写 `query_sync(...)`；异步调用再使用 `query(...)`。
- 更新本页时必须区分默认共享 wiring 与显式自定义注入，避免把可选子系统写成强制依赖。

## 🔗 依赖关系

- 上级入口：`README.md`
- 实现来源：`organs/D_Memory/organs/unified_memory_api.py`
- 域级入口：`../../../organs/D_Memory/README.md`
- 相关参考：`61-nks-api-reference.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/02-developers/03-api/67-memory-api-reference.md
python3 -m pytest tests/unit/organs/D-Memory/test_unified_memory_api_defaults.py \
  tests/unit/nucleus/Z-Microkernel/organs/meta_protocol/test_dmemory_integration.py \
  -q --override-ini="addopts=" --tb=no
```

## 📚 文档位置

- API 导航：`docs/02-developers/03-api/README.md`
- CLI guide：`docs/01-users/03-guides/cli-guide.md`
- 域 README：`organs/D_Memory/README.md`
- 实现源码：`organs/D_Memory/organs/unified_memory_api.py`

## 🔄 如何更新本文件

- `UnifiedMemoryAPI` 的默认 wiring、`query_sync` 契约、或 BOS-URI 入口变化时同步更新。
- 修改后运行本页列出的 `context_compiler` 与 focused pytest 校验。

## Installation & Wiring

Runtime callers should use the shared default factory helpers exposed by
`organs/D_Memory/organs/unified_memory_api.py`. `get_default_unified_memory_api()`
returns the cached runtime singleton, `build_default_unified_memory_api()`
creates a fresh composed instance, and `reset_default_unified_memory_api()`
clears the cached singleton for tests.

```python
from organs.D_Memory.organs.unified_memory_api import (
    build_default_unified_memory_api,
    get_default_unified_memory_api,
    reset_default_unified_memory_api,
)

# Runtime wiring: use the shared singleton
api = get_default_unified_memory_api()
result = api.query_sync("energy budget", limit=5)

# Tests or isolated flows can build/reset explicitly
isolated_api = build_default_unified_memory_api()
reset_default_unified_memory_api()
assert isolated_api is not api
```

Direct constructor wiring is still available for special cases; omitted
subsystems are skipped on a best-effort basis.

```python
from organs.D_Memory.organs.holo_memory import HoloMemory
from organs.D_Memory.organs.unified_memory_api import UnifiedMemoryAPI

holo = HoloMemory()
api = UnifiedMemoryAPI(
    holo_memory=holo,
    fact_graph=None,
    nks_query_engine=None,
)
```

## `query_sync(q, memory_types=None, limit=10) → QueryResult`

**Sync.** Run the normalized multi-store retrieval path used by the Wave 1
runtime integrations. This is the contract consumed by OP7 and the default
memory wiring inside the execution/microkernel surfaces.

```python
result = api.query_sync("energy budget", memory_types=["holo", "factgraph"], limit=5)
for item in result.items:
    print(item.source, item.content, item.score)
```

Use `query(...)` only when you need the async variant of the same normalized
retrieval flow.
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
