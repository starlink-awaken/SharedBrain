# SharedBrain B-OS Architectural Audit Report
**Date**: 2026-03-13  
**Scope**: Strict open-source & staff-engineer standards  
**Focus**: Layered architecture coherence, dependency enforcement, and maintainability

---

## Executive Summary

SharedBrain is a **sophisticated distributed microkernel system** with ambitious architecture (Z-Spore + Z-Core + Z-Microkernel + D-Domains) and strong governance documentation (31 AGENTS.md files, 106+ py files with YAML frontmatter). However, **architecture aspirations exceed runtime enforcement**—module boundaries are **declared but not mechanically enforced**, dependency directions leak frequently, and **complexity hotspots** (>1000 LOC files) lack sufficient decomposition. Code health is **middling** (6.5/10 in existing analysis), with resource leaks, test hermiticity issues, and metric unreliability as concrete blockers.

---

## 1. Architecture Strengths

### 1.1 Clear Conceptual Layering & Intent
- **Layer diagram** (SOUL.md, AGENTS.md) is well-articulated:  
  - L0: Z-Spore (DNA, archetypes, engine) → L1: Z-Core (Intent) → L2: Z-Microkernel (routing) → L3: D-Domains (organs)
- **Boundary declaration** is explicit: No reverse imports (organs → nucleus prohibited), and clear port reservations (`BOS_API_PORT=7420`, `BOS_HEALTH_PORT=8080`)
- **D-Context navigation** system is comprehensive: 35 AGENTS.md files covering L0–L3 with explicit role definitions

### 1.2 Strong Governance & Documentation
- **SOUL.md** establishes philosophical axioms and life-cycle protocols (Handshake, Economic Alignment, Boundary Confirmation)
- **Tech debt tracker** (docs/25-implementation/milestones/tech-debt-tracker.md) shows **30 items tracked**, with **24 resolved** and 6 active
- **RFC governance** visible (docs/20-architecture/rfcs/), with clear decision trails (RFC-003, etc.)
- **Structured error system** (nucleus/interfaces/structured_error.py) designed to support agent-parseable errors

