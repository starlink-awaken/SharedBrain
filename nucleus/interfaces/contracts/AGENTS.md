---
Type: ContractSpec
Layer: L2
Domain: nucleus
Status: ACTIVE
Updated: 2026-03-08
Authority: 2
Keywords: [contracts, api, interface, specification, governance, monitoring, storage]
---
# nucleus/interfaces/contracts/ — B-OS API Contract Layer

> Authoritative interface specifications for public B-OS APIs.  
> Root cause fix for 12 API errors found during avatar journey simulation.

## 📋 Purpose

This directory is the **single source of truth** for the public surface of B-OS organs.  
Every method signature, return type, field name, and status enum lives here — not scattered across organ implementations.

If a caller gets a `TypeError` or `AttributeError` from a B-OS organ, the answer is in this directory.

## 📁 Files

| File | What it specifies |
|------|-------------------|
| `storage.py` | `StorageContract` Protocol — standard `record / list / get` interface all storage organs must satisfy |
| `governance.py` | `GovernanceContract` — ADR status enums, transition map, `SQLiteADRStorage`, `CognitiveLoop`, `CommitteeFactory` |
| `monitoring.py` | `MonitoringContract` — `SLORecorder`, `AlertRouter`, `MetricStats`, `RLTrainingHistory` |

## 🔑 Key Gotchas (Root Cause of Journey Errors)

1. **`SLORecorder.get_slo_status()`** — takes **zero** arguments.  
   Calling `.get_slo_status(endpoint)` raises `TypeError`.

2. **`RLTrainingHistory.record_step`** — takes **6 positional args** in exact order:  
   `step, state, action, reward, q_value, epsilon`  
   Import from `organs.D_Monitoring.rl_dashboard`, NOT the organs subpackage root.

3. **`CommitteeFactory`** — uses **classmethods**, NOT `.create()`.  
   Call `CommitteeFactory.advisory_committee()`, not `CommitteeFactory.create("advisory")`.

4. **ADR `transition()`** — only accepts statuses in `ADR_VALID_STATUSES`.  
   Invalid status strings raise `ValueError`.

5. **`StorageContract.record()`** — must return the created record.  
   Returning `None` violates the contract.

## 🧪 Verification

```bash
# Import smoke test
python3 -c "from nucleus.interfaces.contracts import StorageContract, GovernanceContract, MonitoringContract; print('OK')"

# Full unit suite (no regressions)
python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no -x
```

## 🚫 Rules

1. **No implementation code here** — contracts are documentation + Protocol types only.
2. **No imports from `organs/`** — this layer must remain dependency-free (L2 cannot import L3+).
3. **Update this directory when organ signatures change** — contracts must stay in sync.
4. **Every new organ API must be documented here** before callers can use it.

## 🗺️ Layer Position

```
organs/D-* (L3)           ← implement these contracts
    ↑
nucleus/interfaces/contracts/ (L2)   ← YOU ARE HERE — contracts only
    ↑
nucleus/Z-Core (L1)       ← law layer (no changes without RFC)
```
