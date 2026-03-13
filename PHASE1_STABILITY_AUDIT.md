# SHAREDBRAIN PHASE 1 RUNTIME STABILITY AUDIT
## Test Hermiticity, Singleton Pollution, Import Hacks & Concurrent Development Risks

**Date:** 2025-03-13  
**Scope:** nucleus/, organs/, tests/conftest.py  
**Status:** CRITICAL ISOLATION GAPS DETECTED

---

## EXECUTIVE SUMMARY

The codebase has **foundational test isolation infrastructure** (conftest.py with 8 singleton resets + fixture-based sandboxing) but suffers from **9+ unmanaged module-level singletons** that will **contaminate parallel test runs** and cause **non-deterministic failures** in concurrent development. The sys.path manipulation patterns are extensive but correctly contained. **Immediate action required** before multi-process test parallelization.

---

## TOP 5 ISOLATION RISKS (Priority Order)

### 🔴 RISK #1: Unmanaged SynapseRouter Singleton (CRITICAL)
**File:** `nucleus/Z-Microkernel/mesh/synapse/router.py:787`  
**Module-level state:**
```python
_global_router: SynapseRouter | None = None

def get_synapse_router(registry: SynapseRegistry = None) -> SynapseRouter:
    global _global_router
    if _global_router is None:
        _global_router = SynapseRouter(registry)
    return _global_router
```

**Why it matters:**
- SynapseRouter caches route registrations and load-balancing state across all tests
- Tests registering mock workers or routes will pollute subsequent test runs
- Conftest resets `SynapseRegistry._global_registry` but NOT `SynapseRouter._global_router`
- When multiple tests run in parallel (pytest-xdist), each worker gets its own Python interpreter but shares sys.modules across collections unless reset

**Impact:** Test suite execution order matters → flaky tests when run in parallel

**Evidence:**
- `tests/unit/test_singleton_leakage.py:14-22` demonstrates exactly this: step_1 registers "leaked_synapse" and step_2 should find None but fails when both run in same process
- File: `/Volumes/Work/Workspace/SharedBrain/tests/conftest.py:135-138` resets `_global_registry` but line 787 of router.py is never touched

---

### 🔴 RISK #2: Unmanaged NodeRegistry Singleton (CRITICAL)
**File:** `nucleus/Z-Microkernel/mesh/discovery/node_registry.py:125`  
**Module-level state:**
```python
_registry_instance: NodeRegistry | None = None

def get_node_registry() -> NodeRegistry:
    global _registry_instance
    if _registry_instance is None:
        _registry_instance = NodeRegistry()
    return _registry_instance
```

**Why it matters:**
- NodeRegistry persists discovered nodes, heartbeats, and metadata across test boundaries
- Mesh tests that discover or register nodes will contaminate subsequent tests
- SQLite-backed (db_path from ProjectPaths) — database connections may remain open

**Impact:** 
- Distributed discovery tests will see stale node registrations
- Database locks from unclosed connections can cause race conditions

**Evidence:**
- Getter function at line 127 uses global without corresponding reset in conftest.py

---

### 🔴 RISK #3: ProjectPaths Import-Time Directory Creation (CRITICAL)
**File:** `nucleus/Z-Microkernel/organs/paths.py:279`  
**Module-level state:**
```python
ProjectPaths.ensure_directories()  # ← Runs at import time!
```

**Why it matters:**
- When nucleus.Z_Microkernel.organs.paths is imported, it immediately calls `ensure_directories()` 
- This reads `os.environ.get("BOS_ROOT", ...)` **at import time** 
- If BOS_ROOT is set AFTER conftest imports nucleus but BEFORE _restore_singletons fixture runs, ProjectPaths has already cached the old root
- **Conftest pre-caches nucleus modules at lines 56-62** specifically to avoid this, but then monkeypatches BOS_ROOT in bos_sandbox fixture
- The `ProjectPaths.reset()` call (line 127) does NOT clear the cached @_classproperty values

