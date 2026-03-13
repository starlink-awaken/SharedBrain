# Health/Status/Metrics Truthfulness — Quick Summary

## Overview
Phase 1 health monitoring has structural issues: tests pass because they verify JSON schema, not data truthfulness. Multiple subsystems report misleading status that cannot be verified at runtime.

## 8 MISLEADING OUTPUTS FOUND

| # | Issue | Location | Impact | Fix Priority |
|---|-------|----------|--------|--------------|
| 1 | Daemon always "healthy" | api.py:584 | Hardcoded status ignores router/session availability | 🔴 P1 |
| 2 | Workers "healthy" when missing | api.py:520-545 | Inconsistent: DB missing → "healthy", DB error → "unknown" | 🔴 P3 |
| 3 | EU balance hardcoded to env | api.py:728 | Never reads from EnergyLedger; alerts can't trigger | 🔴 P2 |
| 4 | CLI reports "available" for unverified subsystems | status.py | Only checks if .py files exist, not if they work | 🔴 P4 |
| 5 | Worker count always 0 in CLI | status.py:_probe_workers | Intentionally doesn't load WorkerRegistry; no real count | 🟡 P4 |
| 6 | Alert metrics never populated | config/alerts.yaml | worker_error_rate, p99_latency_ms, daemon_healthy not recorded | 🔴 P5 |
| 7 | Daemon healthiness field inconsistent | Multiple files | HealthStatus enum vs string vs human text across codebase | 🟡 Info |
| 8 | No subsystem operational checks | status.py | "passive" mode = doesn't verify module can actually be imported | 🟡 P4 |

## TRUSTWORTHY COMPONENTS ✅

- **Daemon uptime**: Uses `time.monotonic()`, accurate
- **/health/simple**: Liveness probe always correct (just checks if process alive)
- **/ready**: Checks storage and router availability correctly
- **Database integrity**: Uses PRAGMA integrity_check, honest reporting
- **Port probes**: Socket-level TCP checks (bos status)
- **HTTP response schema**: Contracts are validated by tests

## TOP 5 FIXES (PRIORITY ORDER)

### 1. Remove Hardcoded Daemon Status (P1)
```python
# api.py:584 — Change from:
"daemon": {"status": "healthy", "uptime_seconds": uptime}

# To:
"daemon": {
    "status": "degraded" if not (_router_available and _session_manager_available) else "healthy",
    "uptime_seconds": uptime,
    "router_available": _router_available,
    "session_manager_available": _session_manager_available,
}
```

### 2. Connect EU Balance to EnergyLedger (P2)
```python
# api.py:728 — Change from:
eu_balance = float(os.environ.get("BOS_EU_BALANCE", "0"))

# To:
try:
    from nucleus.Z_Microkernel.organs.energy_ledger import EnergyLedger
    eu_balance = EnergyLedger.get_instance().get_current_balance()
except:
    eu_balance = float(os.environ.get("BOS_EU_BALANCE", "0"))
```

### 3. Fix Worker Status Consistency (P3)
```python
# api.py:520-545 — Change from:
if not _DISCOVERY_DB.exists():
    return {"status": "healthy", "active_count": 0}  # Wrong!

# To:
if not _DISCOVERY_DB.exists():
    return {"status": "unknown", "active_count": 0, "reason": "discovery_db_not_created"}
# And report "degraded" when DB OK but no workers found:
return {"status": "degraded" if count == 0 else "healthy", "active_count": count}
```

### 4. Implement Real Subsystem Checks in CLI (P4)
```python
# status.py:_probe_metrics() — Change from:
return {"available": True, "mode": "passive"}  # Only checked filesystem

# To:
try:
    from organs.D_Monitoring.organs.metrics_collector import get_metrics_collector
    collector = get_metrics_collector()
    return {"available": True, "operational": True, "mode": "active"}
except:
    return {"available": False, "operational": False, "error": str(e)}
```

### 5. Populate Missing Alert Metrics (P5)
```yaml
# config/alerts.yaml references these but they're never populated:
# - worker_error_rate
# - p99_latency_ms  
# - daemon_healthy

# Fix: Wire these from actual subsystems in metrics_endpoint()
# See full audit report for implementation options
```

## TEST IMPLICATIONS

Current tests pass but are insufficient:
- ✅ `test_health_daemon_always_healthy()` — Passes but tests hardcoded value
- ✅ `test_health_returns_200()` — Passes but doesn't verify truthfulness
- ❌ NO TESTS verify that degraded status is actually triggered when subsystems fail

## DEPLOYMENT IMPACT

**Risk Level**: MEDIUM
- Users see "HEALTHY" when core subsystems are actually offline
- Monitoring/alerting rules don't fire because metrics never populate
- CLI status output shows "available" for broken subsystems

## RECOMMENDATION

Apply fixes in order P1→P5 before recommending Phase 1 for production. Tests should be updated to verify truth (e.g., "when router unavailable, daemon should report degraded"), not just schema compliance.

---

**Report**: See HEALTH_STATUS_METRICS_AUDIT_2026-03-14.md for full technical details with code line numbers.
