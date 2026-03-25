# Architecture & Technical Documentation Debt Audit
## D-Memory, D-Economy, D-Excretion Modules

**Audit Date:** 2026-03-25
**Auditor:** worker-3 (arch-debt-audit team)
**Files Audited:** 9

---

## Executive Summary

This audit covers the D-Memory, D-Economy, and D-Excretion organ modules. The codebase demonstrates thoughtful architectural design with CRDT-based conflict resolution, multi-tier memory hierarchies, and an idempotent energy ledger. However, several areas of technical and documentation debt require attention, ranging from **CRITICAL** concurrency safety issues to moderate documentation gaps.

| Module | Technical Debt Severity | Documentation Debt Severity | Overall |
|--------|------------------------|---------------------------|---------|
| D-Memory | HIGH | MEDIUM | HIGH |
| D-Economy | MEDIUM | LOW | MEDIUM |
| D-Excretion | MEDIUM | LOW | MEDIUM |

---

## Module 1: D-Memory

### 1.1 Files Reviewed
- `organs/D-Memory/organs/triple_store.py` (554 lines)
- `organs/D-Memory/organs/holo_memory.py` (931 lines)
- `organs/D-Memory/organs/fact_graph_health_monitor.py` (251 lines)
- `organs/D-Memory/organs/nks_task_planner.py` (267 lines)

### 1.2 Architecture Assessment

#### Strengths
- **Dual-tier memory**: WM (LRU in-memory) + LTM (SQLite persistent) with configurable decay rates per memory type
- **CRDT conflict resolution**: Vector clocks and Lamport clocks for distributed sync in `triple_store.py`
- **FTS5 full-text search**: Both `triple_store.py` and `holo_memory.py` leverage SQLite FTS5 for keyword search
- **Flow tracking**: `MemoryFlowTracker` (v1.4) captures WM↔LTM↔GC transitions with statistics
- **Graceful degradation**: All external dependencies (EventBus, ReputationLedger, Router) use soft-import patterns
- **Schema migration**: `triple_store.py` includes runtime ALTER TABLE migration for new columns

### 1.3 Technical Debt Items

#### [CRITICAL] `holo_memory.py` — Thread safety violation in `semantic_search()` ✅ FIXED: 2026-03-25
**Location:** `holo_memory.py:779–833`
**Severity:** CRITICAL

The `semantic_search()` method loads **all** LTM nodes with vectors into memory and computes cosine similarity sequentially in Python:

```python
rows = conn.execute(
    "SELECT key, value, vector, ... FROM ltm_nodes WHERE vector IS NOT NULL"
).fetchall()  # ← Loads ALL vector rows into memory
```

**Issues:**
1. No pagination — at 900K node LTM cap, this loads all vectors into RAM simultaneously
2. Pure Python cosine similarity loop — O(n) per query with no vector indexing (no FAISS, no ScaNN)
3. **Data race**: `semantic_search()` reads vectors without acquiring `self._wm_lock`, while other threads may write to `_persist_to_ltm()`
4. Norm computation on every row without caching

**Fix:** Implement paginated loading with LIMIT/OFFSET, or integrate a proper vector index (FAISS/HNSW via sqlite-vss), and add `_wm_lock` protection.

#### [HIGH] `holo_memory.py` — Hardcoded capacity threshold `> 900000`
**Location:** `holo_memory.py:473, 660`
**Severity:** HIGH

```python
if current_count > 900_000:  # Magic number
    to_delete_num = int(current_count * 0.1)
```

**Issues:**
1. Magic number `900000` has no configuration constant — invisible to operators
2. No distinction between sacred and non-sacred nodes in capacity counting for Round 1
3. Round 1 deletion is done inside a single `conn.execute()` iteration but commits per-row — O(n) DB writes

**Fix:** Extract to a named constant `_LTM_SOFT_CAPACITY`, pre-collect rows, then batch delete.

#### [HIGH] `triple_store.py` — Unbounded in-memory caches ✅ FIXED: 2026-03-25
**Location:** `triple_store.py:32–34, 142–146`
**Severity:** HIGH