### 1.3 Consistent Interface Contracts
- **BaseMembrane** pattern enforced across all 10 organ domains (521+ classes inherit from it)
- **BOS-URI** routing protocol (bos://domain/resource/action) prevents ad-hoc cross-domain calls
- **ISynapseWorker**, **IOrgan**, **IMemory** contracts well-defined in nucleus/interfaces/
- **Role-based access control** (nucleus/interfaces/role.py) with Permission, SoulSchema

### 1.4 Healthy Test Scale
- **638 test files** with 9,560+ test functions  
- **3,387+ tests reported passing** (from code quality analysis)
- **Both unit and integration coverage** (tests/unit/, tests/integration/)

---

## 2. Architecture Debt

### 2.1 Boundary Enforcement Leaks

**Evidence**:
- **51 files** import across organ domains (`from organs.D_Execution` within other organs)
- **7 files** in Z-Spore/archetypes/organs import from D-Execution (reverse dependency):
  - `/nucleus/Z-Spore/archetypes/organs/eternal_pulse.py:89`: `from organs.D_Execution.organs.execution_coordinator import Coordinator`
- Z-Microkernel correctly imports from Z-Core (proper upstream), but reverse imports exist in contracts:
  - `/nucleus/interfaces/contracts/monitoring.py`: "IMPORTANT: import from organs.D_Monitoring.rl_dashboard — NOT the organs subpackage root" (decorator comment, no mechanical enforcement)

**Impact**: Intended DAG (organs→nucleus) is aspirational; runtime actually allows nucleus→organs coupling via lazy imports.

### 2.2 Module Coupling via Symlinks & Aliases

**Evidence**:
- `organs/D_Economy → D-Economy`, `nucleus/Z_Core → Z-Core` symlinks create dual-import paths
- `bin/devtools/` contains 20+ `sys.path.insert(0, ...)` statements for path manipulation
- Project requires Python ≥3.13 but `mypy` cannot analyze due to hyphenated directory names (`D-*` are not valid PEP 503 package names)

**Impact**: Whole-repo static analysis broken (mypy fails with "D-Economy is not a valid Python package name"), forcing reliance on targeted tools.

### 2.3 Undocumented Cross-Domain Dependencies in D-Execution

**D-Execution** (151 organ files) has **high internal coupling**:
- `agent_orchestrator.py` (1,072 LOC) imports:
  - `from organs.D_Execution.organs.engine.capability_registry`
  - `from organs.D_Execution.organs.semantic_orchestrator`
  - `from organs.D_Execution.organs.swarm_lifecycle_manager`
  - `from organs.D_Execution.organs.symphony.models`
- **Multiple overlapping orchestration layers**: `agent_orchestrator`, `semantic_orchestrator`, `ils_engine`, `mapping_engine`, workflow_engine_v4
- No clear single-responsibility decomposition visible in imports

**D-Logos** (28 components) shows similar pattern: `meta_validate.py` (1,224 LOC), `pipeline_steps.py` (999 LOC), `cli.py` (921 LOC) all directly coupled.

### 2.4 Z-Microkernel as Implicit Catch-All

- Z-Microkernel contains **17 subdirectories** (mesh, organs, syscall, orchestrator, gateways, etc.)
- Contains **256-line __init__.py** with high re-export overhead  
- Acts as both routing layer AND operational layer (infrastructure/bos_daemon/, infrastructure/session/, etc.)
- Unclear boundary between "routing/syscall" (core responsibility) vs "operational concerns" (monitoring, logging, session management)

---

## 3. Code Health Debt

### 3.1 Critical: Resource Leaks

**Evidence** (from CODE_QUALITY_ANALYSIS.md):
- **332 sqlite3 connection leaks** detected:
  ```python
  # organs/D-Execution/migrations/*.py (3 files, pattern repeated 50+ times)
  conn = sqlite3.connect(db_path)
  try:
      conn.execute(...)
  finally:
      conn.close()  # No exception wrapping
  ```
- **Actual symptom**: `data/db/organs/memory/traces.db` (123M) reports "database disk image is malformed" in tests
- **Root cause**: SQLite connections not closed under exception → database locked → test cascade failure

**Impact**: Production stability risk; test suite unreliable (findings.md reports "串炸" = cascade failures).

### 3.2 Test Hermiticity Violations

**Evidence** (from findings.md):
- **TraceProvider** singleton created at module import time (nucleus/Z-Microkernel/infrastructure/storage/trace_provider.py):
  ```python
  Tracer = TraceProvider(...)  # Module-level singleton
  ```
  with path from `ProjectPaths.get_db_path(...)` **before any test monkeypatch can run**
- Test framework (`tests/conftest.py`) attempts `_restore_singletons()` but TraceProvider already bound to real DB
- Result: `tests/unit/test_m10b_status_cli.py` shows **1 passed / 31 errors** when run as batch, but passes when run individually (state pollution)

**Impact**: CI/CD unreliable; local test runs non-reproducible.

### 3.3 Type Annotation Coverage Low

**Evidence**:
- **68% type annotation coverage** (4097/6024 functions have return types; 287 lack parameter types)
- **52 custom exceptions** defined but no unified error hierarchy visible in imports
- `nucleus/interfaces/__init__.py` (256 LOC) has 26 re-exports but no clear error domain registration

### 3.4 Hidden Complexity in Large Files

**Top hotspots**:
| File | LOC | Functions | Issue |
|------|-----|-----------|-------|
| `D-Logos/organs/meta_validate.py` | 1,224 | Unknown | 5 validation methods + 3 internal validators = monolithic |
| `D-Execution/organs/agent_orchestrator.py` | 1,072 | 23 | Mixing task decomposition, worker assignment, session tracking |
| `D-Execution/organs/ils_engine.py` | 876 | 23 | Instrument layer + event logging + plugin system all in one |
| `D-Memory/organs/nks/query_engine.py` | 981 | Unknown | Complex graph traversal logic tightly coupled |

**No corresponding interfaces** decompose these modules into separately testable units.

### 3.5 Exception Handling Gaps

- **1,153 try/except blocks** in D-Execution alone, but:
  - **Silent exception masking** in 76+ places (old analysis)
  - **Custom exceptions** (10 in D-Execution organs) not unified with `nucleus/interfaces/structured_error.py`
  - `PluginRegistry.load_plugin()` has no standardized error return shape

---

## 4. Maintainability Risks

### 4.1 Metric Unreliability Blocks Decision-Making

**Evidence** (from findings.md):
- `bin/bos_cli/status.py` reports "8960+ tests passing" by multiplying test file count by 20, **not actual pytest pass rate**
- `bos health --verbose` displays hardcoded SLO mock values (though TD-015 claims resolution)
- **No real-time health metric** connects status CLI to actual test suite or daemon state
- Decision: Can't trust "production health signals" for deploy gates

**Impact**: Operations team cannot reliably assess system stability before releases.

### 4.2 Documentation–Implementation Drift

**Evidence**:
- `docs/30-user-guides/33-cli-guide.md` shows `bos status` returning specific format, actual CLI differs significantly
- `task list` documented as daemon-backed, but offline execution succeeds (unclear boundary)
- **Auto-added metadata tags** (166 files with `AUTO_ADDED_METADATA` marker) indicate tooling-generated documentation is not kept in sync with implementation

**Impact**: New contributors follow outdated guides; onboarding friction increases.

### 4.3 Symlink/Alias Maintenance Burden

- **Dual-path imports** (`organs.D_Execution` AND `organs.D-Execution`) both work, creating migration burden
- No automated enforcement that symlinks point to correct targets
- Ruff check produces **E902 io-error** (11 instances) related to symlink/file traversal issues

**Impact**: File system reorganization becomes fragile; CI tool reliability decreases.

### 4.4 sys.path Manipulation Proliferation

**Evidence**:
- **611+ `sys.path.insert()` calls** across codebase
- Concentrated in `bin/devtools/` (20+), test harnesses, and CLI tools
- Each insertion order-dependent; refactoring import structure risks breaking these tools

**Impact**: Upgrade dependencies → rebuild import graphs → audit all sys.path insertion sequences.

### 4.5 Incomplete Migration to Package Semantics

**Issue**: Mix of module-level imports (from nucleus.Z_Core) and package-level imports (from organs.D_Execution.organs):
- "Best practice" is package imports (PEP 8, P-2-02 in AGENTS.md)
- But legacy tests still use top-level module paths
- **TD-021 marked resolved** but evidence (bin/check_import_topology.py) shows this is partial/ongoing

**Impact**: Dual-import maintenance; test suite brittleness.

---

## 5. Top 5 Architecture & Code Debt Items

### 🔴 **#1: D-Execution Monolithic Coupling [CRITICAL]**

**File**: `/Volumes/Work/Workspace/SharedBrain/organs/D-Execution/organs/agent_orchestrator.py` (1,072 LOC)  
**Symptoms**:
- Single class mixing task decomposition (decompose_task), worker assignment (assign_worker), session tracking (track_session), and swarm dispatch
- 7 noqa/type:ignore suppressions suggest type system strains
- Imports 6+ sibling modules from same domain (engine/, symphony/, etc.) without interface abstraction

**Architectural Violation**: Should be decomposed into TaskDecomposer (L3), WorkerMatcher (L3), SessionManager (L3) behind unified IOrchestrator interface.  
**Effort**: 40–60 hours (extract interfaces, add unit tests, verify BOS-URI routing)

**Fix Path**:
```python
# Current:
class ArterialOrchestrator:
    def decompose_task(self) -> list[dict]
    def assign_worker(self) -> str
    def track_session(self) -> dict
    def dispatch_to_swarm(self) -> None

# Proposed:
class TaskDecomposer(BaseMembrane):
    async def decompose(self, req: str) -> TaskFlow

class WorkerMatcher(BaseMembrane):
    async def match(self, task_id: str, caps: list[str]) -> str

class SessionTracker(BaseMembrane):
    async def track(self, session_id: str) -> SessionState

class Orchestrator(BaseMembrane):
    def __init__(self, decomposer, matcher, tracker):
        # Inject dependencies
```

---

### 🔴 **#2: SQLite Resource Leaks in Migrations [HIGH]**

**Files**:
- `/Volumes/Work/Workspace/SharedBrain/organs/D-Execution/migrations/001_init_metabolic_ledger.py:38-41`
- `/Volumes/Work/Workspace/SharedBrain/organs/D-Execution/migrations/002_add_resilience_to_ledger.py:36-50`
- `/Volumes/Work/Workspace/SharedBrain/organs/D-Execution/migrations/003_rename_required_caps.py:36-39`

**Pattern** (50+ instances):
```python
conn = sqlite3.connect(db_path)
try:
    conn.execute(...)
finally:
    conn.close()  # ← Nested exception may bypass this
```

**Symptom**: `data/db/organs/memory/traces.db` locked/corrupted → test cascade failures  
**Effort**: 8–12 hours (find all patterns via regex, apply context manager fix, test)

**Fix**:
```python
with sqlite3.connect(db_path) as conn:
    conn.execute(...)  # Auto-closes even under exception
```

---

### 🟡 **#3: Reverse Imports (nucleus←organs) [MEDIUM]**

**Files**:
- `/Volumes/Work/Workspace/SharedBrain/nucleus/Z-Spore/archetypes/organs/eternal_pulse.py:89` (imports D-Execution)
- `/Volumes/Work/Workspace/SharedBrain/nucleus/interfaces/contracts/monitoring.py` (documents reverse import as workaround)

**Architectural Violation**: DAG requires organs→nucleus only; reverse breaks isolation.  
**Root Cause**: Z-Spore archetypes need to instantiate real implementations (eternal_pulse needs real Coordinator).

**Effort**: 20–30 hours (inject via factory/interface, add integration tests)

**Fix Path**:
```python
# Current:
class EternalPulse:
    def __init__(self):
        from organs.D_Execution.organs.execution_coordinator import Coordinator
        self.coord = Coordinator()  # ← Reverse import

# Proposed:
class EternalPulse(BaseMembrane):
    async def initialize(self):
        # Fetch Coordinator via bos:// routing
        self.coord = await self.call_uri("bos://D-Execution/coordinator", {})
```

---

### 🟡 **#4: Test Hermiticity - TraceProvider Singleton [MEDIUM]**

**File**: `/Volumes/Work/Workspace/SharedBrain/nucleus/Z-Microkernel/infrastructure/storage/trace_provider.py`

**Issue**:
```python
# Module level (executed at import time)
Tracer = TraceProvider(ProjectPaths.get_db_path(...))  # ← Singleton bound before test setup
```

**Symptom**: `test_m10b_status_cli.py` fails as batch (1/31 pass) but passes individually  
**Effort**: 12–16 hours (defer singleton init, add factory with DI, fix test setup)

**Fix Path**:
```python
# Proposed:
class TraceProvider:
    _instance = None
    
    @classmethod
    def get_instance(cls, db_path: str | None = None):
        if cls._instance is None:
            cls._instance = cls(db_path or ProjectPaths.get_db_path(...))
        return cls._instance

# In tests/conftest.py:
@fixture(autouse=True)
def reset_trace_provider():
    TraceProvider._instance = None
    yield
    TraceProvider._instance = None
```

---

### 🟡 **#5: Type Annotation Coverage Gap & Static Analysis Blockage [MEDIUM]**

**Evidence**:
- **68% coverage** (287 functions lack parameter types)
- `mypy` fails globally due to hyphenated package names (`D-*`)
- **No enforced linting** for type annotations in CI (only best-effort ruff)

**Files Affected**: All `organs/D-*` packages  
**Effort**: 24–32 hours (incremental annotation, type stub generation, mypy config tuning)

**Impact**: Cannot catch type errors early; refactoring risks increase.

**Fix Path**:
1. Add `py.typed` marker to `organs/` and `nucleus/`
2. Enforce `--strict` mode on new code (via pre-commit hook)
3. Generate type stubs for D-* symlinked directories
4. Add CI gate: `mypy organs nucleus bin --strict` (currently skipped)

---

## 6. Specific Findings Summary

| Category | Finding | Severity | Location |
|----------|---------|----------|----------|
| **Layering** | Z-Spore imports from D-Execution (should be organs→nucleus only) | HIGH | Z-Spore/archetypes/organs/eternal_pulse.py:89 |
| **Layering** | Z-Microkernel operational bloat (17 submodules) | MEDIUM | nucleus/Z-Microkernel/ |
| **Layering** | D-Execution internal coupling (6+ orchestrators) | HIGH | organs/D-Execution/organs/ |
| **Resource** | SQLite connection leaks (50+ sites) | CRITICAL | D-Execution/migrations/*.py |
| **Testing** | TraceProvider singleton not test-isolated | HIGH | Z-Microkernel/infrastructure/storage/trace_provider.py |
| **Testing** | test_m10b_status_cli.py state pollution (1/31 in batch, all pass individually) | MEDIUM | tests/unit/test_m10b_status_cli.py |
| **Metrics** | Status CLI reports synthetic metrics (not actual test pass rate) | MEDIUM | bin/bos_cli/status.py |
| **Docs** | AGENTS.md/CLI guide drift vs actual implementation | LOW | docs/30-user-guides/33-cli-guide.md |
| **Build** | Hyphenated package names break mypy global analysis | MEDIUM | mypy cannot analyze `organs/D-*` |
| **Maintenance** | 166 AUTO_ADDED_METADATA files indicate tooling-driven docs | LOW | organs/**/*.py frontmatter |

---

## 7. Recommendations (Priority Order)

1. **IMMEDIATE** (Next 1–2 sprints):
   - Fix SQLite resource leaks (TD-001 equivalent): Apply context managers to 50+ connection sites
   - Isolate TraceProvider singleton: Add test fixtures to prevent cross-test pollution
   - Remove reverse imports (nucleus←organs): Convert to BOS-URI routing

2. **SHORT-TERM** (1–2 months):
   - Decompose D-Execution orchestrators: Extract TaskDecomposer, WorkerMatcher, SessionTracker interfaces
   - Add `py.typed` markers and enforce `mypy --strict` on new code
   - Fix metric reporting: Make `bos health` reflect actual test/daemon state, not synthetic values

3. **MEDIUM-TERM** (2–3 months):
   - Refactor Z-Microkernel: Separate routing/syscall (core) from operational concerns (monitoring, logging, session)
   - Consolidate exception hierarchy: Unify 52+ custom exceptions under nucleus/interfaces/structured_error.py
   - Enable whole-repo static analysis: Resolve symlink/alias import issues, update CI gates

4. **ONGOING**:
   - Keep tech debt tracker current (30 items tracked, 24 resolved is good baseline; maintain <10 active)
   - Enforce module boundaries in pre-commit hooks (no reverse imports, no cross-domain coupling outside BOS-URI)
   - Maintain test hermiticity: Auto-reset singletons, sandbox filesystem access per-test

---

## Conclusion

SharedBrain's **architecture is well-intended and documented**, but **runtime enforcement lags aspiration**. The gap between declared boundaries (D-Context, layer arrows, AGENTS.md) and actual coupling (reverse imports, monolithic files, singleton pollution) poses **medium-to-high maintainability risk** over 12+ months. **Resource leaks and test brittleness** are **blocking production confidence**. Addressing the top 5 items (particularly #1, #2, #3) within 2 sprints is essential; #4 and #5 within 1–2 months will unlock developer velocity.

**Maturity assessment**: Architecture is **L3 (Documented, Aspirational)** → Target **L4 (Enforced, Verified)** via mechanical linting, static analysis, and interface extraction.