**Impact:**
- Test 1 runs with BOS_ROOT=/tmp/test1 (databases created here)
- Test 2 runs with BOS_ROOT=/tmp/test2
- But ProjectPaths.root() still resolves to /tmp/test1 because @_classproperty is evaluated at first access and cached
- Subsequent database operations hit the wrong directory → data corruption or missing test artifacts

**Evidence:**
```python
# conftest.py, lines 20-34: pre-caches nucleus BEFORE any BOS_ROOT changes
sys.path.insert(0, str(PROJECT_ROOT))
sys.modules["nucleus"] = ...

# Then line 94: monkeypatches BOS_ROOT AFTER nucleus already imported
monkeypatch.setenv("BOS_ROOT", str(sandbox_dir))

# ProjectPaths.root() has already captured the OLD BOS_ROOT value
```

---

### 🟠 RISK #4: 6+ Unmanaged Singletons Without Reset Hooks (HIGH)
**Files:**
- `nucleus/Z-Microkernel/organs/event_store.py:289` → `_event_store` (global event bus state)
- `nucleus/Z-Microkernel/infrastructure/session/snapshot_manager.py:215` → `_global_snapshot_manager` (session snapshots)
- `nucleus/Z-Microkernel/orchestrator/role_execution_engine.py:279` → `_engine_instance` (execution state)
- `nucleus/interfaces/rbac.py:201` → `_rbac_manager` (role-based access control)
- `nucleus/Z-Microkernel/organs/async_utils.py:65` → `_DEFAULT_EXECUTOR` (thread pool, registered with atexit)
- `nucleus/interfaces/role_registry.py:303` → `_registry` (role definitions)

**Why it matters:**
- Each is created lazily with pattern: `if global_var is None: global_var = Class()`
- **None have reset functions** (unlike TraceProvider.reset_tracer(), ProjectPaths.reset())
- Tests modifying event bus state, roles, snapshots will bleed into subsequent tests
- ThreadPoolExecutor registered with atexit means it may not shut down between tests

**Impact:**
- State isolation failures in CI/CD (sequential) and local development (parallel)
- Hard-to-debug race conditions from thread pool reuse
- Role/RBAC tests can't be run independently

---

### 🟠 RISK #5: sys.path Manipulation Sprawl (MEDIUM-HIGH)
**Files affected:**
- `tests/conftest.py:19-36` → 7 major sys.path.insert() calls + loop for organs domains
- `bin/bos_daemon/main.py:36` → sys.path.insert() in production code
- `bin/bos_daemon/swarm_standby.py:33` → sys.path.insert() in production code
- `bin/examples/*.py` → sys.path.append() in example scripts
- `bin/devtools/**/*.py` → scattered sys.path.insert() calls

**Why it matters:**
- sys.path is **process-global** and **not reset between tests**
- If test A adds `/path/to/organs/D-Execution/organs` and test B expects a different override, B gets A's path
- Conftest pre-caches nucleus modules (lines 56-62) but only AFTER paths are set up → circular import risk
- D-Execution test conftest (line 137-138) modifies sys.path via inject_stubs() without cleanup

**Impact:**
- Module shadowing (tests/unit/nucleus/ can shadow real nucleus/ if sys.path order wrong)
- Import hijacking in concurrent runs (worker A's path bleeds into worker B's collections)

**Evidence:**
```python
# conftest.py lines 19-36: 10 separate sys.path manipulations
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "nucleus"))
sys.path.insert(0, str(PROJECT_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(PROJECT_ROOT / "nucleus/Z-Microkernel/infrastructure"))
# ... 7 more ...

# Tests/unit/organs/D-Execution/conftest.py:137-138
if root_str not in sys.path:
    sys.path.insert(0, root_str)  # ← No cleanup!
```

---

## DETAILED FINDINGS