```python
@functools.lru_cache(maxsize=1024)
def _json_loads_cached(s: str) -> dict:  # ← Fixed maxsize, unbounded growth risk
    ...

self._vc_cache: dict  # Vector clock cache — unbounded
self._edge_cache      # Edge cache — unbounded
```

**Issues:**
1. `_json_loads_cached` uses `lru_cache` with only 1024 entries — small for a fact graph at scale
2. `_vc_cache` (vector clock cache) has no size limit — potential memory leak
3. `_edge_cache` interface not visible; cache invalidation in `add_facts()` line 349 may be incomplete

**Fix:** Replace `_vc_cache` with `functools.lru_cache(maxsize=N)` or `cachetools.LRUCache`. Document `_edge_cache` API and add bounds.

#### [HIGH] `triple_store.py` — FTS search SQL bug ✅ FIXED: 2026-03-25
**Location:** `triple_store.py:545`
**Severity:** HIGH

```python
WHERE fact_triples_fts MATCH ?  # ← Table reference is wrong!
```

The WHERE clause should reference `fact_triples_fts MATCH ?` but the table name is `fact_triples_fts`. Actually, checking again — the virtual table name is `fact_triples_fts` (line 481-485), so the query is:

```python
"WHERE fact_triples_fts MATCH ?"  # ← This uses the table name as a column alias
```

This is **incorrect**. The correct syntax for FTS5 MATCH is: `WHERE <virtual_table> MATCH ?` but the virtual table is `fact_triples_fts`. However, the query also does a JOIN `FROM fact_triples_fts fts` aliasing it to `fts`, so the WHERE should use `fts MATCH ?`.

**Fix:** Change to `WHERE fts MATCH ?` since the table is aliased as `fts` in the FROM clause.

#### [MEDIUM] `holo_memory.py` — `consolidate()` defined twice (duplicate method)
**Location:** `holo_memory.py:340–346, 587–601`
**Severity:** MEDIUM

```python
def consolidate(self, key: str) -> bool:  # First definition at line 340
    ...

def consolidate(self, key: str) -> bool:  # Second definition at line 587 (overwrites)
    ...
```

The second definition at line 587 includes flow tracking. Python class semantics mean the second definition **silently overwrites** the first. The original version (lines 340-346) is dead code. This is a silent overwrite that will confuse maintainers and may cause bugs if the class is refactored.

**Fix:** Remove the first `consolidate()` definition (lines 340-346) and keep the version with flow tracking.

#### [MEDIUM] `holo_memory.py` — `forget()` doesn't remove from WM Tombstone list
**Location:** `holo_memory.py:425–443`
**Severity:** MEDIUM

The `forget()` method deletes from `ltm_nodes` and `ltm_fts` but does NOT record a tombstone in `ltm_tombstones`. Compare with `_add_tombstone()` which also publishes `MEMORY_FORGOTTEN` events. This means:
1. Explicit forgets don't trigger distillation in D-Excretion
2. The tombstone history is incomplete

**Fix:** Call `_add_tombstone(key, "explicit")` before or after deletion from `ltm_nodes`.

#### [MEDIUM] `triple_store.py` — `add_facts()` reads DB per-fact in batch
**Location:** `triple_store.py:228–234`
**Severity:** MEDIUM

```python
for sub, pred, obj, metadata in facts:
    cursor = conn.execute(
        "SELECT id, importance, ... FROM fact_triples WHERE sub=? AND pred=? AND obj=?",
        (sub, pred, obj),
    )
    existing = cursor.fetchone()  # ← N+1 query pattern
```

In a batch insert of N facts, this executes N SELECT queries sequentially inside the transaction. For large batches, this is an O(n) DB round-trip pattern.

**Fix:** Use a single batch SELECT with `WHERE (sub, pred, obj) IN (...)` to fetch all existing facts in one query.

#### [MEDIUM] `nks_task_planner.py` — `_build_consensus_monitor` imported twice
**Location:** `nks_task_planner.py:242–266`
**Severity:** MEDIUM

