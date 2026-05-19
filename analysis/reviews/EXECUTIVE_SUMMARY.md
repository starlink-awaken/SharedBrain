---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Deep Architecture Review — Executive Summary
**Date:** 2026-03-26
**Team:** deep-arch-review
**Overall: 11 Critical · 12 Major · 18 Minor**

---

## Critical Issues (Must Fix)

### 🔴 A-1: Layer Isolation Violation — Z-Spore imports nucleus.interfaces
- **Severity:** CRITICAL
- **File:** `nucleus/Z-Spore/` various files
- **Issue:** Z-Spore (L0 base) imports from nucleus.interfaces, violating layer dependency rule
- **Rule:** `organs/D-* → Z-Microkernel → Z-Core → Z-Spore` (only downward)
- **Fix:** Z-Spore must not import from layers above it

### 🔴 A-2: Z-Microkernel imports nucleus.interfaces extensively
- **Severity:** CRITICAL
- **File:** `nucleus/Z-Microkernel/` various files
- **Issue:** Z-Microkernel imports directly from nucleus.interfaces, breaking its role as coordinator
- **Fix:** All nucleus.interfaces imports should route through Z-Microkernel

### 🔴 A-3: 13+ organs/D-* modules directly import nucleus.interfaces
- **Severity:** CRITICAL
- **Files:** Multiple in `organs/D-*/`
- **Issue:** Organs bypass Z-Microkernel, directly coupling to Z-Core nucleus.interfaces
- **Fix:** All organ imports should go through Z-Microkernel abstractions

### 🔴 A-4: BaseMembrane exists in 3 locations (SSOT Violation)
- **Severity:** CRITICAL
- **File:** `nucleus/Z-Spore/init/base_membrane.py` (and 2 others)
- **Issue:** SSOT principle violated — same component exists multiple times
- **Fix:** Consolidate to single source of truth location

### 🔴 B-1: extension_sandbox.py force_terminate() is a stub
- **Severity:** CRITICAL
- **File:** `organs/D-Immunity/organs/extension_sandbox.py:496`
- **Issue:** force_terminate() only sends SIGTERM with WARNING log, not real termination
- **Fix:** Implement real process termination

### 🔴 B-2: FaultTolerancePolicy referenced but file missing
- **Severity:** CRITICAL
- **File:** `organs/D-Immunity/organs/policies/FaultTolerancePolicy` (DOES NOT EXIST)
- **Issue:** Referenced in D-Immunity AGENTS.md but file does not exist
- **Fix:** Create the file or remove the reference from AGENTS.md

### 🔴 C-1: AGENTS.md has future date
- **Severity:** CRITICAL
- **File:** `AGENTS.md:6`
- **Issue:** `Updated: 2026-04-28` — date is in the future (session date is 2026-03-26)
- **Fix:** Update to correct date `2026-03-26`

### 🔴 C-2: TRK-026 (HotReload) documentation missing
- **Severity:** CRITICAL
- **Issue:** TRK-026 exists in code (TRK-026 HotReload) but no documentation
- **Fix:** Create `docs/TRK-026-hot-reload.md`

### 🔴 C-3: TRK-027 (LiveInstancePatch) documentation missing
- **Severity:** CRITICAL
- **Issue:** TRK-027 exists in code but no documentation
- **Fix:** Create `docs/TRK-027-live-instance-patch.md`

### 🔴 C-4: FTS5 Injection vector in triple_store.py
- **Severity:** CRITICAL (Security)
- **File:** `organs/D-Memory/organs/triple_store.py:601`
- **Issue:** query_text passed unsanitized to FTS5 MATCH clause
- **Fix:** Sanitize query_text before passing to FTS5 MATCH

### 🔴 C-5: Symlink ambiguity in D-Harvest and D-KnowledgeIntegration
- **Severity:** CRITICAL
- **Files:** `D-Harvest/` ↔ `D_Harvest/`, `D-KnowledgeIntegration/` ↔ `D_KnowledgeIntegration/`
- **Issue:** Bidirectional symlinks causing import ambiguity
- **Fix:** Standardize naming — remove one of each symlink pair

---

## Major Issues

### 🟠 M-A1: StateMgmt, CausalityEngine, ResourceLock missing/misplaced in Z-Microkernel
- **File:** `nucleus/Z-Microkernel/organs/`
- **Issue:** These components referenced but location/structure unclear

### 🟠 M-A2: AGENTS.md routes use hyphen, filesystem uses underscore
- **File:** `AGENTS.md`
- **Issue:** Route entries say `D-Harvest` but filesystem is `D_Harvest`
- **Note:** This is by design (hyphen for display, underscore for filesystem)

