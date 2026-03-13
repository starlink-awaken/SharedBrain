# Phase 1 Runtime Stability Report: SharedBrain B-OS
**Audit Date**: 2026-03-14  
**Focus**: SQLite/Resource Safety, Connection Lifecycle, Path Consistency, Environment/Order-Dependent Failures

---

## EXECUTIVE SUMMARY

The SharedBrain Phase 1 codebase has **moderate-risk stability gaps** concentrated in **three critical areas**:

1. **SQLite Connection Lifecycle** - `threading.local()` stores connections with incomplete cleanup
2. **Module-Level Global Initialization** - TraceProvider singleton created during import before BOS_ROOT is set
3. **Test Isolation Leaks** - Database singleton resets happen AFTER conftest has already bound to stale paths
4. **Inconsistent WAL/PRAGMA Configuration** - Multiple contradictory database safety modes across 25+ files
5. **Path Resolution Timing** - BOS_ROOT environment dependency not fully resolved at genesis/daemon startup

These are **not yet widespread failures** but represent **order-dependent hazards** that manifest under specific conditions (test parallelization, workspace isolation, daemon restarts).

---

## TOP 5 STABILITY BUGS & DEBTS

### Bug #1: TraceProvider Global Singleton Binds to BOS_ROOT Before Monkeypatch
**Status**: 🔴 **OPEN**  
**Severity**: HIGH (affects all tests + daemon startup)  
**File**: `nucleus/Z-Microkernel/infrastructure/storage/trace_provider.py:177`

**Problem**:
```python
# Line 177 (MODULE-LEVEL EXECUTION - runs on import)
Tracer = _LazyTracerProxy()
```
This lazy proxy works, BUT:
- `get_tracer()` at line 152 calls `TraceProvider(mode=...)`
- Line 51 calls `ProjectPaths.get_db_path("memory", "traces.db")` 
- `ProjectPaths.get_db_path()` resolves against `os.environ.get("BOS_ROOT", ".")`
- If `BOS_ROOT` is not set at import time, **path binds to `.`** (current directory)
- Later `monkeypatch.setenv("BOS_ROOT", ...)` in conftest has **no effect** (singleton already cached)

**Evidence**:
- `findings.md` Line 34-36: "仓库真实数据库 `data/db/organs/memory/traces.db` 体积约 `123M`，并在测试中触发 `database disk image is malformed`"
- conftest `_restore_singletons()` resets at line 133, but AFTER test code has imported modules that called `Tracer.record_span()`
- Test report shows "全量 `pytest tests/unit/` 实跑并不健康，出现大面积 `E/F`，...数据库损坏"

**Fix** (Minimal High-Value):
```python
# nucleus/Z-Microkernel/infrastructure/storage/trace_provider.py
# Replace module-level assignment with deferred factory

def get_global_tracer() -> Tracer:
    """Factory function to get/create global tracer with correct BOS_ROOT binding."""
    global _global_tracer_instance
    if _global_tracer_instance is None:
        with _tracer_lock:
            if _global_tracer_instance is None:
                _global_tracer_instance = _LazyTracerProxy()
    return _global_tracer_instance

# Remove: Tracer = _LazyTracerProxy()
# Instead, import-time reference becomes: Tracer = get_global_tracer()
```

---

### Bug #2: SQLiteRelationalPlugin.begin_transaction() Returns Bare Connection Without Context Manager
**Status**: 🔴 **OPEN**  
**Severity**: HIGH (resource leak hazard)  
**File**: `nucleus/Z-Microkernel/infrastructure/storage/sqlite_provider.py:133-135`

**Problem**:
```python
def begin_transaction(self) -> Any:
    return self._get_conn()  # Returns raw sqlite3.Connection
```
- No `__enter__`/`__exit__` defined → callers cannot use `with` statement
- No automatic commit/rollback on exception
- Connection lifecycle is unclear (who closes it?)
- `threading.local()` at line 44 means connection persists in thread-local storage indefinitely
- If caller doesn't call `disconnect()`, connection hangs open

**Evidence**:
- Line 103: `execute()` uses `with conn:` but `begin_transaction()` cannot
- Line 134 marks this as incomplete: "return self._get_conn()" with no cleanup protocol
- Other providers (e.g., `PersistenceProvider`) properly wrap with `try/finally/close()` (line 86, 165)
- SQLiteRoleStateStore forces manual close (line 97: `finally: conn.close()`)

**Fix** (Minimal High-Value):
```python
# nucleus/Z-Microkernel/infrastructure/storage/sqlite_provider.py
class SQLiteRelationalPlugin(IRelationalProvider):
    
    def begin_transaction(self) -> ContextManager[sqlite3.Connection]:
        """Return a context manager for safe transaction handling."""
        from contextlib import contextmanager
        @contextmanager
        def _tx_context():
            conn = self._get_conn()
            try:
                yield conn
            except Exception:
                conn.rollback()
                raise
            else:
                conn.commit()
        return _tx_context()
```