The method returns `None` on import failure, but the logic catches and returns `None` on two separate levels — the outer `try/except` for import and the inner `try/except` for instantiation. Both return `None` identically. The code is correct but verbose.

#### [MEDIUM] `holo_memory.py` — SQLite `journal_mode=DELETE`
**Location:** `holo_memory.py:197`
**Severity:** MEDIUM

```python
conn.execute("PRAGMA journal_mode=DELETE")
```

WAL (Write-Ahead Logging) mode would provide better concurrent read/write performance and crash safety. `journal_mode=DELETE` is the SQLite default but less performant for concurrent workloads.

**Fix:** Use `PRAGMA journal_mode=WAL` for better concurrency.

#### [MEDIUM] `fact_graph_health_monitor.py` — Health check pollutes data
**Location:** `fact_graph_health_monitor.py:135–151`
**Severity:** MEDIUM

The health check writes a test triple then doesn't properly delete it:

```python
fg.add_fact(test_sub, test_pred, test_obj)
# ... test data cleanup is commented out with pass:
# pass  # 清理失败不影响健康状态
```

Test data is left in the database indefinitely, polluting `total_triples` counts.

**Fix:** Delete the test fact immediately after measurement, or wrap in a transaction that always rolls back.

#### [MEDIUM] `fact_graph_health_monitor.py` — Two separate `SQLiteRelationalProvider` instances
**Location:** `fact_graph_health_monitor.py:124–128`
**Severity:** MEDIUM

```python
provider = SQLiteRelationalProvider(str(fg.db_path))
# ...
provider.disconnect()  # Creates a NEW connection per health check
```

Each health check creates a new provider instance. While it does disconnect, this is less efficient than reusing the existing `fg` provider.

#### [LOW] `triple_store.py` — Type annotation `Any` for `storage` parameter
**Location:** `triple_store.py:142`
**Severity:** LOW

```python
def __init__(self, storage, vc_cache: dict, edge_cache, loop=None):
    self._storage = storage  # ← storage type not annotated
```

The `storage` parameter has no type annotation. Should be `SQLiteRelationalProvider` or a defined protocol.

#### [LOW] `holo_memory.py` — E501 line too long
**Location:** `holo_memory.py:728`
**Severity:** LOW

```python
metadata = {"source_uri": source_uri, **item.get("metadata", {})}  # Line ~95 chars
```

Style: exceeds typical 88-char line length.

### 1.4 Documentation Debt

| Item | Location | Severity | Description |
|------|----------|----------|-------------|
| Missing API docstring | `triple_store.py:139` — `TripleStore.__init__` | MEDIUM | Constructor params `storage`, `vc_cache`, `edge_cache`, `loop` have no docstrings |
| Missing docstring | `triple_store.py:149` — `_init_db` | MEDIUM | Internal method has no docstring |
| Missing docstring | `triple_store.py:353` — `create_index` | LOW | Returns bool but no explanation of failure cases |
| Missing docstring | `triple_store.py:422` — `_update_embeddings_background` | MEDIUM | Async background task with no docstring |
| Missing docstring | `triple_store.py:463` — `_enable_fts5_search` | MEDIUM | Complex migration logic with no docstring |
| Missing docstring | `triple_store.py:526` — `fts_search` | MEDIUM | Public API method with no docstring beyond one-line |
| Missing docstring | `holo_memory.py:259` — `_calculate_entropy` | LOW | No docstring explaining normalization logic |
| Missing docstring | `holo_memory.py:310` — `_batch_consolidate` | MEDIUM | No docstring for important internal method |
| Missing docstring | `holo_memory.py:348` — `_auto_consolidate` | MEDIUM | Has a docstring but it's cut short in the second definition |
| Unclear error | `holo_memory.py:764` | LOW | f-string with placeholder `{e}` instead of formatted value |
| Missing docstring | `nks_task_planner.py:242` — `_build_consensus_monitor` | MEDIUM | Complex soft-dependency logic with minimal docstring |
| Missing docstring | `fact_graph_health_monitor.py:36` — `FactGraphHealthMonitor` | MEDIUM | Class has only one-line docstring |

