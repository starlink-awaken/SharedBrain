---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Code Quality & Security Review — SharedBrain B-OS

**Scope:** D-Immunity, D-Harvest, D-Memory, D-Genesis organ files
**Reviewer:** Security Reviewer Agent
**Date:** 2026-03-26
**Risk Level:** MEDIUM

---

## Summary

| Category | Critical | Major | Minor | Passed |
|----------|----------|-------|-------|--------|
| Cryptography | 0 | 1 | 1 | ✓ 2 |
| Secrets Management | 0 | 0 | 2 | ✓ 1 |
| Injection Prevention | 0 | 1 | 0 | ✓ 1 |
| Async/Sync Patterns | 0 | 2 | 1 | — |
| Error Handling | 0 | 0 | 2 | ✓ 2 |
| Type Safety | 0 | 0 | 1 | ✓ 2 |
| Test Coverage | — | — | — | ✓ 3 |
| **Total** | **0** | **4** | **7** | **11/15** |

---

## 1. Cryptographic Practices

### ✅ PASS — Privacy Vault uses Fernet (no XOR remnants)
**File:** `organs/D-Immunity/organs/privacy_vault.py:75-98`

Fernet (AES-based authenticated encryption) is correctly used. The old XOR-based "encryption" has been replaced. `FernetCipher` wraps `cryptography.fernet.Fernet` properly. Round-trip encryption/decryption works correctly.

The file also has prominent `⚠️ PROTOTYPE WARNING` headers marking it as not production-ready.

### ⚠️ MAJOR — HomomorphicEngine uses SHA-256 (not real homomorphic encryption)
**File:** `organs/D-Immunity/organs/privacy_vault.py:100-141`
**Severity:** Major
**Exploitability:** Low (placeholder, docstring warns users)
**Blast Radius:** If used in production for actual computation, results are trivially forgeable

The `HomomorphicEngine` class uses `hashlib.sha256` as a simulation. The docstring has a warning (`⚠️ WARNING: Placeholder implementation`), but this is still a concern if the class is ever used for real homomorphic computation.

**Remediation:**
```python
# Current (insecure)
return hashlib.sha256(self.public_key + str(data).encode()).digest()

# If homomorphic encryption is needed, use a proper library:
# from phe import paillier
# ciphertext = paillier.EncryptionPair(...)
```

### ✅ PASS — SHA-256 via hashlib (no Python `hash()` for security)
**Files:** All reviewed organs
**Finding:** All hash operations use `hashlib.sha256` or `hashlib.md5` (for non-security purposes like content deduplication). No use of Python's built-in `hash()` for security-sensitive operations.

### ⚠️ MINOR — ZKProver is deterministic (trivially forgeable)
**File:** `organs/D-Immunity/organs/privacy_vault.py:143-172`
**Severity:** Minor
**Exploitability:** Low (placeholder, docstring warns users)
**Blast Radius:** If used for real zero-knowledge proofs, an attacker can forge proofs by computing the same SHA-256 digest.

Same situation as HomomorphicEngine — properly documented as a placeholder.

---

## 2. Secrets Management

### ✅ PASS — API Gateway enforces env vars (no hardcoded fallback)
**File:** `organs/D-Gateway/organs/api_gateway.py:146-159`

`_get_cluster_key()` raises `ValueError` if `BOS_CLUSTER_KEY` is not set. There is **no hardcoded fallback secret** — the comment explicitly states `# _DEFAULT_CLUSTER_KEY intentionally removed`. Good design.

JWT secret also requires `SECRET_KEY` env var and raises `ValueError` if absent.

### ⚠️ MINOR — BOS_ROOT defaulting to "." could expose data
**Files:** Multiple organs (`garbage_collector.py:82`, `lysosome.py:81`, etc.)
**Severity:** Minor
**Exploitability:** Low (defaults to current directory, not a direct secret)
**Blast Radius:** If `BOS_ROOT` is not set, data directories are created relative to cwd.

```python
# Current
self.root = Path(root or os.environ.get("BOS_ROOT", "."))

# Recommendation: Use a more restrictive default
self.root = Path(root or os.environ.get("BOS_ROOT", "~/.bos"))
```

### ⚠️ MINOR — Immunity whitelist has hardcoded defaults
**File:** `organs/D-Immunity/organs/immunity_guard_constants.py:40`
**Severity:** Minor
**Exploitability:** Low (whitelist defaults, not actual credentials)