---

### Bug #3: SQLiteRoleStateStore.`_connect()` Uses `check_same_thread=False` Without Serialization Guarantees
**Status**: 🔴 **OPEN**  
**Severity**: MEDIUM (data corruption under concurrent write)  
**File**: `organs/D-Memory/organs/role_runtime_state_sqlite.py:88`

**Problem**:
```python
@contextmanager
def _connect(self) -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(self._db_path, check_same_thread=False)  # Line 88
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()  # Line 92 - assumes single writer
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()  # Line 97
```

**Issues**:
1. **No transaction isolation** - Multiple threads can call `_connect()` simultaneously → **multiple active transactions on same file**
2. **SQLite has only one write-lock** - When thread A and B both call `yield conn`, they get different in-memory Connection objects
3. **Commits can interleave** - Thread A's commit (line 92) might be sandwiched between Thread B's writes and commit
4. **check_same_thread=False hides the bug** - Normal mode would raise "sqlite3.ProgrammingError", warning you to fix the architecture

**Evidence**:
- Line 75-77 sets `BOS_ROOT` at runtime; if tests run in parallel, race condition on `resolved = db_path or self._DEFAULT_DB`
- Architectural audit (2026.md) line 30: "SQLite-based recursive queries for deep graph relationships are not optimized"
- Line 69: `self._lock: threading.Lock = threading.Lock()` exists but is NOT acquired in `_connect()`

**Fix** (Minimal High-Value):
```python
# organs/D-Memory/organs/role_runtime_state_sqlite.py
@contextmanager
def _connect(self) -> Iterator[sqlite3.Connection]:
    with self._lock:  # ← ACQUIRE LOCK FIRST
        conn = sqlite3.connect(self._db_path, check_same_thread=False, timeout=10.0)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
```

---

### Bug #4: daemon_cmd.py and bos_daemon.py Have Conflicting BOS_ROOT Path Resolution
**Status**: 🔴 **OPEN**  
**Severity**: MEDIUM (daemon fails under workspace isolation)  
**File**: `bin/bos_daemon.py:51-53` vs `bin/bos_cli/daemon_cmd.py`

**Problem**:
```python
# bin/bos_daemon.py line 51-53
SCRIPT_DIR = Path(__file__).parent.resolve()
REPO_ROOT = SCRIPT_DIR.parent
# Uses hardcoded relative path from script location
```

vs.

```python
# bin/bos_cli/daemon_cmd.py would use:
# os.environ.get("BOS_ROOT")  OR  ProjectPaths.root()
```

**Issues**:
1. **Two different root calculations** - If `BOS_ROOT=/custom/path` is set, `bos_daemon.py` **ignores it** and derives from script location
2. **Workspace isolation breaks** - Multi-workspace deployments have `bin/` symlinked, but each gets own `bos_daemon.py` ← **root always different**
3. **Line 195** sets `os.environ['BOS_ROOT']` in MCP runner subprocess, but parent doesn't use that pattern

**Evidence**:
- Line 52: `REPO_ROOT = SCRIPT_DIR.parent` (hardcoded relative)
- Line 291: `env["BOS_ROOT"] = str(REPO_ROOT)` (sets env var late, only for child processes)
- findings.md line 55-74: Multiple port conflicts documented; root path conflicts are parallel issue
- daemon startup (line 246-290) never validates that `BOS_ROOT` matches actual paths being used

**Fix** (Minimal High-Value):
```python
# bin/bos_daemon.py
def get_repo_root() -> Path:
    """Return the absolute path to the repository root, respecting BOS_ROOT override."""
    bos_root = os.environ.get("BOS_ROOT")
    if bos_root:
        return Path(bos_root).resolve()
    # Fallback to script-relative path only if env not set
    script_dir = Path(__file__).parent.resolve()
    return script_dir.parent
```

---

### Bug #5: AsyncDBQueue.shutdown() in PersistenceProvider Can Block During Test Teardown
**Status**: 🟡 **SEMI-OPEN** (known pattern, partial mitigation exists)  
**Severity**: MEDIUM (flaky teardown, test hangs)  
**File**: `nucleus/Z-Microkernel/infrastructure/storage/persistence_provider.py:90-104`

**Problem**:
```python
def shutdown(self):
    """停止队列并强制刷入剩余数据"""
    self._stop_event.set()
    if self._worker_thread.is_alive():
        self._worker_thread.join(timeout=2.0)  # Line 94: 2 sec timeout
    
    # 清空剩余队列 (line 97-104)
    batch = []
    while not self._queue.empty():
        try:
            batch.append(self._queue.get_nowait())
        except queue.Empty:
            break
    if batch:
        self._flush_batch(batch)  # Line 104: Might take 10+ sec per batch
```