---

## Module 2: D-Economy

### 2.1 Files Reviewed
- `organs/D-Economy/organs/energy_ledger.py` (640 lines)
- `organs/D-Economy/organs/idempotency_manager.py` (206 lines)

### 2.2 Architecture Assessment

#### Strengths
- **Idempotency-first design**: Sliding-window cache prevents double-billing from EventBus + Coordinator paths
- **Atomic balance computation**: Uses `ORDER BY id DESC LIMIT 1` for latest balance — reliable even with concurrent writes
- **Metabolic circuit breaker**: `STRICT` vs `ADVISORY` modes provide configurable safety
- **AMM dynamic pricing integration**: Optional `apply_dynamic_pricing` flag with graceful fallback
- **Persistent in-memory DB**: `_PersistentConn` wrapper solves sqlite3 `:memory:` multi-connection issue elegantly
- **Worker leverage tracking**: `worker_leverage` table with UPSERT for dynamic worker adjustment

### 2.3 Technical Debt Items

#### [MEDIUM] `energy_ledger.py` — Global singleton with no clear lifecycle
**Location:** `energy_ledger.py:615–639`
**Severity:** MEDIUM

```python
_LEDGER_SINGLETON: EnergyLedger | None = None

def get_ledger() -> EnergyLedger:
    global _LEDGER_SINGLETON
    if _LEDGER_SINGLETON is None:
        _LEDGER_SINGLETON = EnergyLedger()
    return _LEDGER_SINGLETON
```

**Issues:**
1. Singleton has no `close()` cleanup mechanism in production code paths
2. `_mem_conn_finalizer` only closes the in-memory connection, but the singleton itself is never explicitly reset in production
3. `_LedgerProxy` (line 633-635) delegates `__getattr__` to `get_ledger()` on every access — slightly inefficient for hot paths
4. `Ledger = _LedgerProxy()` creates a module-level singleton proxy that persists across the module lifetime

**Fix:** Add a `reset_ledger()` call at application shutdown (e.g., via `atexit`), or document the lifecycle expectations.

#### [MEDIUM] `energy_ledger.py` — `get_llm_cost_summary` parses memo strings
**Location:** `energy_ledger.py:542–604`
**Severity:** MEDIUM

The method reconstructs LLM cost data by **parsing memo strings**:

```python
memo = f"llm_call provider={provider} model={model} tokens={tokens_used}"
# ... stored as TEXT in db ...
memo: str = row["memo"] or ""
provider = _parse_memo_field(memo, "provider") or "unknown"  # ← String parsing
```

This is fragile:
1. If memo format changes, all historical data becomes unparseable
2. No schema evolution path — old records can't be back-filled
3. `_parse_memo_field` uses regex on each row — O(n) string scanning

**Fix:** Add dedicated columns `provider`, `model`, `tokens_used` to `eu_ledger` schema, migrate existing data.

#### [MEDIUM] `idempotency_manager.py` — JSON persistence without locking
**Location:** `idempotency_manager.py:87–102`
**Severity:** MEDIUM

```python
def _persist_to_disk(self) -> None:
    with open(self._persist_path, "w") as f:  # ← No file locking
        json.dump(data, f)
```

Multiple `IdempotencyManager` instances (or crashes during write) can corrupt the JSON file. Also, the file is written on every `check_and_mark()` call, which could be a bottleneck.

**Fix:** Use atomic write (write to temp file, then rename), or batch persistence with a debounce timer.

#### [MEDIUM] `idempotency_manager.py` — Persistence file in `/tmp`
**Location:** `idempotency_manager.py:78–85`
**Severity:** MEDIUM

```python
except Exception:
    base = Path("/tmp")  # ← Fallback to /tmp
```

If `PathResolver.get_runtime_dir()` fails, the persistence file goes to `/tmp`, which may be cleared on reboot, defeating the purpose of persistence across restarts.

**Fix:** Raise the exception or use a safer fallback path under the project directory.

