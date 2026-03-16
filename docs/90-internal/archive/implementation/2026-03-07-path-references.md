---
Type: Internal
Status: ACTIVE
Layer: L4
Summary: Path references that need to be updated to use ProjectPaths module
Created: '2026-03-07'
Updated: '2026-03-07'
Tags:
  - migration
  - path-references
  - phase-3
Authority: docs/AGENTS.md
---

# Path References To Update

This document lists all hardcoded database and log paths that should be updated
to use the `ProjectPaths` module.

## Summary

- **Files with hardcoded paths**: 21
- **Total path references**: 53

## Files Requiring Updates

### `bin/devtools/fixers/fix_test_sem_orch.py`

**References found**: 2

- Line 8: `nucleus/Z-Spore/seeds/roles.db`
  ```python
  roles_db = os.path.join(_project_root, "nucleus/Z-Spore/seeds/roles.db")
  ```

- Line 21: `nucleus/Z-Spore/seeds/roles.db`
  ```python
  roles_db = os.path.join(_project_root, "nucleus/Z-Spore/seeds/roles.db")
  ```

### `bin/devtools/health_dashboard.py`

**References found**: 12

- Line 33: `data/organs/economy/ACT-metabolic.db`
  ```python
  - data/organs/economy/ACT-metabolic.db   (EU balance & metabolism)
  ```

- Line 33: `data/organs/economy/ACT-metabolic.db`
  ```python
  - data/organs/economy/ACT-metabolic.db   (EU balance & metabolism)
  ```

- Line 34: `data/organs/immunity/audit_log.db`
  ```python
  - data/organs/immunity/audit_log.db       (immune / threat events)
  ```

- Line 34: `data/organs/immunity/audit_log.db`
  ```python
  - data/organs/immunity/audit_log.db       (immune / threat events)
  ```

- Line 35: `data/organs/memory/traces.db`
  ```python
  - data/organs/memory/traces.db            (neural trace stream)
  ```

- Line 35: `data/organs/memory/traces.db`
  ```python
  - data/organs/memory/traces.db            (neural trace stream)
  ```

- Line 238: `data/organs/economy/ACT-metabolic.db`
  ```python
  - data/organs/economy/ACT-metabolic.db   (EU balance & metabolism)
  ```

- Line 238: `data/organs/economy/ACT-metabolic.db`
  ```python
  - data/organs/economy/ACT-metabolic.db   (EU balance & metabolism)
  ```

- Line 239: `data/organs/immunity/audit_log.db`
  ```python
  - data/organs/immunity/audit_log.db       (immune / threat events)
  ```

- Line 239: `data/organs/immunity/audit_log.db`
  ```python
  - data/organs/immunity/audit_log.db       (immune / threat events)
  ```

- Line 240: `data/organs/memory/traces.db`
  ```python
  - data/organs/memory/traces.db            (neural trace stream)
  ```

- Line 240: `data/organs/memory/traces.db`
  ```python
  - data/organs/memory/traces.db            (neural trace stream)
  ```

### `nucleus/Z-Spore/engine/health_check.py`

**References found**: 2

- Line 340: `data/organs/immunity/threats.db`
  ```python
  db_path = os.path.join(bos_root, "data/organs/immunity/threats.db")
  ```

- Line 340: `data/organs/immunity/threats.db`
  ```python
  db_path = os.path.join(bos_root, "data/organs/immunity/threats.db")
  ```

### `nucleus/Z-Spore/engine/vector_indexer.py`

**References found**: 2

- Line 27: `data/organs/memory/semantic_index.db`
  ```python
  self.db_path = "data/organs/memory/semantic_index.db"
  ```

- Line 27: `data/organs/memory/semantic_index.db`
  ```python
  self.db_path = "data/organs/memory/semantic_index.db"
  ```

### `organs/D-Economy/organs/energy_optimizer.py`

**References found**: 2

- Line 86: `data/organs/economy/economy.db`
  ```python
  "BOS_ECONOMY_DB", "data/organs/economy/economy.db"
  ```