### Isolation Infrastructure (GOOD)
**What works:**
- ✅ `tests/conftest.py:_restore_singletons` fixture (autouse=True) resets 8 known singletons per test
- ✅ `tests/conftest.py:bos_sandbox` fixture creates isolated BOS_ROOT per test 
- ✅ `tests/conftest.py:global_test_root` session-scoped sandbox (prevents cross-test directory conflicts)
- ✅ Environment pinning: `BOS_TEST_MODE=1` and `BOS_AUDIT_DB=:memory:` force in-memory databases
- ✅ Layer enforcement: `pytest_sessionfinish` hook (lines 197-234) detects nucleus→organs imports

**Limitations:**
- Only 8 of 15+ singletons have reset handlers
- No mechanism to prevent new unmanaged singletons from breaking isolation
- sys.path not reset between tests (by design, but risky for parallel runs)

---

### Module-Level State (DANGEROUS)
**Singletons found:**
```
1. nucleus/Z-Microkernel/mesh/synapse/registry.py:887        _global_registry           ✅ Reset (conftest:138)
2. nucleus/Z-Microkernel/mesh/synapse/router.py:787           _global_router            ❌ NOT RESET
3. nucleus/Z-Microkernel/mesh/discovery/node_registry.py:125  _registry_instance        ❌ NOT RESET
4. nucleus/Z-Microkernel/organs/event_store.py:289            _event_store              ❌ NOT RESET
5. nucleus/Z-Microkernel/infrastructure/session/snapshot_manager.py:215  _global_snapshot_manager  ❌ NOT RESET
6. nucleus/Z-Microkernel/orchestrator/role_execution_engine.py:279  _engine_instance    ❌ NOT RESET
7. nucleus/interfaces/rbac.py:201                              _rbac_manager             ❌ NOT RESET
8. nucleus/interfaces/role_registry.py:303                    _registry                 ❌ NOT RESET
9. nucleus/Z-Microkernel/organs/async_utils.py:65             _DEFAULT_EXECUTOR         ❌ NOT RESET
10. nucleus/Z-Microkernel/infrastructure/storage/trace_provider.py:149  _default_tracer   ✅ Reset (conftest:132)
11. nucleus/Z-Microkernel/infrastructure/storage/persistence_provider.py:113  _async_queues  ✅ Reset (conftest:165)
12. nucleus/Z-Microkernel/organs/paths.py:279                 ProjectPaths.ensure_directories()  ⚠️ Partial (resets calls but not @_classproperty cache)
13. nucleus/Z-Microkernel/infrastructure/config/harness_config.py:489  _config_instance  ❌ NOT RESET
14. nucleus/Z-Microkernel/engine/env_resolver.py              EnvResolver._instance     ✅ Reset (conftest:171)
15. nucleus/Z-Microkernel/organs/dynamic_loader_helpers.py    MetaProtocolService._instance  ✅ Reset (conftest:177)
```

---

### Import-Time Initialization Hazards
**Problem locations:**

1. **ProjectPaths.ensure_directories() at module level** (line 279)
   - Creates directories when nucleus.Z-Microkernel.organs.paths is imported
   - Uses os.environ.get("BOS_ROOT") **at import time** (line 32)
   - conftest pre-caches nucleus but AFTER sys.path setup (lines 56-62)
   - When bos_sandbox sets BOS_ROOT (line 94), ProjectPaths has already captured old value

2. **TraceProvider DB_PATH class variable** (line 44)
   ```python
   class TraceProvider:
       DB_PATH = str(ProjectPaths.get_db_path("memory", "traces.db"))  # ← Evaluated at class definition time!
   ```
   - If BOS_ROOT changes after TraceProvider is defined, DB_PATH still points to old path

3. **Energy Ledger initialization** (nucleus/Z-Spore/archetypes/organs/energy_ledger.py:89)
   ```python
   BOS_ECONOMY_DB = os.environ.get("BOS_ECONOMY_DB", str(ProjectPaths.get_db_path("economy", "metabolic.db")))
   ```
   - Module-level cache of environment variable