#### [LOW] `energy_ledger.py` — Duplicate index definitions
**Location:** `energy_ledger.py:175–181`
**Severity:** LOW

```python
CREATE INDEX IF NOT EXISTS idx_ledger_composite ON eu_ledger(agent_id, id DESC);
CREATE INDEX IF NOT EXISTS idx_transactions_agent_id ON eu_ledger(agent_id);   # ← Duplicate of part of composite
CREATE INDEX IF NOT EXISTS idx_transactions_timestamp ON eu_ledger(timestamp); # ← Duplicate of line 177
CREATE INDEX IF NOT EXISTS idx_transactions_agent_time ON eu_ledger(agent_id, timestamp); # ← Similar to composite
```

Four indexes where fewer would suffice. The composite index on `(agent_id, id DESC)` plus timestamp index overlap with the other three.

#### [LOW] `idempotency_manager.py` — `_restore_from_disk` rebuilds OrderedDict
**Location:** `idempotency_manager.py:104–124`
**Severity:** LOW

```python
for key, rec_data in data.items():
    if rec_data["processed_at"] >= cutoff:
        self._cache[key] = IdempotentRecord(**rec_data)  # ← Inserted in dict iteration order
```

The `OrderedDict` insertion order is preserved from the JSON, but `_persist_to_disk` serializes from the `OrderedDict` — so LRU order should survive. However, the logic depends on Python 3.7+ dict ordering guarantee. Works, but implicit.

#### [LOW] `energy_ledger.py` — `_PersistentConn.__getattr__` proxy
**Location:** `energy_ledger.py:78–79`
**Severity:** LOW

```python
def __getattr__(self, name: str) -> Any:
    return getattr(self._conn, name)
```

Proxy pattern works but bypasses type checking. Should be typed as `Protocol` or use `__getattribute__` with explicit delegation.

### 2.4 Documentation Debt

| Item | Location | Severity | Description |
|------|----------|----------|-------------|
| Duplicate docstring header | `energy_ledger.py:1–52` | LOW | Two separate YAML frontmatter blocks at top of file |
| Missing docstring | `energy_ledger.py:410` — `_record_debit` | MEDIUM | Internal method with no docstring |
| Missing docstring | `energy_ledger.py:470` — `_handle_balance` | MEDIUM | Internal method with no docstring |
| Missing docstring | `energy_ledger.py:607` — `_parse_memo_field` | MEDIUM | Helper function with no docstring |
| Unclear return | `energy_ledger.py:481` — `get_all_balances` | LOW | Docstring says "best-effort snapshot" but doesn't explain limitations |
| Missing docstring | `idempotency_manager.py:181` — `_make_key` | MEDIUM | Security-relevant hashing function with no docstring |
| Missing docstring | `idempotency_manager.py:188` — `_cleanup_expired` | MEDIUM | Internal method with no docstring |

---

## Module 3: D-Excretion

### 3.1 Files Reviewed
- `organs/D-Excretion/organs/distilled_knowledge_store.py` (402 lines)
- `organs/D-Excretion/organs/memory_excretion_bridge.py` (367 lines)
- `organs/D-Excretion/organs/knowledge_query_api.py` (123 lines)

### 3.2 Architecture Assessment

#### Strengths
- **Singleton with lock**: `DistilledKnowledgeStore` uses `_lock: Lock` class variable — correct thread-safety pattern
- **Refback mechanism**: High-quality patterns can flow back to D-Memory, creating a knowledge cycle
- **Quality tiers**: Explicit HIGH/MEDIUM/LOW/UNKNOWN quality classification with different retention policies
- **Cleanup strategy**: `cleanup_old_entries()` preserves high-value patterns while pruning low-value old data
- **Event-driven**: Subscribes to `MEMORY_FORGOTTEN` events from EventBus — loose coupling with D-Memory

### 3.3 Technical Debt Items

#### [MEDIUM] `distilled_knowledge_store.py` — Singleton pattern with shared mutable state
**Location:** `distilled_knowledge_store.py:67–75`
**Severity:** MEDIUM