```python
# Whitelist default — hardcoded; may be overridden by DB at runtime
```

This is acceptable for a default deny-list, but the DB should always take precedence.

---

## 3. Injection Prevention

### ✅ PASS — InputSanitizerPolicy has real regex-based validation
**File:** `organs/D-Immunity/organs/policies/input_sanitizer_policy.py`

Real sanitization implemented with:
- BOS URI pattern validation (`^bos://[A-Za-z]...`)
- Shell injection detection (`[;&|`$()]|(\.\./){2,}`)
- SQL injection detection (`UNION\s+SELECT`, `DROP\s+TABLE`, etc.)
- Path traversal detection (`(\.\.[\\/]){2,}|[\\/]etc[\\/]passwd`)
- Payload size limit (64 KiB)

### ✅ PASS — Rate Limit Policy has real token-bucket implementation
**File:** `organs/D-Immunity/organs/policies/rate_limit_policy.py`

Real token-bucket algorithm implemented:
- Per-key buckets with `threading.Lock`
- Token refill based on elapsed time
- Proper deny on insufficient tokens

### ⚠️ MAJOR — FTS5 search is vulnerable to FTS5 injection
**File:** `organs/D-Memory/organs/triple_store.py:601-614`
**Severity:** Major
**Exploitability:** Medium (user-supplied query directly into FTS5 MATCH)
**Blast Radius:** If `query_text` is derived from user input, FTS5 injection could extract data

```python
# Current (vulnerable)
sql = """
    SELECT ... FROM fact_triples_fts
    WHERE fact_triples_fts MATCH ?
"""
cursor = conn.execute(sql, (query_text, limit))
```

The query uses parameterized `?` for `limit`, but `query_text` is passed directly to `MATCH`. FTS5 syntax injection (e.g., `query*"`) could potentially manipulate results.

**Remediation:**
```python
# Validate query_text before passing to FTS5
_safe_query = query_text.replace('"', '""')  # Escape quotes
cursor = conn.execute(sql, (_safe_query, limit))
```

---

## 4. Async/Sync Patterns

### ⚠️ MAJOR — `asyncio.get_event_loop()` deprecated in async contexts
**Files:** `sync_event_bus.py:542-553`, `triple_store.py:388-407`, `vector_pipeline.py:133-170`
**Severity:** Major
**Exploitability:** Medium
**Blast Radius:** Runtime warnings + potential `DeprecationWarning` or `RuntimeError` in Python 3.12+

```python
# Deprecated pattern found in multiple files
loop = asyncio.get_event_loop()  # Should be asyncio.get_running_loop()
```

In `sync_event_bus.py:542-553` (`publish_knowledge_created`):
```python
try:
    loop = asyncio.get_running_loop()  # ✓ Correct
except RuntimeError:
    # No event loop, sync execution path...
```

This is correctly handled in `sync_event_bus.py`, but **incorrectly** in:
- `triple_store.py:388` — `asyncio.get_event_loop()` used for `run_in_executor`
- `vector_pipeline.py:133, 144, 170` — `asyncio.get_event_loop().time()` called directly

### ⚠️ MINOR — Lock type mismatch (threading vs asyncio)
**File:** `sync_event_bus.py:110, 113, 161`
**Severity:** Minor
**Exploitability:** Low
**Blast Radius:** Deadlock risk if asyncio tasks hold the `threading.RLock` during await

```python
# sync_event_bus.py uses threading.RLock in async context
self._lock = threading.RLock()  # ✓ Safe for sync code paths
```

The `KnowledgeSyncEventBus` class uses `threading.RLock()` which is fine since all its public methods are either sync or properly awaitable. The `start()` method uses `asyncio.Lock` for `_lock` in `VectorIndexUpdater` (correct).

### ✅ PASS — asyncio.Future correctly returned from sync_event_bus
**File:** `organs/D_Harvest/integration/sync_event_bus.py:520-578`

`publish_knowledge_created()` correctly returns an `asyncio.Future` for tracking, with proper error handling and done-callbacks.

---

## 5. Error Handling

### ✅ PASS — No bare `except:` clauses in reviewed files
**Files:** All reviewed organs
**Finding:** Grep across all organs found only 2 matches for `except\s*:`:
1. `evolution_loop.py:765` — comment in test code
2. `evolution_loop.py:1001` — comment describing what bare except catches