- Line 86: `data/organs/economy/economy.db`
  ```python
  "BOS_ECONOMY_DB", "data/organs/economy/economy.db"
  ```

### `organs/D-Excretion/organs/garbage_collector.py`

**References found**: 2

- Line 60: `data/organs/excretion/archives.db`
  ```python
  "D-Excretion": self.root / "data/organs/excretion/archives.db",
  ```

- Line 60: `data/organs/excretion/archives.db`
  ```python
  "D-Excretion": self.root / "data/organs/excretion/archives.db",
  ```

### `organs/D-Execution/organs/perception_manager.py`

**References found**: 2

- Line 64: `data/organs/execution/execution.db`
  ```python
  "BOS_EXECUTION_DB", "data/organs/execution/execution.db"
  ```

- Line 64: `data/organs/execution/execution.db`
  ```python
  "BOS_EXECUTION_DB", "data/organs/execution/execution.db"
  ```

### `organs/D-Execution/organs/semantic_orchestrator.py`

**References found**: 1

- Line 195: `nucleus/Z-Spore/seeds/roles.db`
  ```python
  roles_db = os.path.join(_project_root, "nucleus/Z-Spore/seeds/roles.db")
  ```

### `organs/D-Immunity/organs/audit_ledger.py`

**References found**: 2

- Line 124: `data/organs/immunity/audit.db`
  ```python
  def __init__(self, db_path: str = "data/organs/immunity/audit.db"):
  ```

- Line 124: `data/organs/immunity/audit.db`
  ```python
  def __init__(self, db_path: str = "data/organs/immunity/audit.db"):
  ```

### `organs/D-Immunity/organs/bayesian_updater.py`

**References found**: 2

- Line 23: `nucleus/data/db/core/performance.db`
  ```python
  self.perf_db = "nucleus/data/db/core/performance.db"
  ```

- Line 23: `nucleus/data/db/core/performance.db`
  ```python
  self.perf_db = "nucleus/data/db/core/performance.db"
  ```

### `organs/D-Immunity/organs/resource_lock.py`

**References found**: 2

- Line 31: `nucleus/data/db/core/resource_locks.db`
  ```python
  self.db_path = db_path or os.path.join(root, "nucleus/data/db/core/resource_locks.db")
  ```

- Line 31: `nucleus/data/db/core/resource_locks.db`
  ```python
  self.db_path = db_path or os.path.join(root, "nucleus/data/db/core/resource_locks.db")
  ```

### `organs/D-Memory/organs/config.py`

**References found**: 2

- Line 75: `data/organs/immunity/ACT-audit.db`
  ```python
  AUDIT_DB: str = os.environ.get("BOS_AUDIT_DB", "data/organs/immunity/ACT-audit.db")
  ```

- Line 75: `data/organs/immunity/ACT-audit.db`
  ```python
  AUDIT_DB: str = os.environ.get("BOS_AUDIT_DB", "data/organs/immunity/ACT-audit.db")
  ```

### `organs/D-Memory/organs/cross_domain_analyzer.py`

**References found**: 2

- Line 89: `nucleus/data/db/core/microkernel.db`
  ```python
  "BOS_MICROKERNEL_DB", "nucleus/data/db/core/microkernel.db"
  ```

- Line 89: `nucleus/data/db/core/microkernel.db`
  ```python
  "BOS_MICROKERNEL_DB", "nucleus/data/db/core/microkernel.db"
  ```

### `organs/D-Memory/organs/information_pipeline.py`

**References found**: 2

- Line 62: `data/organs/memory/memory.db`
  ```python
  self.db_path = db_path or os.environ.get("BOS_MEMORY_DB", "data/organs/memory/memory.db")
  ```

- Line 62: `data/organs/memory/memory.db`
  ```python
  self.db_path = db_path or os.environ.get("BOS_MEMORY_DB", "data/organs/memory/memory.db")
  ```

### `organs/D-Memory/organs/role_runtime_state.py`

**References found**: 4

- Line 167: `data/organs/memory/role_state.db`
  ```python
  def __init__(self, db_path: str = "data/organs/memory/role_state.db"):
  ```