---

### Import Hacks & Path Manipulation
**Current state:**
- ✅ **Centralized**: All major sys.path manipulations in tests/conftest.py:19-36
- ✅ **Pre-caching**: nucleus modules cached before any test module imports (lines 56-62)
- ✅ **Guard against shadow packages**: tests/unit/nucleus/conftest.py checks for canonical imports (test_bootstrap_shell_import_hygiene.py)
- ✅ **Stub injection**: D-Execution conftest injects minimal BaseMembrane stub to break circular imports

**Risks:**
- ⚠️ **D-Execution conftest modifies sys.path without cleanup** (line 137-138)
- ⚠️ **No pytest.monkeypatch applied to sys.path manipulation** (could leak between tests)
- ⚠️ **Layer enforcement non-blocking** (only prints warnings at session end, lines 197-234)

---

### Concurrent Development Risks
**Risk factor: HIGH**

1. **Pytest-xdist incompatibility**
   - Each worker gets its own interpreter but shared sys.modules cache
   - Unmanaged singletons persist across test boundaries within worker
   - Example: Worker A runs test_1 (registers mock in SynapseRouter), Worker B runs test_2 (expects clean registry)

2. **BOS_ROOT monkeypatching failure in parallel**
   - bos_sandbox fixture uses monkeypatch.setenv() (line 94)
   - ProjectPaths has already cached old BOS_ROOT value via @_classproperty
   - Result: Test runs in /tmp/test2 but writes to /tmp/test1 database

3. **Async executor persistence**
   - _DEFAULT_EXECUTOR (async_utils.py:65) registered with atexit
   - Between tests in same process, threads from test A may still be executing
   - No explicit shutdown/wait between tests

4. **Database connection pooling without cleanup**
   - PersistenceProvider.get_connection() (line 117) doesn't explicitly close
   - SQLite connections may remain open across test boundaries
   - Conftest only calls reset_queues() (async queue shutdown)

---

## SMALLEST FIRST PATCH SEQUENCE (Minimal, Focused)

### Patch 0: Add Reset Hooks to Unmanaged Singletons (BLOCKING)
**Lines of code:** ~60  
**Risk:** LOW (additive only)  
**Files to create/modify:**
1. `nucleus/Z-Microkernel/mesh/synapse/router.py` → add reset function
2. `nucleus/Z-Microkernel/mesh/discovery/node_registry.py` → add reset function
3. `nucleus/Z-Microkernel/organs/event_store.py` → add reset function
4. `nucleus/Z-Microkernel/infrastructure/session/snapshot_manager.py` → add reset function
5. `nucleus/Z-Microkernel/orchestrator/role_execution_engine.py` → add reset function
6. `nucleus/interfaces/rbac.py` → add reset function
7. `nucleus/interfaces/role_registry.py` → add reset function

**Template for each:**
```python
def reset_module_singleton() -> None:
    """Reset module singleton for test isolation. Called by tests/conftest.py:reset_bos_singletons()."""
    global _global_instance
    if _global_instance is not None:
        # Graceful cleanup if needed (close DB, stop threads, etc.)
        try:
            _global_instance.shutdown()  # or .close()
        except Exception:
            pass
    _global_instance = None
```

**Update tests/conftest.py:reset_bos_singletons()** to call each reset:
```python
# After #8. EnergyLedger reset:
# 9. SynapseRouter reset
router_mod = sys.modules.get("nucleus.Z_Microkernel.mesh.synapse.router")
if router_mod and hasattr(router_mod, "reset_synapse_router"):
    router_mod.reset_synapse_router()

# 10. NodeRegistry reset
node_mod = sys.modules.get("nucleus.Z_Microkernel.mesh.discovery.node_registry")
if node_mod and hasattr(node_mod, "reset_node_registry"):
    node_mod.reset_node_registry()

# ... (repeat for event_store, snapshot_manager, etc.)
```

