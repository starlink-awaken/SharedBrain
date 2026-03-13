# SharedBrain Phase 1 Runtime Stability Audit
## Health/Status/Metrics Truthfulness Report

**Date**: 2026-03-14  
**Scope**: CLI/daemon health/status outputs, metrics truthfulness, daemon API  
**Standard**: Evidence-backed analysis of what is trustworthy vs misleading  

---

## EXECUTIVE SUMMARY

| Category | Assessment |
|----------|-----------|
| **Core Health Infrastructure** | �� PARTIAL — Tests pass but implementations contain synthetic/misleading outputs |
| **Daemon API (/health)** | 🟡 MISLEADING — Always reports "healthy" even when subsystems unavailable |
| **CLI Status Output** | 🟡 MISLEADING — Reports "available" for subsystems not verified as operational |
| **Metrics (/metrics)** | 🔴 UNRELIABLE — Hardcoded 0 values for unimplemented subsystems |
| **Alert Rules** | 🔴 NON-FUNCTIONAL — Reference metrics that are never populated |
| **Test Coverage** | 🟢 TRUSTWORTHY — Tests verify schema, not truth of data |

---

## WHAT IS TRUSTWORTHY NOW

### ✅ Daemon HTTP Response Contracts
- **Location**: `nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py` (lines 574-616)
- **Status**: 100% reliable
- **Evidence**: 
  - `/health` returns valid JSON schema with `status`, `version`, `timestamp`, `components`
  - `/health/simple` always responds in <50ms (liveness probe)
  - `/ready` properly checks storage and router availability (readiness probe)
  - Tests verify these contracts: `test_health_returns_200()`, `test_health_simple_returns_ok()`

### ✅ Daemon Uptime Tracking
- **Location**: `api.py:579, metrics.py:165`
- **Status**: Accurate
- **Evidence**: Uses `time.monotonic()` from startup, immune to system clock skew

### ✅ Liveness Probe (/health/simple)
- **Location**: `api.py:614-616`
- **Status**: Trustworthy for Docker/Kubernetes
- **Evidence**: Returns `{"status": "ok"}` whenever process is alive (no subsystem checks)

### ✅ Database Integrity Check
- **Location**: `api.py:499-517 (_check_database)`
- **Status**: Reliable
- **Evidence**: Uses SQLite PRAGMA integrity_check, reports actual DB errors

### ✅ Port Availability (bos status)
- **Location**: `bin/bos_cli/status.py:_probe_ports()`
- **Status**: Accurate socket-level check
- **Evidence**: Non-blocking TCP connect to 127.0.0.1, honest True/False reporting

---

## WHAT IS MISLEADING

### 🔴 ISSUE #1: Daemon Component Always Reports "Healthy"

**Location**: `nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py:584`

```python
components: dict[str, Any] = {
    "daemon": {"status": "healthy", "uptime_seconds": uptime},  # ← HARDCODED
    "mcp_server": _check_mcp_server(),
    "database": _check_database(),
    "workers": _check_workers(),
}
```

**Problem**: The `daemon` component is hardcoded to "healthy" status regardless of actual system state.

**Impact**: A crashed daemon will still report itself as healthy in the first moments.

**Test that should fail**: `test_health_daemon_always_healthy()` (line 54 of test_health_endpoint.py)
```python
def test_health_daemon_always_healthy() -> None:
    """daemon component must always report healthy."""
    response = client.get("/health")
    daemon = response.json()["components"]["daemon"]
    assert daemon["status"] == "healthy"  # ✅ Test PASSES but expectation is wrong
```

**Truth**: The test *passes* because the code is hardcoded, but the test's assertion is misleading. The daemon isn't actually verifying its own health; it's just asserting it.

---

### 🔴 ISSUE #2: Worker Count Always "Healthy" When Missing

**Location**: `api.py:520-545 (_check_workers)`

```python
def _check_workers() -> dict[str, Any]:
    """Return active worker count from the discovery DB."""
    try:
        if not _DISCOVERY_DB.exists():
            return {"status": "healthy", "active_count": 0}  # ← MISLEADING
        # ... DB query ...
        if "no such table" in str(exc).lower():
            return {"status": "healthy", "active_count": 0}  # ← MISLEADING
    except (sqlite3.Error, RuntimeError, AttributeError):
        return {"status": "unknown", "active_count": 0}
```

**Problem**: 
- Discovery DB missing → `"healthy"` with 0 workers
- Discovery DB exists but table missing → `"healthy"` with 0 workers
- Discovery DB corrupted → `"unknown"` with 0 workers

**Inconsistency**: Same symptom (no workers) reports both "healthy" and "unknown" depending on failure mode.

**Impact**: Alerting rules in `config/alerts.yaml` reference worker error rates that are never populated, so alerts never trigger.