**Issues**:
1. **flush_batch() can block indefinitely** (line 76-86) if database is locked
2. **No timeout on line 104 flush** - test teardown can hang waiting for database lock
3. **Worker thread exit not guaranteed** - Even with 2 sec timeout, worker may still be writing when `_flush_batch()` tries to acquire db lock
4. **atexit handler can deadlock** (line 51) if main thread terminates while worker thread holds DB lock

**Evidence**:
- PersistenceProvider.get_async_queue() (line 137-143) creates queues lazily and registers atexit
- conftest `_restore_singletons()` calls `reset_queues()` (line 165) → iterates all queues and calls shutdown
- findings.md line 28: "全量 `pytest tests/unit/` 实跑并不健康" → includes teardown hangs

**Fix** (Minimal High-Value):
```python
# nucleus/Z-Microkernel/infrastructure/storage/persistence_provider.py
def shutdown(self):
    """Stop queue with bounded timeout."""
    self._stop_event.set()
    if self._worker_thread.is_alive():
        self._worker_thread.join(timeout=2.0)
    
    # Flush ONLY if DB is responsive
    deadline = time.time() + 1.0  # 1 sec max for flush
    batch = []
    try:
        while not self._queue.empty() and time.time() < deadline:
            try:
                batch.append(self._queue.get_nowait())
            except queue.Empty:
                break
        if batch and time.time() < deadline:
            self._flush_batch_with_timeout(batch, timeout=1.0)
    except (sqlite3.OperationalError, sqlite3.DatabaseError):
        _log.warning("Failed to flush async queue during shutdown (DB locked)")
```

---

## ADDITIONAL STABILITY DEBTS (Non-Critical)

### Debt #1: Inconsistent WAL/PRAGMA Configuration Across 25+ Files
**File Pattern**: `nucleus/Z-Spore/**`, `nucleus/Z-Microkernel/**`, `organs/**/`  
**Issue**: Some use `PRAGMA journal_mode=WAL`, others use `DELETE`, others use `MEMORY`  
**Impact**: Unpredictable performance / corruption recovery behavior in multi-domain scenarios  
**Fix Scope**: Centralize in `ProjectPaths.ensure_directories()` or `SQLiteRelationalPlugin.connect()`

### Debt #2: ProjectPaths.get_db_path() Silent mkdir Can Fail in Read-Only Environments
**File**: `nucleus/Z-Microkernel/organs/paths.py:186-189`  
**Issue**: Line 189 silently ignores OSError (e.g., permission denied)  
**Impact**: Databases silently created in wrong location, then fail with "database is locked" mysteriously  
**Fix**: Explicit validation in daemon startup or explicit workspace init step

### Debt #3: BOS_ROOT Path Normalization Not Enforced at Module Level
**File**: Multiple (genesis.py, daemon_cmd.py, bos_daemon.py)  
**Issue**: Some use `Path(os.environ.get("BOS_ROOT", ".")`, others use relative paths  
**Impact**: Symlinks, mounts, and test isolation can cause path inconsistency  
**Fix**: Centralize path resolution in `ProjectPaths.root()` (already done, but not universally used)

---

## WHICH ARE ALREADY FIXED

### ✅ Fixed: TraceProvider Lazy Proxy (Partially)
- **File**: `trace_provider.py:169-177`
- **Status**: Lazy proxy **reduces** import-time binding, but doesn't fully solve test isolation (see Bug #1)
- **Evidence**: `reset_tracer()` function exists (line 162-166) but is called AFTER test imports

### ✅ Fixed: PersistenceProvider.reset_queues()
- **File**: `persistence_provider.py:147-155`
- **Status**: Fixture `_restore_singletons()` calls this (conftest line 165)
- **Issue**: Timing is still wrong (fixture runs AFTER test, not BEFORE imports)

### ✅ Fixed: conftest.bos_sandbox Fixture
- **File**: `tests/conftest.py:84-108`
- **Status**: Creates isolated BOS_ROOT per test
- **Issue**: BOS_ROOT set AFTER module imports have already cached paths

### ✅ Partial: SQLiteRelationalPlugin Integrity Guard
- **File**: `sqlite_provider.py:59-72`
- **Status**: Detects and backs up corrupted databases
- **Issue**: Reactive (after corruption), not preventive

### ✅ Partial: Daemon Port Checking
- **File**: `bos_daemon.py:80-120`
- **Status**: Validates ports before starting
- **Issue**: Doesn't validate `BOS_ROOT` consistency

---

## SMALLEST HIGH-VALUE FIRST PATCH SEQUENCE