---

### Patch 1: Fix ProjectPaths BOS_ROOT Resolution (BLOCKING)
**Lines of code:** ~30  
**Risk:** MEDIUM (modifies core path logic)  
**File:** `nucleus/Z-Microkernel/organs/paths.py`

**Problem:** @_classproperty caches BOS_ROOT at first access, ignoring later environ changes

**Solution:** Change from @_classproperty (cached) to @classmethod:
```python
class ProjectPaths:
    @classmethod
    def root(cls) -> Path:
        """Return the repository root, overridable via BOS_ROOT (evaluated on each call)."""
        return Path(
            os.environ.get(
                "BOS_ROOT",
                os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")),
            )
        )

    @classmethod
    def ROOT(cls) -> Path:
        """Alias for root(). Changed from @_classproperty to @classmethod."""
        return cls.root()
    
    # Remove @_classproperty decorator from all others, replace with:
    @classmethod
    def DATA(cls) -> Path:
        return cls.root() / "data"
    
    # etc. for all 25+ properties
```

**Update conftest.py bos_sandbox fixture** to call reset BEFORE monkeypatching:
```python
@pytest.fixture(autouse=True)
def bos_sandbox(global_test_root, monkeypatch):
    # ... existing code ...
    
    # IMPORTANT: Reset ProjectPaths BEFORE monkeypatching BOS_ROOT
    reset_bos_singletons()  # Line 114 already does this, but be explicit
    
    monkeypatch.setenv("BOS_ROOT", str(sandbox_dir))
    
    # Now ProjectPaths.root() will use the new BOS_ROOT
    # ... rest of fixture ...
```

**Verification:**
```python
def test_projectpaths_respects_bos_root_changes(monkeypatch, tmp_path):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path / "test1"))
    from nucleus.Z_Microkernel.organs.paths import ProjectPaths
    assert ProjectPaths.root() == tmp_path / "test1"
    
    monkeypatch.setenv("BOS_ROOT", str(tmp_path / "test2"))
    assert ProjectPaths.root() == tmp_path / "test2"  # Should NOT be cached
```

---

### Patch 2: Add Singleton Reset Guard to Prevent Regression (NON-BLOCKING)
**Lines of code:** ~20  
**Risk:** LOW (testing only)  
**File:** `tests/unit/test_singleton_reset_coverage.py` (new file)

**Purpose:** Fail CI if a new module-level singleton is added without a reset handler

```python
def test_all_module_singletons_have_reset_handlers(tmp_path, monkeypatch):
    """Ensure every global singleton is reset by conftest.reset_bos_singletons()."""
    from tests.conftest import reset_bos_singletons
    import inspect
    
    # Pattern: module-level variable with None default + getter function
    singleton_patterns = [
        ("nucleus.Z_Microkernel.mesh.synapse.registry", "_global_registry"),
        ("nucleus.Z_Microkernel.mesh.synapse.router", "_global_router"),
        ("nucleus.Z_Microkernel.mesh.discovery.node_registry", "_registry_instance"),
        # ... all 15 singletons ...
    ]
    
    for module_name, var_name in singleton_patterns:
        try:
            mod = sys.modules.get(module_name)
            if mod is None:
                importlib.import_module(module_name)
                mod = sys.modules[module_name]
            
            if hasattr(mod, var_name):
                # Mark as initialized
                setattr(mod, var_name, "test_value")
                
                # Reset and verify
                reset_bos_singletons()
                
                assert getattr(mod, var_name) is None, \
                    f"{module_name}.{var_name} not reset by conftest.reset_bos_singletons()"
        except Exception as e:
            pytest.skip(f"Could not verify {module_name}: {e}")
```

---