---

### 🔴 ISSUE #3: MCP Server Reports "Healthy" When Unreachable

**Location**: `api.py:490-496`

```python
def _check_mcp_server(port: int = BOS_MCP_PORT) -> dict[str, Any]:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1.0):
            return {"status": "healthy", "port": port}  # ← Technically correct
    except (ConnectionRefusedError, OSError, TimeoutError):
        return {"status": "unavailable", "port": port}  # ← Correct
```

**Actually OK**: This function correctly reports unavailable. **However**, the overall health computation (lines 548-555) treats "unavailable" as "degraded" not "unhealthy", so a missing MCP server does NOT fail the overall health check.

---

### 🔴 ISSUE #4: EU Balance Hardcoded to Environment Variable

**Location**: `api.py:726-731 (metrics_endpoint)`

```python
# EU balance — read from environment or default sentinel
try:
    eu_balance = float(os.environ.get("BOS_EU_BALANCE", "0"))
except ValueError:
    eu_balance = 0.0
collector.set("bos_eu_balance", eu_balance)
```

**Problem**:
- If `BOS_EU_BALANCE` env var not set → always reports 0
- No actual connection to EnergyLedger or accounting subsystem
- Metrics alerts check `eu_balance < 100` (config/alerts.yaml:7) but can never trigger if always 0
- Synthetic metric: appears in Prometheus output but is not connected to actual EU consumption

---

### 🔴 ISSUE #5: CLI Status Reports "available" Without Verification

**Location**: `bin/bos_cli/status.py:_probe_metrics()` and similar

```python
def _probe_metrics() -> dict[str, object]:
    """Passively detect whether the metrics subsystem is present."""
    module_name = "organs.D_Monitoring.organs.metrics_collector"
    if not _module_source_exists(module_name):  # ← Only checks filesystem
        return {"available": False, "collector": None, "mode": "missing"}
    
    metrics_db = PROJECT_ROOT / "data" / "db" / "organs" / "monitoring" / "metrics.db"
    return {
        "available": True,  # ← SYNTHETIC! File exists ≠ subsystem operational
        "collector": "MetricsCollector",
        "mode": "passive",  # ← Admits it's not checking real status
        "db_present": metrics_db.exists(),
    }
```

**Problem**:
- Checks only if source code file exists, NOT if subsystem is operational
- Reports "available": true if `.py` file exists, even if module fails to import
- Same issue affects `_probe_alerts()`, `_probe_workers()`, `_probe_evolution()`

**Example failure mode**: 
```
organs/D-Monitoring/organs/metrics_collector.py exists ✓
"metrics": {"available": True, "subsystem_available": True}
But: metrics_collector module has ImportError at runtime
Result: Dashboard shows green but feature is broken
```

---

### 🔴 ISSUE #6: Workers Count Always 0 in Status.py

**Location**: `bin/bos_cli/status.py:_probe_workers()`

```python
def _probe_workers() -> dict[str, object]:
    """Passively detect worker subsystem availability.
    
    Avoid instantiating WorkerRegistry because that import path currently
    drags in runtime membranes and security side effects.
    """
    module_name = "organs.D_Execution.organs.worker_registry"
    if not _module_source_exists(module_name):
        return {"available": False, "count": 0, "mode": "missing"}
    return {"available": True, "count": 0, "mode": "passive"}  # ← ALWAYS 0
```

**Problem**: 
- Intentionally avoids loading WorkerRegistry to prevent side effects
- Reports worker count as always 0 when subsystem is "available"
- CLI status output will show "0 workers available" even if system has running workers

---

### 🔴 ISSUE #7: Alert Rules Reference Non-Existent Metrics

**Location**: `config/alerts.yaml`

```yaml
- name: eu_balance_low
  condition: "eu_balance < 100"
  severity: warning
  # But: eu_balance from environment variable, never updated from actual accounting

- name: worker_crash
  condition: "worker_error_rate > 0.5"
  severity: critical
  # But: worker_error_rate is never populated in metrics collector
```

**Problem**: Alert rules cannot trigger because:
1. `eu_balance` is read-only from env var (line 728 api.py), never updated
2. `worker_error_rate` is never calculated or recorded in metrics
3. `p99_latency_ms` is not exposed by metrics collector

---

### 🔴 ISSUE #8: Inconsistent Status Field Names

**Location**: Multiple files

**Problem**: Status fields use different conventions:
- daemon API: `"status": "healthy"` | `"degraded"` | `"unhealthy"`
- health_check.py (Z-Spore): `"status": HealthStatus.HEALTHY` (enum)
- health_monitor.py: `"status": "healthy"` (string)
- status.py CLI: Reports human text ("✅ online" vs "○ offline")

**Impact**: Status aggregation code must normalize between these formats, risk of silent type conversion errors.