```python
class DistilledKnowledgeStore:
    _instance: DistilledKnowledgeStore | None = None
    _lock: Lock = Lock()  # ← Class variable shared across ALL instances

    def __new__(cls, db_path: Path | None = None) -> DistilledKnowledgeStore:
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init(db_path)
            return cls._instance
```

**Issues:**
1. `_init(db_path)` is called only once — subsequent calls with different `db_path` are silently ignored
2. Class-level `_lock = Lock()` means all instances share one lock — correct but implicit
3. The singleton pattern makes testing difficult — no way to create isolated instances
4. `_shared_conn` is per-instance after `_init()`, but `_instance` is class-level, so `__new__` returning the same instance means `_shared_conn` persists correctly. However, the pattern is fragile.

**Fix:** Document the singleton behavior clearly, or use a factory pattern with explicit instance management.

#### [MEDIUM] `memory_excretion_bridge.py` — Double import of HoloMemory
**Location:** `memory_excretion_bridge.py:140–162`
**Severity:** MEDIUM

```python
def _load_memory_for_distillation(self, memory_key: str) -> dict | None:
    # Try to get from HoloMemory first
    try:
        from organs.D_Memory.organs.holo_memory import HoloMemory  # ← First import
        holo = HoloMemory()
        ...
    except (...):
        pass

    # Fallback: try to get from LTM tombstone or archive
    try:
        from organs.D_Memory.organs.holo_memory import HoloMemory  # ← Second import (duplicate)
        holo = HoloMemory()  # ← Creates second instance!
```

Both imports try to create a `HoloMemory()` instance, but `HoloMemory` itself uses a global `_ledger_proxy` pattern internally (checking for singleton). The double import is harmless but redundant and creates confusion.

**Fix:** Factor out the HoloMemory import and instance creation to a helper method.

#### [MEDIUM] `distilled_knowledge_store.py` — `_get_connection` reuse pattern
**Location:** `distilled_knowledge_store.py:94–99`
**Severity:** MEDIUM

```python
def _get_connection(self) -> Connection:
    if self._shared_conn is None:
        self._shared_conn = sqlite3.connect(...)
    return self._shared_conn  # ← Returns same connection forever
```

The shared connection is never closed or renewed. If the connection becomes stale (e.g., after a database upgrade), there's no recovery mechanism. Also, `check_same_thread=False` is set at connection creation, which enables cross-thread usage but requires external locking (provided by `_conn_lock`).

**Fix:** Add a connection health check or periodically renew the connection.

#### [MEDIUM] `memory_excretion_bridge.py` — `_extract_patterns` is trivially shallow
**Location:** `memory_excretion_bridge.py:166–194`
**Severity:** MEDIUM

```python
def _extract_patterns(self, memory_content: dict, memory_key: str) -> list[dict]:
    # ...
    if isinstance(value, str) and len(value) > 10:
        pattern = {
            "source_key": memory_key,
            "importance": importance,
            "content_hash": hashlib.sha256(...),
            "preview": value[:100],
        }
        patterns.append(pattern)
```

The pattern extraction is a single-pass string hash + truncation. There's no actual NLP, summarization, or structural pattern detection. The comment "in production, use more sophisticated methods" is an acknowledged TODO.

**Fix:** This is a known limitation — document it explicitly in the class docstring.

#### [LOW] `knowledge_query_api.py` — `query_patterns` pagination inefficiency
**Location:** `knowledge_query_api.py:39–84`
**Severity:** LOW

```python
# Gets patterns by quality tier, then slices:
for q in [HIGH, MEDIUM, LOW]:
    patterns.extend(self._store.get_patterns_by_quality(q, limit=limit + offset))
# Then filters and slices:
for p in patterns[offset:]:  # ← Applies offset AFTER fetching all quality tiers
```

The offset is applied after fetching all tiers, meaning if `offset=50`, the code fetches up to 150 patterns (50 from each tier) and then discards the first 50. This is wasteful for large offsets.

**Fix:** Accumulate patterns from each tier until the offset is satisfied, then start collecting.