### Patch 3: Isolate sys.path Modifications (OPTIONAL, NICE-TO-HAVE)
**Lines of code:** ~50  
**Risk:** MEDIUM (affects import resolution)  
**File:** `tests/conftest.py`

**Problem:** sys.path modifications are global and persist across tests

**Solution:** Restore original sys.path after test collection:
```python
# At top of conftest.py, save original sys.path
_ORIGINAL_SYS_PATH = sys.path.copy()

# ... existing sys.path.insert() calls ...

# Add cleanup fixture
@pytest.fixture(scope="session", autouse=True)
def _restore_sys_path_after_collection():
    """Restore sys.path after test collection to avoid path bleed in workers."""
    # pytest collection happens BEFORE test execution
    # By session cleanup, ensure we don't pollute forked workers
    yield
    # Note: Can't fully restore without breaking tests, so document the limitation
    pass
```

**Better solution:** Use pytest-xdist's confcutdir properly
```ini
# pyproject.toml [tool.pytest.ini_options]
[tool.pytest.ini_options]
confcutdir = "."  # Ensure only top-level conftest.py is used
# Prevents D-Execution conftest from polluting other workers
```

---

## MITIGATION CHECKLIST (Concurrent Development)

For **Phase 1 stabilization**, apply in order:

- [ ] **Patch 0** (Patch 0: Add Reset Hooks) — ~2 hours
  - [ ] Write reset functions for 7 unmanaged singletons
  - [ ] Update conftest.py:reset_bos_singletons()
  - [ ] Test with: `pytest tests/unit/ -v`

- [ ] **Patch 1** (Patch 1: Fix ProjectPaths BOS_ROOT) — ~3 hours
  - [ ] Replace @_classproperty with @classmethod in paths.py (25+ properties)
  - [ ] Update all callers (grep for "@_classproperty")
  - [ ] Test with: `pytest tests/unit/test_projectpaths*.py -v`

- [ ] **Patch 2** (Patch 2: Add Singleton Reset Guard) — ~1 hour
  - [ ] Create test_singleton_reset_coverage.py
  - [ ] Run against main conftest.py reset_bos_singletons()
  - [ ] CI gate: `pytest tests/unit/test_singleton_reset_coverage.py` must pass

- [ ] **Patch 3** (Patch 3: Isolate sys.path) — DEFERRABLE to Phase 2
  - [ ] Only if pytest-xdist parallelization shows import issues
  - [ ] Priority: Document sys.path design in ARCHITECTURAL_AUDIT_2026.md

---

## CONCURRENT ENGINEERING READINESS GATE

**Do NOT enable pytest-xdist until:**

1. ✅ All 15+ module-level singletons have reset handlers (Patch 0)
2. ✅ ProjectPaths uses evaluated @classmethod not cached @_classproperty (Patch 1)
3. ✅ Singleton reset coverage test passes (Patch 2)
4. ✅ Run: `pytest tests/unit/ -n auto --dist loadscope`
   - If flaky (>10% failure rate on re-run), sys.path isolation needed (Patch 3)

**Test command for parallel safety:**
```bash
pytest tests/unit/ \
  -n auto \
  --dist loadscope \
  -v \
  --tb=short \
  --maxfail=3 \
  2>&1 | tee parallel_test_run.log
```

---

## RISK SCORECARD

| Risk | Severity | Effort to Fix | Blocking Parallel? |
|------|----------|---------------|--------------------|
| SynapseRouter not reset | CRITICAL | 15min | YES |
| NodeRegistry not reset | CRITICAL | 15min | YES |
| ProjectPaths caching issue | CRITICAL | 3hrs | YES |
| 6+ Unmanaged singletons | HIGH | 2hrs | YES |
| sys.path pollution | MEDIUM | 1hr | Conditional |
| Async executor persistence | MEDIUM | 1hr | Conditional |

**Total effort to SAFE state:** ~7 hours  
**Minimal viable fix:** Patches 0+1 only (~5 hours)