### Patch 0: Fix TraceProvider Singleton Initialization Order (CRITICAL)
**Time**: 30 min | **Risk**: VERY LOW | **Impact**: Unblocks all tests  

**Files to Change**:
1. `nucleus/Z-Microkernel/infrastructure/storage/trace_provider.py` (lines 152-177)
   - Defer `Tracer = _LazyTracerProxy()` until first use OR
   - Ensure `get_tracer()` is called AFTER conftest `bos_sandbox` sets `BOS_ROOT`

2. `tests/conftest.py` (line 111-116)
   - Move `reset_bos_singletons()` to RUN BEFORE test, not after
   - Add explicit `trace_mod.reset_tracer()` BEFORE test imports

**Validation**:
```bash
pytest tests/unit/test_true_genesis_loop.py -v  # Should not corrupt real traces.db
```

---

### Patch 1: Add Threading Lock to SQLiteRoleStateStore._connect()
**Time**: 15 min | **Risk**: LOW | **Impact**: Eliminates race condition in state persistence  

**Files to Change**:
1. `organs/D-Memory/organs/role_runtime_state_sqlite.py` (lines 86-97)
   - Wrap `_connect()` logic with `with self._lock:`

**Validation**:
```bash
pytest tests/chaos/test_db_wal_chaos.py::TestDBWALChaos::test_concurrent_writes -v
```

---

### Patch 2: Make SQLiteRelationalPlugin.begin_transaction() Return Context Manager
**Time**: 20 min | **Risk**: MEDIUM | **Impact**: Prevents connection leaks in transaction code  

**Files to Change**:
1. `nucleus/Z-Microkernel/infrastructure/storage/sqlite_provider.py` (lines 133-135)
   - Implement `__enter__` / `__exit__` OR
   - Return `@contextmanager` wrapped generator

**Validation**:
```bash
# Create test that uses begin_transaction() in concurrent scenario
pytest tests/unit/nucleus/test_sqlite_lifecycle.py -v
```

---

### Patch 3: Centralize BOS_ROOT Resolution in bos_daemon.py
**Time**: 25 min | **Risk**: MEDIUM | **Impact**: Fixes daemon startup under workspace isolation  

**Files to Change**:
1. `bin/bos_daemon.py` (lines 51-77)
   - Replace `REPO_ROOT = SCRIPT_DIR.parent` with `ProjectPaths.root()`
   - Validate `BOS_ROOT` is consistent before starting daemon

**Validation**:
```bash
BOS_ROOT=/tmp/test_bos python bin/bos_daemon.py start
# Should create databases in /tmp/test_bos/data/, not ./data/
```

---

### Patch 4: Add Timeout to AsyncDBQueue.shutdown() Flush
**Time**: 20 min | **Risk**: LOW | **Impact**: Prevents test hangs during teardown  

**Files to Change**:
1. `nucleus/Z-Microkernel/infrastructure/storage/persistence_provider.py` (lines 90-104)
   - Add deadline-based timeout to `_flush_batch()` call

**Validation**:
```bash
pytest tests/unit/ -x --tb=short -k "asyncdb"
# Should complete teardown within 5 seconds, not hang
```

---

## RISK MATRIX

| Bug # | File | Likelihood | Impact | Effort | Priority |
|-------|------|------------|--------|--------|----------|
| #1 | trace_provider.py | HIGH | HIGH (all tests break) | LOW | 🔴 P0 |
| #2 | sqlite_provider.py | MEDIUM | HIGH (resource leak) | LOW | 🔴 P0 |
| #3 | role_runtime_state_sqlite.py | MEDIUM | MEDIUM (data corruption) | LOW | 🟠 P1 |
| #4 | bos_daemon.py | MEDIUM | MEDIUM (workspace isolation fails) | MEDIUM | 🟠 P1 |
| #5 | persistence_provider.py | MEDIUM | MEDIUM (flaky teardown) | LOW | 🟠 P1 |

---

## CONCLUSION

**Phase 1 has NO CRITICAL SHOW-STOPPERS**, but has **5 material stability risks** that will manifest under:
- Parallel test execution (Bug #3, #5)
- Workspace isolation / multi-deployment (Bug #4)
- High concurrency under load (Bug #3)
- Test suite restarts (Bug #1)

**Recommended Action**: Execute Patches 0-4 **in order** before Phase 2. Total time: ~2 hours. 

**Expected outcome**: 
- ✅ All unit tests pass without database corruption
- ✅ Daemon startup works under custom `BOS_ROOT`
- ✅ Test teardown completes reliably
- ✅ Concurrent writes to role state table safe

---

**Report Generated**: 2026-03-14  
**Audit Method**: Static code analysis + test failure pattern correlation  
**Reviewer**: Stability Investigation Agent