- Line 167: `data/organs/memory/role_state.db`
  ```python
  def __init__(self, db_path: str = "data/organs/memory/role_state.db"):
  ```

- Line 266: `data/organs/memory/checkpoints.db`
  ```python
  db_path = os.path.join(root, "data/organs/memory/checkpoints.db")
  ```

- Line 266: `data/organs/memory/checkpoints.db`
  ```python
  db_path = os.path.join(root, "data/organs/memory/checkpoints.db")
  ```

### `organs/D-Memory/organs/smart_cache.py`

**References found**: 2

- Line 92: `data/organs/memory/memory.db`
  ```python
  self.db_path = db_path or os.environ.get("BOS_MEMORY_DB", "data/organs/memory/memory.db")
  ```

- Line 92: `data/organs/memory/memory.db`
  ```python
  self.db_path = db_path or os.environ.get("BOS_MEMORY_DB", "data/organs/memory/memory.db")
  ```

### `tests/chaos/test_chaos_e2e_trace_immune.py`

**References found**: 2

- Line 66: `data/organs/immunity/frozen_agents.db`
  ```python
  frozen_db = self.test_root / "data/organs/immunity/frozen_agents.db"
  ```

- Line 66: `data/organs/immunity/frozen_agents.db`
  ```python
  frozen_db = self.test_root / "data/organs/immunity/frozen_agents.db"
  ```

### `tests/chaos/test_db_wal_chaos.py`

**References found**: 2

- Line 13: `data/organs/immunity/chaos_test.db`
  ```python
  TEST_DB = "data/organs/immunity/chaos_test.db"
  ```

- Line 13: `data/organs/immunity/chaos_test.db`
  ```python
  TEST_DB = "data/organs/immunity/chaos_test.db"
  ```

### `tests/chaos/test_immune_auto_heal.py`

**References found**: 2

- Line 19: `data/organs/immunity/frozen_agents.db`
  ```python
  self.frozen_db = os.path.join(self.test_root, "data/organs/immunity/frozen_agents.db")
  ```

- Line 19: `data/organs/immunity/frozen_agents.db`
  ```python
  self.frozen_db = os.path.join(self.test_root, "data/organs/immunity/frozen_agents.db")
  ```

### `tests/chaos/test_role_state_persistence.py`

**References found**: 2

- Line 15: `data/organs/memory/persistence_test.db`
  ```python
  DB_PATH = "data/organs/memory/persistence_test.db"
  ```

- Line 15: `data/organs/memory/persistence_test.db`
  ```python
  DB_PATH = "data/organs/memory/persistence_test.db"
  ```

### `tests/performance/test_async_lock_stress.py`

**References found**: 2

- Line 22: `nucleus/data/db/core/resource_locks.db`
  ```python
  self.db_path = self.test_root / "nucleus/data/db/core/resource_locks.db"
  ```

- Line 22: `nucleus/data/db/core/resource_locks.db`
  ```python
  self.db_path = self.test_root / "nucleus/data/db/core/resource_locks.db"
  ```


## Update Guide

### 1. Add Import

Add this import at the top of each file:

```python
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
```

### 2. Replace Path References

#### Core Databases

```python
# OLD
db_path = "nucleus/data/db/core/sessions.db"

# NEW
db_path = str(ProjectPaths.get_core_db_path("sessions.db"))
```

#### Organ Databases

```python
# OLD
db_path = "data/organs/economy/ACT-metabolic.db"

# NEW
db_path = str(ProjectPaths.get_db_path("economy", "metabolic.db"))
```

#### Log Files

```python
# OLD
log_path = ".crush/logs/crush.log"

# NEW
log_path = str(ProjectPaths.get_log_path("app", "crush.log"))
```

### 3. Test After Updates

```bash
# Run tests to verify
pytest tests/ -v

# Check for any remaining hardcoded paths
python3 bin/devtools/migration/analyze_path_references.py
```

---

**Generated**: 2026-03-07  
**Status**: Phase 3 - Code Reference Updates