### 🟠 M-A3: PrometheusBridge in D-Monitoring is entirely stub
- **File:** `organs/D-Monitoring/organs/prometheus_bridge.py`
- **Issue:** No real Prometheus bridge implementation

### 🟠 M-A4: D-Gateway has extensive stub implementations
- **Files:** `p2p_discovery.py`, `oauth2_server.py`, `extension_market_client.py`
- **Issue:** Extension Market Phase 3 documented but largely stub

### 🟠 M-S1: Deprecated asyncio.get_event_loop() usage
- **Files:** `vector_pipeline.py`, `triple_store.py`
- **Issue:** `asyncio.get_event_loop()` is deprecated in Python 3.10+
- **Fix:** Use `asyncio.new_event_loop()` or `asyncio.run()`

### 🟠 M-S2: Assert statements in production code
- **Files:** `privacy_vault.py`, `evolution_loop.py` and others
- **Issue:** Asserts stripped in optimized mode, should use proper runtime checks

### 🟠 M-D1: phase4_99percent_iteration/ needs archive marker
- **File:** `docs/phase4_99percent_iteration/`
- **Issue:** Directory is stale but not marked as such

### ✅ M-D2: cognitive-functions-ops.md verified (RESOLVED 2026-03-26)
- **File:** `docs/30-user-guides/cognitive-functions-ops.md`
- **Status:** Confirmed NOT EXISTS — file does not exist
- **Action:** Updated `docs-consistency-review.md` to reflect verified absence (M-2 → RESOLVED)

---

## Minor Issues

### Minor Architecture
- m-1: Layer dependency graph not formally documented
- m-2: No architecture decision records (ADRs) for key decisions
- m-3: Some Z-Spore base types missing type annotations
- m-4: EventBus subscription management could be cleaner

### Minor Security/Quality
- m-5: Some error messages may leak system internals
- m-6: Test isolation could be improved in some organ tests
- m-7: Missing type annotations in some policy files
- m-8: D-Harvest sync_event_bus could use structured logging
- m-9: Extension sandbox metrics could be more comprehensive
- m-10: evolution_loop AST patch could benefit from diff generation
- m-11: ethical_governance fairness metrics need more test coverage

### Minor Documentation
- m-12: comprehensive_analysis_2026 may be stale
- m-13: cognitive-functions.md line 451 filename reference discrepancy
- m-14: Some TRK docs could use more implementation details
- m-15: docs/90-internal/ could use cleanup

---

## Verified Good ✅

| Area | Status | Notes |
|------|--------|-------|
| Fernet encryption | ✅ | No XOR remnants, proper AES-GCM |
| TRK-033 AST evolution | ✅ | Fully implemented |
| Token-bucket rate limiting | ✅ | Real algorithm |
| Input sanitization | ✅ | Regex patterns for SQL/shell/path |
| asyncio.Future returns | ✅ | sync_event_bus properly returns Future |
| TOCTOU fixes | ✅ | auto_indexer.py uses try/except |
| Test coverage | ✅ | 10 privacy_vault, 32 evolution_loop, :memory: SQLite |
| All 8 digital twin dims | ✅ | 9.5/10 across all dimensions |
| Feature maturity matrix | ✅ | Up to date |
| CHANGELOG v9.5.0 | ✅ | Complete |
| Roadmap M2/M4 | ✅ | M2/M4 marked complete |
| PCMA loop docs | ✅ | In digital-twin-pipeline.md |
| Nucleus architecture docs | ✅ | Z-Core/Z-Microkernel/Z-Spore documented |
| 12 organs with AGENTS.md | ✅ | 100% coverage |

---

## Recommended Fix Priority

**P0 (Immediate):**
1. Fix FTS5 injection in triple_store.py
2. Fix extension_sandbox force_terminate stub → real implementation
3. Create or remove FaultTolerancePolicy reference
4. Fix AGENTS.md future date (2026-04-28 → 2026-03-26)

**P1 (This Sprint):**
5. Document TRK-026 and TRK-027
6. Fix layer imports (13+ organs bypassing Z-Microkernel)
7. Fix Z-Spore/Z-Microkernel nucleus.interfaces imports
8. Consolidate BaseMembrane to single location (SSOT)
9. Fix D-Harvest/D_KnowledgeIntegration symlink ambiguity

**P2 (Next Iteration):**
10. Replace deprecated asyncio.get_event_loop()
11. Remove assert statements from production code
12. Archive phase4_99percent_iteration/
13. Implement PrometheusBridge or document as planned

---

*Generated by deep-arch-review team (4 agents, 2026-03-26)*