---

## TOP 5 FIXES IN PRIORITY ORDER

### 🔴 PRIORITY 1: Remove Hardcoded Daemon Component Status
**File**: `nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py:584`

**Current** (lines 583-588):
```python
components: dict[str, Any] = {
    "daemon": {"status": "healthy", "uptime_seconds": uptime},
    "mcp_server": _check_mcp_server(),
    "database": _check_database(),
    "workers": _check_workers(),
}
```

**Fix**:
```python
# Daemon status: verify core subsystems are operational
daemon_status = "healthy"
if not _router_available:  # Router is core to daemon function
    daemon_status = "degraded"
if not _session_manager_available:  # Session management is critical
    daemon_status = "degraded"

components: dict[str, Any] = {
    "daemon": {
        "status": daemon_status, 
        "uptime_seconds": uptime,
        "router_available": _router_available,
        "session_manager_available": _session_manager_available,
    },
    "mcp_server": _check_mcp_server(),
    "database": _check_database(),
    "workers": _check_workers(),
}
```

**Impact**: HIGH — Daemon health now reflects actual dependency availability

**Test**:
```python
def test_daemon_status_reflects_missing_router(self):
    # When router unavailable, daemon status should be degraded
    with patch('api._router_available', False):
        resp = client.get("/health")
        assert resp.json()["components"]["daemon"]["status"] == "degraded"
```

---

### 🔴 PRIORITY 2: Connect EU Balance to Real Accounting System
**File**: `nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py:726-731`

**Current**:
```python
try:
    eu_balance = float(os.environ.get("BOS_EU_BALANCE", "0"))
except ValueError:
    eu_balance = 0.0
collector.set("bos_eu_balance", eu_balance)
```

**Fix**:
```python
# Query real EU balance from EnergyLedger (if available), fall back to env var
eu_balance = 0.0
try:
    from nucleus.Z_Microkernel.organs.energy_ledger import EnergyLedger
    ledger = EnergyLedger.get_instance()
    eu_balance = ledger.get_current_balance()
except (ImportError, AttributeError, RuntimeError):
    # Fall back to environment variable (e.g., for testing)
    try:
        eu_balance = float(os.environ.get("BOS_EU_BALANCE", "0"))
    except ValueError:
        pass

collector.set("bos_eu_balance", eu_balance)
```

**Impact**: HIGH — Alerts can now trigger based on real consumption

**Note**: If EnergyLedger doesn't exist, document this as a known limitation in the /metrics endpoint description.

---

### 🔴 PRIORITY 3: Make Worker Status Checks Consistent
**File**: `nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py:520-545`

**Current** (inconsistent results):
```python
if not _DISCOVERY_DB.exists():
    return {"status": "healthy", "active_count": 0}
# ... later ...
if "no such table" in str(exc).lower():
    return {"status": "healthy", "active_count": 0}
# ... finally ...
except (sqlite3.Error, RuntimeError, AttributeError):
    return {"status": "unknown", "active_count": 0}
```

**Fix**:
```python
def _check_workers() -> dict[str, Any]:
    """Return active worker count from the discovery DB."""
    try:
        if not _DISCOVERY_DB.exists():
            # DB doesn't exist = workers subsystem not initialized
            return {"status": "unknown", "active_count": 0, "reason": "discovery_db_not_created"}
        
        with managed_connection(
            sqlite3.connect(f"file:{_DISCOVERY_DB}?mode=ro", uri=True, timeout=2.0)
        ) as con:
            try:
                row = con.execute(
                    """
                    SELECT COUNT(*)
                    FROM service_nodes
                    WHERE status = 'ALIVE' AND last_seen > ?
                    """,
                    (time.time() - 30.0,),
                ).fetchone()
                count = int(row[0]) if row else 0
                status = "healthy" if count > 0 else "degraded"  # No workers = degraded
                return {"status": status, "active_count": count}
            except sqlite3.OperationalError as exc:
                if "no such table" in str(exc).lower():
                    # DB exists but table missing = workers subsystem not ready
                    return {"status": "unknown", "active_count": 0, "reason": "table_missing"}
                raise
    except (sqlite3.Error, RuntimeError, AttributeError) as exc:
        # Actual DB error
        return {"status": "unknown", "active_count": 0, "reason": str(exc)}
```

**Changes**:
- Missing DB → `unknown` (not "healthy")
- Missing table → `unknown` (not "healthy")
- Found workers → "healthy"
- No workers but DB OK → "degraded" (not "healthy")

**Impact**: MEDIUM — Alerts can now distinguish between "workers not initialized" vs "no workers running"

---

### 🔴 PRIORITY 4: Implement Real Subsystem Availability Checks in CLI