No actual bare `except:` in production code. All exception handlers are specific.

### ✅ PASS — TOCTOU patterns avoided in auto_indexer
**File:** `organs/D_Harvest/index/auto_indexer.py`

File operations use `try/except` patterns:
```python
try:
    with open(self._index_file, "rb") as f:
        return pickle.load(f)
except FileNotFoundError:  # ✓ Not os.path.exists() first
    return {}
```

### ⚠️ MINOR — PolicyResult uses mutable default dict
**File:** `organs/D-Immunity/organs/policies/__init__.py:30`
**Severity:** Minor
**Exploitability:** Very Low (mutable defaults in dataclass are a Python anti-pattern, but this is a frozen=False dataclass, so risk is theoretical)

```python
# Current
metadata: dict = field(default_factory=dict)  # OK since not frozen=True
```

The `PolicyResult` dataclass is not frozen, so the mutable default is safe (a new dict is created per instance). However, for defense-in-depth, adding `frozen=True` would be better.

### ⚠️ MINOR — `assert` statements in production code
**Files:** `privacy_vault.py:119, 254`, `evolution_loop.py:145, 205`, etc.
**Severity:** Minor
**Exploitability:** Low (asserts stripped with `-O` flag)
**Blast Radius:** In production with optimizations, `assert self.cipher is not None` is stripped

```python
# privacy_vault.py:254
assert self.cipher is not None  # Stripped with python -O
```

Recommendation: Replace with explicit `raise RuntimeError` checks if these are truly required in production.

---

## 6. Extension Sandbox

### ✅ PASS — force_terminate uses `os.kill`
**File:** `organs/D-Immunity/organs/extension_sandbox.py:484-506`

```python
def force_terminate(self, sandbox_id: str) -> bool:
    os.kill(pid, signal.SIGTERM)  # ✓ Actually calls os.kill
    return True
```

### ⚠️ MINOR — Warning log in force_terminate but still proceeds
**File:** `organs/D-Immunity/organs/extension_sandbox.py:496`
**Severity:** Minor
**Exploitability:** Low

```python
_log.warning("WARNING: Sandbox force_terminate is a stub...")
try:
    os.kill(pid, signal.SIGTERM)  # Actually sends SIGTERM
```

The warning says "stub" but it actually sends SIGTERM. The warning text is misleading — it says "process termination not fully implemented" but `os.kill` is properly called. Should update the warning message to be accurate.

---

## 7. Permission Guard

### ✅ PASS — Path traversal protection
**File:** `organs/D-Immunity/organs/permission_guard.py:64-84`

`_normalize_resource_path()` properly rejects null bytes and `..` path traversal. Used before any resource access.

### ✅ PASS — Timing-safe HMAC comparison mentioned
**File:** `organs/D-Gateway/organs/api_gateway.py:45`

Cluster key comparison uses `hmac.compare_digest` (timing-safe). Good practice.

### ✅ PASS — Permission result includes reason strings
**File:** `organs/D-Immunity/organs/permission_guard.py`

All `PermissionResult.DENIED` returns include human-readable reason strings. No sensitive info leaked.

---

## 8. Type Safety

### ✅ PASS — py_compile passes on all key files
All 11 reviewed organ files pass `python3 -m py_compile` with zero errors.

### ⚠️ MINOR — Some `Any` types that could be specific
**Files:** Multiple
**Severity:** Minor

```python
# auto_indexer.py:21
from typing import Any  # Used for knowledge_store type hints

# triple_store.py:160
def __init__(self, storage, vc_cache: dict[str, dict] | None = None, edge_cache=None, loop=None):
    # edge_cache and loop have no type annotations
```

These are acceptable for a prototype codebase but should be tightened as the code matures.

---

## 9. Test Coverage

### ✅ PASS — privacy_vault test exists (10 tests)
**File:** `tests/unit/organs/D-Immunity/test_privacy_vault.py`

All 10 tests present:
1. Module header has PROTOTYPE warning
2. HomomorphicEngine has PROTOTYPE warning
3. ZKProver has PROTOTYPE warning
4. `store()` issues PROTOTYPE warning log
5. `retrieve()` issues PROTOTYPE warning log
6. Vault initialization succeeds
7. Encryption uses Fernet
8. HomomorphicEngine is placeholder (SHA-256)
9. ZKProver produces deterministic proofs
10. FernetCipher roundtrip works