#### [LOW] `distilled_knowledge_store.py` — `_row_to_pattern` positional index access
**Location:** `distilled_knowledge_store.py:278–294`
**Severity:** LOW

```python
def _row_to_pattern(self, row: tuple) -> DistilledPattern:
    return DistilledPattern(
        pattern_id=row[0],      # ← Positional access
        source_key=row[1],
        ...
    )
```

Uses positional tuple indexing instead of named column access (`row["column_name"]`). Fragile if the SQL query column order changes.

**Fix:** Use `row["column_name"]` style for clarity and safety.

### 3.4 Documentation Debt

| Item | Location | Severity | Description |
|------|----------|----------|-------------|
| Missing docstring | `distilled_knowledge_store.py:64` — `DistilledKnowledgeStore` | MEDIUM | Class has no docstring — critical for understanding the singleton pattern |
| Missing docstring | `distilled_knowledge_store.py:77` — `_init` | MEDIUM | Internal init method with no docstring |
| Missing docstring | `distilled_knowledge_store.py:90` — `_get_default_db_path` | MEDIUM | Publicly relevant path method with no docstring |
| Missing docstring | `distilled_knowledge_store.py:94` — `_get_connection` | MEDIUM | Connection management with no docstring |
| Missing docstring | `distilled_knowledge_store.py:163` — `store_pattern` | LOW | Return type not documented |
| Missing docstring | `distilled_knowledge_store.py:278` — `_row_to_pattern` | MEDIUM | Internal helper with no docstring |
| Missing docstring | `memory_excretion_bridge.py:37` — `__init__` | MEDIUM | Config parameters not documented |
| Missing docstring | `memory_excretion_bridge.py:91` — `_trigger_distillation` | MEDIUM | Complex async pipeline with minimal docstring |
| Missing docstring | `memory_excretion_bridge.py:136` — `_load_memory_for_distillation` | MEDIUM | Has docstring but incomplete |
| Missing docstring | `memory_excretion_bridge.py:166` — `_extract_patterns` | MEDIUM | Acknowledged as simplistic, needs documentation |
| Missing docstring | `memory_excretion_bridge.py:196` — `_store_distilled_knowledge` | MEDIUM | Complex orchestration with no docstring |
| Missing docstring | `memory_excretion_bridge.py:252` — `_calculate_quality` | MEDIUM | Threshold-based logic with no docstring |
| Missing docstring | `memory_excretion_bridge.py:262` — `_try_refback` | MEDIUM | Important cycle-closing method with no docstring |
| Missing docstring | `memory_excretion_bridge.py:295` — `_get_holo_memory` | MEDIUM | Instance retrieval with no docstring |
| Missing docstring | `knowledge_query_api.py:33` — `KnowledgeQueryAPI` | MEDIUM | Class with no docstring |
| Missing docstring | `knowledge_query_api.py:39` — `query_patterns` | MEDIUM | Complex multi-filter query with minimal docstring |
| Missing docstring | `knowledge_query_api.py:86` — `get_pattern` | LOW | Single method with no docstring |

---

## Cross-Cutting Issues

### Concurrency & Thread Safety
1. **[CRITICAL]** `holo_memory.py:779` — `semantic_search()` reads without `_wm_lock`
2. **[MEDIUM]** `distilled_knowledge_store.py:94` — Shared `_shared_conn` with `check_same_thread=False` relies on external `_conn_lock`
3. **[MEDIUM]** `idempotency_manager.py:87` — JSON persistence without file locking

### Singleton Anti-Patterns
1. **[HIGH]** `holo_memory.py:587` — `consolidate()` defined twice (silent overwrite)
2. **[MEDIUM]** `distilled_knowledge_store.py:67` — Singleton with hard-to-test internals
3. **[MEDIUM]** `energy_ledger.py:615` — Module-level singleton proxy with unclear lifecycle

### Schema Evolution
1. **[MEDIUM]** `energy_ledger.py:542` — LLM cost tracking via memo string parsing
2. **[MEDIUM]** `triple_store.py` — All schema migrations use `ALTER TABLE ADD COLUMN` (no rollback path)