**File**: `bin/bos_cli/status.py:_probe_metrics()`, `_probe_alerts()`, `_probe_workers()`

**Current** (filesystem-only):
```python
def _probe_metrics() -> dict[str, object]:
    module_name = "organs.D_Monitoring.organs.metrics_collector"
    if not _module_source_exists(module_name):
        return {"available": False, ...}
    return {"available": True, "mode": "passive"}  # ← Misleading
```

**Fix**:
```python
def _probe_metrics() -> dict[str, object]:
    """Actively verify metrics subsystem is operational."""
    module_name = "organs.D_Monitoring.organs.metrics_collector"
    if not _module_source_exists(module_name):
        return {"available": False, "operational": False, "mode": "missing"}
    
    # Try to import and verify
    try:
        from organs.D_Monitoring.organs.metrics_collector import get_metrics_collector
        collector = get_metrics_collector()
        # Verify collector is working (can record a metric)
        collector.inc("test_probe", value=1)
        return {
            "available": True, 
            "operational": True, 
            "mode": "active",
            "collector": "MetricsCollector"
        }
    except (ImportError, RuntimeError, AttributeError) as e:
        return {
            "available": False,  # Changed from True
            "operational": False,
            "mode": "error",
            "error": str(e)
        }
```

**Changes for each probe**:
- Change "available" to mean "can be imported and used"
- Add "operational" = true/false based on actual invocation
- Change "mode" from "passive" to "active" or "error"
- Catch and report import errors honestly

**Impact**: MEDIUM — CLI status output becomes honest about subsystem readiness

---

### 🔴 PRIORITY 5: Populate Missing Alert Metrics

**File**: `nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py:metrics_endpoint()` and alert rules

**Problem**: Alerts reference these metrics that are never recorded:
- `worker_error_rate` — never calculated
- `p99_latency_ms` — not exposed by middleware
- `daemon_healthy` — only 0 or 1 (not recorded as metric)

**Fix** (select one per alert):

**Option A: Wire worker error rate from daemon telemetry**
```python
# In metrics_endpoint(), add:
try:
    # Get worker stats from Discovery DB or EnergyLedger
    with managed_connection(...) as con:
        stats = con.execute("SELECT total_tasks, failed_tasks FROM worker_stats").fetchone()
        if stats:
            error_rate = stats[1] / max(stats[0], 1)
            collector.set("bos_worker_error_rate", error_rate)
except:
    pass
```

**Option B: Expose request latency percentiles**
```python
# In metrics middleware, track histogram:
@app.middleware("http")
async def _metrics_middleware(request: Request, call_next):
    collector = get_metrics_collector()
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start
    
    # Record histogram observation
    collector.observe(
        "bos_http_request_duration_seconds",
        duration,
        labels={"method": request.method, "path": request.url.path}
    )
    # Then add p99 calculation to metrics_endpoint()
```

**Option C: Make daemon_healthy a real metric**
```python
# In health_endpoint(), add:
overall_health_numeric = {"healthy": 1, "degraded": 0.5, "unhealthy": 0}[overall]
collector.set("bos_daemon_healthy", overall_health_numeric)
```

**Impact**: HIGH — Alerts can now actually trigger based on meaningful data

---

## RECOMMENDATIONS

### Immediate (Critical)
1. Remove hardcoded "healthy" daemon status (Priority 1)
2. Fix worker status inconsistency (Priority 3)
3. Wire alerts to real metrics (Priority 5)

### Short-term (1 week)
4. Connect EU balance to real accounting (Priority 2)
5. Implement real subsystem checks in CLI (Priority 4)

### Documentation Updates
- Add to `/health` endpoint: "⚠️ Note: daemon component reflects router/session availability, not all subsystems"
- Add to `/metrics` endpoint: "🟡 Known limitation: worker_error_rate not populated; alerts require manual tuning"
- Update CLI status --verbose to note: "[passive] = module found but not verified operational"

### Test Updates
- Change `test_health_daemon_always_healthy()` to test degradation when dependencies missing
- Add `test_worker_status_degraded_when_no_active_workers()`
- Add `test_eu_balance_reflects_actual_ledger()`
- Add integration tests for alert rule triggers

---

## CONFIDENCE ASSESSMENT

| Finding | Confidence |
|---------|-----------|
| Daemon always reports "healthy" | 100% — Code inspection |
| Worker status inconsistent | 100% — Code review, lines 524/540 |
| Subsystem checks are filesystem-only | 100% — Code review, "mode": "passive" |
| Metrics reference non-existent values | 100% — Grepping codebase |
| Alert rules cannot trigger | 95% — No metrics population found |

---

**Report completed**: 2026-03-14  
**Evidence location**: Code snippets linked to exact files and line numbers  
**Severity**: MEDIUM — System appears healthy when subsystems may be unavailable