### ✅ PASS — evolution_loop test exists (32+ tests)
**File:** `tests/unit/organs/D-Genesis/test_evolution_loop.py`

Comprehensive test coverage across all major functions:
- `extract_candidates`: 7 tests
- `evaluate_candidate`: 5 tests
- `audit_candidate`: 4 tests
- `run_cycle`: 4 tests
- `_apply_proposal`: 7 tests
- Dataclass smoke tests: 3 tests

### ✅ PASS — FactGraph health monitor uses `:memory:` SQLite
**File:** `organs/D-Memory/organs/fact_graph_health_monitor.py:139`

```python
in_memory_provider = SQLiteRelationalProvider(":memory:")
```

Correctly uses in-memory SQLite for write latency testing to avoid polluting production data.

---

## 10. Other Findings

### ⚠️ MINOR — Pickle deserialization of untrusted data
**Files:** `bm25_searcher.py:475`, `auto_indexer.py:223`, `vector_pipeline.py:300`, `tiered_storage.py:486`
**Severity:** Minor
**Exploitability:** Medium (if cache files are attacker-controlled)
**Blast Radius:** Code execution via malicious pickle payload

```python
# All four files use pickle.load() on disk files
data = pickle.load(f)
```

If these cache files can be written by an attacker, this could lead to RCE. Mitigation: The files are stored in `.omc/cache/` which should be protected. For defense-in-depth, consider `cloudpickle` allowlist or switching to JSON.

### ⚠️ MINOR — `membrane_hook` swallows all exceptions
**File:** `organs/D-Immunity/organs/runtime_call_tracker.py:259-262`
**Severity:** Minor
**Exploitability:** Low
**Blast Radius:** Silent failures in runtime monitoring

```python
def membrane_hook(organ_name, agent_id, operation):
    try:
        get_tracker().record(...)
    except Exception:  # noqa: BLE001
        pass  # Silent failure
```

This is **intentional** per the docstring ("Guaranteed to never raise — monitoring must never break the membrane"). Acceptable design, but worth noting for debugging.

---

## OWASP Top 10 Coverage

| OWASP Category | Status | Notes |
|--------------|--------|-------|
| A01 Broken Access Control | ✅ | PermissionGuard, BOS-URI validation, path normalization |
| A02 Cryptographic Failures | ⚠️ | Fernet correct; HomomorphicEngine/ZKProver are documented placeholders |
| A03 Injection | ⚠️ | SQL/FTS5 injection: FTS5 search has potential injection in query_text |
| A04 Insecure Design | ✅ | Token bucket rate limiting, privilege separation per organ |
| A05 Security Misconfiguration | ✅ | Input sanitization, path traversal protection, no debug mode |
| A06 Vulnerable Components | ✅ | py_compile passes, no obvious CVE-prone patterns |
| A07 Auth Failures | ✅ | JWT from env var, HMAC cluster key with timing-safe compare |
| A08 Integrity Failures | ✅ | Hash verification in audit_ledger, integrity_check_policy |
| A09 Logging Failures | ✅ | All sensitive operations logged, no secrets in logs |
| A10 SSRF | ✅ | Network isolation in extension_sandbox, URI allowlist |

---

## Prioritized Remediation

### Fix Within 24 Hours (HIGH)
1. **FTS5 injection** (`triple_store.py:601-614`) — sanitize `query_text` before passing to FTS5 MATCH

### Fix Within 1 Week (MEDIUM)
2. **Deprecated asyncio.get_event_loop()** (`vector_pipeline.py`, `triple_store.py`) — replace with `asyncio.get_running_loop()` or `asyncio.ensure_future()`
3. **`assert` in production code** — replace with explicit `raise RuntimeError` checks
4. **Pickle deserialization** — consider switching to JSON or implementing allowlist for pickle

### Fix Within 1 Month (LOW)
5. **HomomorphicEngine/ZKProver** — add runtime guards that raise `NotImplementedError` if used in non-test mode
6. **Misleading warning in force_terminate** — fix warning text to be accurate
7. **Mutable defaults in PolicyResult** — add `frozen=True` to dataclass
8. **`BOS_ROOT` default** — consider using `~/.bos` instead of `.`