### Cache Management
1. **[HIGH]** `triple_store.py` — Unbounded `_vc_cache` and `_edge_cache`
2. **[HIGH]** `triple_store.py:32` — Small `lru_cache(maxsize=1024)` for JSON parsing

---

## Recommendations Summary

### Immediate (Before Next Release)
1. **Fix CRITICAL thread safety issue** in `semantic_search()` — add `_wm_lock` protection
2. **Fix FTS5 SQL bug** in `triple_store.py:545` — change `fact_triples_fts` to `fts` alias
3. **Remove duplicate `consolidate()`** method in `holo_memory.py:340-346`
4. **Fix health check data pollution** in `fact_graph_health_monitor.py` — delete test triples

### Short-Term (1-2 Sprints)
5. **Extract magic numbers** to named constants (900000, 0.5, 0.4, etc.)
6. **Add vector indexing** to `semantic_search()` — consider FAISS or sqlite-vss
7. **Batch SELECT** in `triple_store.py:add_facts()` — N+1 query pattern
8. **WAL journal mode** in `holo_memory.py` — better concurrent performance
9. **Fix `forget()`** in `holo_memory.py` — add tombstone for explicit deletes
10. **Add dedicated columns** to `eu_ledger` for LLM cost tracking (replacing memo parsing)

### Medium-Term
11. **Document all undocumented public/internal methods** — target: 100% coverage
12. **Add connection health checks** to `DistilledKnowledgeStore._get_connection()`
13. **Atomic file writes** for idempotency manager persistence
14. **Replace magic numbers** with configuration constants throughout
15. **Add proper type annotations** for `storage`, `vc_cache`, `edge_cache` parameters

### Documentation Debt Remediation
- Add docstrings to all class-level `__init__` methods
- Document the singleton patterns in `DistilledKnowledgeStore` and `EnergyLedger`
- Add inline comments explaining non-obvious algorithms (CRDT merge, entropy calculation)
- Document known limitations (e.g., `memory_excretion_bridge._extract_patterns`)

---

## Appendix: File-to-Issue Map

| File | Line(s) | Severity | Issue |
|------|---------|----------|-------|
| `holo_memory.py` | 779–833 | CRITICAL | `semantic_search()` thread safety + O(n) loading |
| `holo_memory.py` | 340–346, 587–601 | MEDIUM | Duplicate `consolidate()` definition |
| `holo_memory.py` | 425–443 | MEDIUM | `forget()` missing tombstone |
| `holo_memory.py` | 473, 660 | HIGH | Magic number 900000 |
| `holo_memory.py` | 197 | MEDIUM | `journal_mode=DELETE` instead of WAL |
| `holo_memory.py` | 135–151 | MEDIUM | Health check test data pollution |
| `triple_store.py` | 545 | HIGH | FTS5 query wrong table reference |
| `triple_store.py` | 142–146 | HIGH | Unbounded caches |
| `triple_store.py` | 228–234 | MEDIUM | N+1 query in batch insert |
| `energy_ledger.py` | 615–639 | MEDIUM | Global singleton lifecycle |
| `energy_ledger.py` | 542–604 | MEDIUM | Memo string parsing for LLM costs |
| `energy_ledger.py` | 175–181 | LOW | Redundant indexes |
| `idempotency_manager.py` | 87–102 | MEDIUM | JSON persistence without locking |
| `idempotency_manager.py` | 78–85 | MEDIUM | Fallback to /tmp for persistence |
| `distilled_knowledge_store.py` | 67–75 | MEDIUM | Singleton with hidden state |
| `distilled_knowledge_store.py` | 94–99 | MEDIUM | Shared connection without health check |
| `memory_excretion_bridge.py` | 140–162 | MEDIUM | Double import of HoloMemory |
| `memory_excretion_bridge.py` | 166–194 | MEDIUM | Trivially shallow pattern extraction |
| `knowledge_query_api.py` | 39–84 | LOW | Inefficient pagination |
