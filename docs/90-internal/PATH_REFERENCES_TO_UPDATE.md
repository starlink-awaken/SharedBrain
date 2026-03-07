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
---

# Path References To Update

This document lists all hardcoded database and log paths that should be updated
to use the `ProjectPaths` module.

## Summary

- **Files with hardcoded paths**: 69
- **Total path references**: 201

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

**References found**: 18

- Line 32: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  - organs/D-Economy/data/ACT-metabolic.db   (EU balance & metabolism)
  ```

- Line 32: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  - organs/D-Economy/data/ACT-metabolic.db   (EU balance & metabolism)
  ```

- Line 33: `organs/D-Immunity/data/audit_log.db`
  ```python
  - organs/D-Immunity/data/audit_log.db       (immune / threat events)
  ```

- Line 33: `organs/D-Immunity/data/audit_log.db`
  ```python
  - organs/D-Immunity/data/audit_log.db       (immune / threat events)
  ```

- Line 34: `organs/D-Memory/data/traces.db`
  ```python
  - organs/D-Memory/data/traces.db            (neural trace stream)
  ```

- Line 34: `organs/D-Memory/data/traces.db`
  ```python
  - organs/D-Memory/data/traces.db            (neural trace stream)
  ```

- Line 170: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  db_path = os.path.join(root, "organs/D-Economy/data/ACT-metabolic.db")
  ```

- Line 170: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  db_path = os.path.join(root, "organs/D-Economy/data/ACT-metabolic.db")
  ```

- Line 186: `organs/D-Immunity/data/audit_log.db`
  ```python
  db_path = os.path.join(root, "organs/D-Immunity/data/audit_log.db")
  ```

- Line 186: `organs/D-Immunity/data/audit_log.db`
  ```python
  db_path = os.path.join(root, "organs/D-Immunity/data/audit_log.db")
  ```

- Line 205: `organs/D-Memory/data/traces.db`
  ```python
  db_path = os.path.join(root, "organs/D-Memory/data/traces.db")
  ```

- Line 205: `organs/D-Memory/data/traces.db`
  ```python
  db_path = os.path.join(root, "organs/D-Memory/data/traces.db")
  ```

- Line 237: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  - organs/D-Economy/data/ACT-metabolic.db   (EU balance & metabolism)
  ```

- Line 237: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  - organs/D-Economy/data/ACT-metabolic.db   (EU balance & metabolism)
  ```

- Line 238: `organs/D-Immunity/data/audit_log.db`
  ```python
  - organs/D-Immunity/data/audit_log.db       (immune / threat events)
  ```

- Line 238: `organs/D-Immunity/data/audit_log.db`
  ```python
  - organs/D-Immunity/data/audit_log.db       (immune / threat events)
  ```

- Line 239: `organs/D-Memory/data/traces.db`
  ```python
  - organs/D-Memory/data/traces.db            (neural trace stream)
  ```

- Line 239: `organs/D-Memory/data/traces.db`
  ```python
  - organs/D-Memory/data/traces.db            (neural trace stream)
  ```

### `bin/devtools/register_cognitive_nodes.py`

**References found**: 2

- Line 27: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  DB_PATH = Path(BOS_ROOT) / "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 27: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  DB_PATH = Path(BOS_ROOT) / "nucleus/Z-Microkernel/data/cognitive.db"
  ```

### `bin/examples/run_full_metabolic_demo.py`

**References found**: 2

- Line 61: `organs/D-Memory/data/role_profiles.db`
  ```python
  role_db = BOS_ROOT / "organs/D-Memory/data/role_profiles.db"
  ```

- Line 61: `organs/D-Memory/data/role_profiles.db`
  ```python
  role_db = BOS_ROOT / "organs/D-Memory/data/role_profiles.db"
  ```

### `nucleus/Z-Microkernel/gateways/base_membrane.py`

**References found**: 2

- Line 180: `organs/D-Immunity/data/threats.db`
  ```python
  db_path = os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/threats.db")
  ```

- Line 180: `organs/D-Immunity/data/threats.db`
  ```python
  db_path = os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/threats.db")
  ```

### `nucleus/Z-Microkernel/gateways/cognitive_gateway.py`

**References found**: 2

- Line 52: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 52: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

### `nucleus/Z-Microkernel/infrastructure/session/session_manager.py`

**References found**: 2

- Line 32: `nucleus/Z-Microkernel/data/sessions.db`
  ```python
  storage_path = os.path.join(root, "nucleus/Z-Microkernel/data/sessions.db")
  ```

- Line 32: `nucleus/Z-Microkernel/data/sessions.db`
  ```python
  storage_path = os.path.join(root, "nucleus/Z-Microkernel/data/sessions.db")
  ```

### `nucleus/Z-Microkernel/infrastructure/storage/trace_provider.py`

**References found**: 2

- Line 31: `organs/D-Memory/data/traces.db`
  ```python
  DB_PATH = "organs/D-Memory/data/traces.db"
  ```

- Line 31: `organs/D-Memory/data/traces.db`
  ```python
  DB_PATH = "organs/D-Memory/data/traces.db"
  ```

### `nucleus/Z-Microkernel/mesh/discovery/distributed_discovery.py`

**References found**: 2

- Line 31: `nucleus/Z-Microkernel/data/discovery.db`
  ```python
  REGISTRY_DB = "nucleus/Z-Microkernel/data/discovery.db"
  ```

- Line 31: `nucleus/Z-Microkernel/data/discovery.db`
  ```python
  REGISTRY_DB = "nucleus/Z-Microkernel/data/discovery.db"
  ```

### `nucleus/Z-Microkernel/mesh/discovery/node_registry.py`

**References found**: 2

- Line 34: `nucleus/Z-Microkernel/data/discovery.db`
  ```python
  self.db_path = db_path or os.path.join(root, "nucleus/Z-Microkernel/data/discovery.db")
  ```

- Line 34: `nucleus/Z-Microkernel/data/discovery.db`
  ```python
  self.db_path = db_path or os.path.join(root, "nucleus/Z-Microkernel/data/discovery.db")
  ```

### `nucleus/Z-Microkernel/orchestrator/agent_daemon_base.py`

**References found**: 2

- Line 681: `organs/D-Execution/data/tasks.db`
  ```python
  db_path = os.path.join(self.root, "organs/D-Execution/data/tasks.db")
  ```

- Line 681: `organs/D-Execution/data/tasks.db`
  ```python
  db_path = os.path.join(self.root, "organs/D-Execution/data/tasks.db")
  ```

### `nucleus/Z-Microkernel/orchestrator/lifecycle/metabolic_watchdog.py`

**References found**: 2

- Line 455: `nucleus/Z-Microkernel/data/postmortem.db`
  ```python
  db_path = os.path.join(root, "nucleus/Z-Microkernel/data/postmortem.db")
  ```

- Line 455: `nucleus/Z-Microkernel/data/postmortem.db`
  ```python
  db_path = os.path.join(root, "nucleus/Z-Microkernel/data/postmortem.db")
  ```

### `nucleus/Z-Microkernel/organs/capability_registry.py`

**References found**: 2

- Line 83: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  "BOS_REGISTRY_DB", "nucleus/Z-Microkernel/data/registry.db"
  ```

- Line 83: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  "BOS_REGISTRY_DB", "nucleus/Z-Microkernel/data/registry.db"
  ```

### `nucleus/Z-Microkernel/organs/compute_harvester.py`

**References found**: 2

- Line 34: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  def __init__(self, cognitive_db="nucleus/Z-Microkernel/data/cognitive.db"):
  ```

- Line 34: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  def __init__(self, cognitive_db="nucleus/Z-Microkernel/data/cognitive.db"):
  ```

### `nucleus/Z-Microkernel/organs/leviathan_dashboard.py`

**References found**: 10

- Line 27: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  self.registry_db = self.root / "nucleus/Z-Microkernel/data/registry.db"
  ```

- Line 27: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  self.registry_db = self.root / "nucleus/Z-Microkernel/data/registry.db"
  ```

- Line 28: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  self.cognitive_db = self.root / "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 28: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  self.cognitive_db = self.root / "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 29: `nucleus/Z-Microkernel/data/sessions.db`
  ```python
  self.session_db = self.root / "nucleus/Z-Microkernel/data/sessions.db"
  ```

- Line 29: `nucleus/Z-Microkernel/data/sessions.db`
  ```python
  self.session_db = self.root / "nucleus/Z-Microkernel/data/sessions.db"
  ```

- Line 30: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  self.economy_db = self.root / "organs/D-Economy/data/ACT-metabolic.db"
  ```

- Line 30: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  self.economy_db = self.root / "organs/D-Economy/data/ACT-metabolic.db"
  ```

- Line 31: `organs/D-Execution/data/tasks.db`
  ```python
  self.execution_db = self.root / "organs/D-Execution/data/tasks.db"
  ```

- Line 31: `organs/D-Execution/data/tasks.db`
  ```python
  self.execution_db = self.root / "organs/D-Execution/data/tasks.db"
  ```

### `nucleus/Z-Spore/archetypes/organs/energy_ledger.py`

**References found**: 2

- Line 94: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  "BOS_ECONOMY_DB", "organs/D-Economy/data/ACT-metabolic.db"
  ```

- Line 94: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  "BOS_ECONOMY_DB", "organs/D-Economy/data/ACT-metabolic.db"
  ```

### `nucleus/Z-Spore/archetypes/organs/execution_scheduler.py`

**References found**: 2

- Line 64: `organs/D-Execution/data/task_state.db`
  ```python
  "BOS_TASK_DB", "organs/D-Execution/data/task_state.db"
  ```

- Line 64: `organs/D-Execution/data/task_state.db`
  ```python
  "BOS_TASK_DB", "organs/D-Execution/data/task_state.db"
  ```

### `nucleus/Z-Spore/archetypes/organs/holo_memory.py`

**References found**: 2

- Line 86: `organs/D-Memory/data/ACT-memory.db`
  ```python
  "BOS_MEMORY_DB", "organs/D-Memory/data/ACT-memory.db"
  ```

- Line 86: `organs/D-Memory/data/ACT-memory.db`
  ```python
  "BOS_MEMORY_DB", "organs/D-Memory/data/ACT-memory.db"
  ```

### `nucleus/Z-Spore/archetypes/organs/immunity_guard.py`

**References found**: 2

- Line 83: `organs/D-Immunity/data/audit_log.db`
  ```python
  "BOS_AUDIT_DB", "organs/D-Immunity/data/audit_log.db"
  ```

- Line 83: `organs/D-Immunity/data/audit_log.db`
  ```python
  "BOS_AUDIT_DB", "organs/D-Immunity/data/audit_log.db"
  ```

### `nucleus/Z-Spore/engine/agent_daemon_base.py`

**References found**: 2

- Line 681: `organs/D-Execution/data/tasks.db`
  ```python
  db_path = os.path.join(self.root, "organs/D-Execution/data/tasks.db")
  ```

- Line 681: `organs/D-Execution/data/tasks.db`
  ```python
  db_path = os.path.join(self.root, "organs/D-Execution/data/tasks.db")
  ```

### `nucleus/Z-Spore/engine/capability_registry.py`

**References found**: 2

- Line 83: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  "BOS_REGISTRY_DB", "nucleus/Z-Microkernel/data/registry.db"
  ```

- Line 83: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  "BOS_REGISTRY_DB", "nucleus/Z-Microkernel/data/registry.db"
  ```

### `nucleus/Z-Spore/engine/cognitive_gateway.py`

**References found**: 2

- Line 52: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 52: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

### `nucleus/Z-Spore/engine/compute_harvester.py`

**References found**: 2

- Line 34: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  def __init__(self, cognitive_db="nucleus/Z-Microkernel/data/cognitive.db"):
  ```

- Line 34: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  def __init__(self, cognitive_db="nucleus/Z-Microkernel/data/cognitive.db"):
  ```

### `nucleus/Z-Spore/engine/health_check.py`

**References found**: 2

- Line 340: `organs/D-Immunity/data/threats.db`
  ```python
  db_path = os.path.join(bos_root, "organs/D-Immunity/data/threats.db")
  ```

- Line 340: `organs/D-Immunity/data/threats.db`
  ```python
  db_path = os.path.join(bos_root, "organs/D-Immunity/data/threats.db")
  ```

### `nucleus/Z-Spore/engine/leviathan_dashboard.py`

**References found**: 10

- Line 27: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  self.registry_db = self.root / "nucleus/Z-Microkernel/data/registry.db"
  ```

- Line 27: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  self.registry_db = self.root / "nucleus/Z-Microkernel/data/registry.db"
  ```

- Line 28: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  self.cognitive_db = self.root / "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 28: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  self.cognitive_db = self.root / "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 29: `nucleus/Z-Microkernel/data/sessions.db`
  ```python
  self.session_db = self.root / "nucleus/Z-Microkernel/data/sessions.db"
  ```

- Line 29: `nucleus/Z-Microkernel/data/sessions.db`
  ```python
  self.session_db = self.root / "nucleus/Z-Microkernel/data/sessions.db"
  ```

- Line 30: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  self.economy_db = self.root / "organs/D-Economy/data/ACT-metabolic.db"
  ```

- Line 30: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  self.economy_db = self.root / "organs/D-Economy/data/ACT-metabolic.db"
  ```

- Line 31: `organs/D-Execution/data/tasks.db`
  ```python
  self.execution_db = self.root / "organs/D-Execution/data/tasks.db"
  ```

- Line 31: `organs/D-Execution/data/tasks.db`
  ```python
  self.execution_db = self.root / "organs/D-Execution/data/tasks.db"
  ```

### `nucleus/Z-Spore/engine/sync_usage_to_eu.py`

**References found**: 2

- Line 39: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 39: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

### `nucleus/Z-Spore/engine/vector_indexer.py`

**References found**: 2

- Line 27: `organs/D-Memory/data/semantic_index.db`
  ```python
  self.db_path = "organs/D-Memory/data/semantic_index.db"
  ```

- Line 27: `organs/D-Memory/data/semantic_index.db`
  ```python
  self.db_path = "organs/D-Memory/data/semantic_index.db"
  ```

### `nucleus/Z-Spore/init/base_membrane.py`

**References found**: 2

- Line 180: `organs/D-Immunity/data/threats.db`
  ```python
  db_path = os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/threats.db")
  ```

- Line 180: `organs/D-Immunity/data/threats.db`
  ```python
  db_path = os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/threats.db")
  ```

### `organs/D-Economy/organs/energy_ledger.py`

**References found**: 2

- Line 57: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  "BOS_ECONOMY_DB", "organs/D-Economy/data/ACT-metabolic.db"
  ```

- Line 57: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  "BOS_ECONOMY_DB", "organs/D-Economy/data/ACT-metabolic.db"
  ```

### `organs/D-Economy/organs/energy_optimizer.py`

**References found**: 2

- Line 86: `organs/D-Economy/data/economy.db`
  ```python
  "BOS_ECONOMY_DB", "organs/D-Economy/data/economy.db"
  ```

- Line 86: `organs/D-Economy/data/economy.db`
  ```python
  "BOS_ECONOMY_DB", "organs/D-Economy/data/economy.db"
  ```

### `organs/D-Economy/organs/reward_engine.py`

**References found**: 2

- Line 60: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  self.registry_db = "nucleus/Z-Microkernel/data/registry.db"
  ```

- Line 60: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  self.registry_db = "nucleus/Z-Microkernel/data/registry.db"
  ```

### `organs/D-Economy/organs/sync_usage_to_eu.py`

**References found**: 2

- Line 39: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 39: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

### `organs/D-Excretion/organs/garbage_collector.py`

**References found**: 8

- Line 56: `organs/D-Memory/data/traces.db`
  ```python
  "D-Memory": self.root / "organs/D-Memory/data/traces.db",
  ```

- Line 56: `organs/D-Memory/data/traces.db`
  ```python
  "D-Memory": self.root / "organs/D-Memory/data/traces.db",
  ```

- Line 57: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  "D-Economy": self.root / "organs/D-Economy/data/ACT-metabolic.db",
  ```

- Line 57: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  "D-Economy": self.root / "organs/D-Economy/data/ACT-metabolic.db",
  ```

- Line 58: `organs/D-Immunity/data/audit_log.db`
  ```python
  "D-Immunity": self.root / "organs/D-Immunity/data/audit_log.db",
  ```

- Line 58: `organs/D-Immunity/data/audit_log.db`
  ```python
  "D-Immunity": self.root / "organs/D-Immunity/data/audit_log.db",
  ```

- Line 59: `organs/D-Excretion/data/archives.db`
  ```python
  "D-Excretion": self.root / "organs/D-Excretion/data/archives.db",
  ```

- Line 59: `organs/D-Excretion/data/archives.db`
  ```python
  "D-Excretion": self.root / "organs/D-Excretion/data/archives.db",
  ```

### `organs/D-Execution/organs/agent_orchestrator.py`

**References found**: 2

- Line 70: `organs/D-Execution/data/tasks.db`
  ```python
  db_path: str = "organs/D-Execution/data/tasks.db"
  ```

- Line 70: `organs/D-Execution/data/tasks.db`
  ```python
  db_path: str = "organs/D-Execution/data/tasks.db"
  ```

### `organs/D-Execution/organs/engine/agent_daemon_base.py`

**References found**: 2

- Line 681: `organs/D-Execution/data/tasks.db`
  ```python
  db_path = os.path.join(self.root, "organs/D-Execution/data/tasks.db")
  ```

- Line 681: `organs/D-Execution/data/tasks.db`
  ```python
  db_path = os.path.join(self.root, "organs/D-Execution/data/tasks.db")
  ```

### `organs/D-Execution/organs/engine/capability_registry.py`

**References found**: 2

- Line 83: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  "BOS_REGISTRY_DB", "nucleus/Z-Microkernel/data/registry.db"
  ```

- Line 83: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  "BOS_REGISTRY_DB", "nucleus/Z-Microkernel/data/registry.db"
  ```

### `organs/D-Execution/organs/engine/cognitive_gateway.py`

**References found**: 2

- Line 52: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 52: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

### `organs/D-Execution/organs/engine/compute_harvester.py`

**References found**: 2

- Line 34: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  def __init__(self, cognitive_db="nucleus/Z-Microkernel/data/cognitive.db"):
  ```

- Line 34: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  def __init__(self, cognitive_db="nucleus/Z-Microkernel/data/cognitive.db"):
  ```

### `organs/D-Execution/organs/engine/leviathan_dashboard.py`

**References found**: 10

- Line 27: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  self.registry_db = self.root / "nucleus/Z-Microkernel/data/registry.db"
  ```

- Line 27: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  self.registry_db = self.root / "nucleus/Z-Microkernel/data/registry.db"
  ```

- Line 28: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  self.cognitive_db = self.root / "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 28: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  self.cognitive_db = self.root / "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 29: `nucleus/Z-Microkernel/data/sessions.db`
  ```python
  self.session_db = self.root / "nucleus/Z-Microkernel/data/sessions.db"
  ```

- Line 29: `nucleus/Z-Microkernel/data/sessions.db`
  ```python
  self.session_db = self.root / "nucleus/Z-Microkernel/data/sessions.db"
  ```

- Line 30: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  self.economy_db = self.root / "organs/D-Economy/data/ACT-metabolic.db"
  ```

- Line 30: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  self.economy_db = self.root / "organs/D-Economy/data/ACT-metabolic.db"
  ```

- Line 31: `organs/D-Execution/data/tasks.db`
  ```python
  self.execution_db = self.root / "organs/D-Execution/data/tasks.db"
  ```

- Line 31: `organs/D-Execution/data/tasks.db`
  ```python
  self.execution_db = self.root / "organs/D-Execution/data/tasks.db"
  ```

### `organs/D-Execution/organs/engine/sync_usage_to_eu.py`

**References found**: 2

- Line 39: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 39: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

### `organs/D-Execution/organs/execution_scheduler.py`

**References found**: 2

- Line 181: `organs/D-Execution/data/task_state.db`
  ```python
  "BOS_TASK_DB", "organs/D-Execution/data/task_state.db"
  ```

- Line 181: `organs/D-Execution/data/task_state.db`
  ```python
  "BOS_TASK_DB", "organs/D-Execution/data/task_state.db"
  ```

### `organs/D-Execution/organs/init_task_db.py`

**References found**: 4

- Line 29: `organs/D-Execution/data/tasks.db`
  ```python
  DB_PATH = "organs/D-Execution/data/tasks.db"
  ```

- Line 29: `organs/D-Execution/data/tasks.db`
  ```python
  DB_PATH = "organs/D-Execution/data/tasks.db"
  ```

- Line 33: `organs/D-Execution/data/tasks.db`
  ```python
  DB_PATH = "organs/D-Execution/data/tasks.db"
  ```

- Line 33: `organs/D-Execution/data/tasks.db`
  ```python
  DB_PATH = "organs/D-Execution/data/tasks.db"
  ```

### `organs/D-Execution/organs/intent_digestor.py`

**References found**: 2

- Line 55: `organs/D-Execution/data/tasks.db`
  ```python
  def __init__(self, db_path: str = "organs/D-Execution/data/tasks.db"):
  ```

- Line 55: `organs/D-Execution/data/tasks.db`
  ```python
  def __init__(self, db_path: str = "organs/D-Execution/data/tasks.db"):
  ```

### `organs/D-Execution/organs/mapping/worker_registry.py`

**References found**: 2

- Line 65: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  self.db_path = registry_db_path or "nucleus/Z-Microkernel/data/registry.db"
  ```

- Line 65: `nucleus/Z-Microkernel/data/registry.db`
  ```python
  self.db_path = registry_db_path or "nucleus/Z-Microkernel/data/registry.db"
  ```

### `organs/D-Execution/organs/perception_manager.py`

**References found**: 2

- Line 64: `organs/D-Execution/data/execution.db`
  ```python
  "BOS_EXECUTION_DB", "organs/D-Execution/data/execution.db"
  ```

- Line 64: `organs/D-Execution/data/execution.db`
  ```python
  "BOS_EXECUTION_DB", "organs/D-Execution/data/execution.db"
  ```

### `organs/D-Execution/organs/semantic_orchestrator.py`

**References found**: 3

- Line 140: `organs/D-Execution/data/tasks.db`
  ```python
  _DEFAULT_DB_PATH = "organs/D-Execution/data/tasks.db"
  ```

- Line 140: `organs/D-Execution/data/tasks.db`
  ```python
  _DEFAULT_DB_PATH = "organs/D-Execution/data/tasks.db"
  ```

- Line 194: `nucleus/Z-Spore/seeds/roles.db`
  ```python
  roles_db = os.path.join(_project_root, "nucleus/Z-Spore/seeds/roles.db")
  ```

### `organs/D-Immunity/organs/audit_ledger.py`

**References found**: 2

- Line 124: `organs/D-Immunity/data/audit.db`
  ```python
  def __init__(self, db_path: str = "organs/D-Immunity/data/audit.db"):
  ```

- Line 124: `organs/D-Immunity/data/audit.db`
  ```python
  def __init__(self, db_path: str = "organs/D-Immunity/data/audit.db"):
  ```

### `organs/D-Immunity/organs/bayesian_updater.py`

**References found**: 2

- Line 23: `nucleus/Z-Microkernel/data/performance.db`
  ```python
  self.perf_db = "nucleus/Z-Microkernel/data/performance.db"
  ```

- Line 23: `nucleus/Z-Microkernel/data/performance.db`
  ```python
  self.perf_db = "nucleus/Z-Microkernel/data/performance.db"
  ```

### `organs/D-Immunity/organs/l0_genome/violation_logger.py`

**References found**: 2

- Line 53: `organs/D-Immunity/data/violations.db`
  ```python
  def __init__(self, db_path: str = "organs/D-Immunity/data/violations.db"):
  ```

- Line 53: `organs/D-Immunity/data/violations.db`
  ```python
  def __init__(self, db_path: str = "organs/D-Immunity/data/violations.db"):
  ```

### `organs/D-Immunity/organs/resource_lock.py`

**References found**: 2

- Line 31: `nucleus/Z-Microkernel/data/resource_locks.db`
  ```python
  self.db_path = db_path or os.path.join(root, "nucleus/Z-Microkernel/data/resource_locks.db")
  ```

- Line 31: `nucleus/Z-Microkernel/data/resource_locks.db`
  ```python
  self.db_path = db_path or os.path.join(root, "nucleus/Z-Microkernel/data/resource_locks.db")
  ```

### `organs/D-Memory/organs/config.py`

**References found**: 10

- Line 69: `organs/D-Memory/data/ACT-memory.db`
  ```python
  MEMORY_DB: str = os.environ.get("BOS_MEMORY_DB", "organs/D-Memory/data/ACT-memory.db")
  ```

- Line 69: `organs/D-Memory/data/ACT-memory.db`
  ```python
  MEMORY_DB: str = os.environ.get("BOS_MEMORY_DB", "organs/D-Memory/data/ACT-memory.db")
  ```

- Line 70: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  ECONOMY_DB: str = os.environ.get("BOS_ECONOMY_DB", "organs/D-Economy/data/ACT-metabolic.db")
  ```

- Line 70: `organs/D-Economy/data/ACT-metabolic.db`
  ```python
  ECONOMY_DB: str = os.environ.get("BOS_ECONOMY_DB", "organs/D-Economy/data/ACT-metabolic.db")
  ```

- Line 72: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 72: `nucleus/Z-Microkernel/data/cognitive.db`
  ```python
  "BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db"
  ```

- Line 74: `organs/D-Immunity/data/ACT-audit.db`
  ```python
  AUDIT_DB: str = os.environ.get("BOS_AUDIT_DB", "organs/D-Immunity/data/ACT-audit.db")
  ```

- Line 74: `organs/D-Immunity/data/ACT-audit.db`
  ```python
  AUDIT_DB: str = os.environ.get("BOS_AUDIT_DB", "organs/D-Immunity/data/ACT-audit.db")
  ```

- Line 75: `organs/D-Execution/data/task_state.db`
  ```python
  TASK_DB: str = os.environ.get("BOS_TASK_DB", "organs/D-Execution/data/task_state.db")
  ```

- Line 75: `organs/D-Execution/data/task_state.db`
  ```python
  TASK_DB: str = os.environ.get("BOS_TASK_DB", "organs/D-Execution/data/task_state.db")
  ```

### `organs/D-Memory/organs/cross_domain_analyzer.py`

**References found**: 2

- Line 89: `nucleus/Z-Microkernel/data/microkernel.db`
  ```python
  "BOS_MICROKERNEL_DB", "nucleus/Z-Microkernel/data/microkernel.db"
  ```

- Line 89: `nucleus/Z-Microkernel/data/microkernel.db`
  ```python
  "BOS_MICROKERNEL_DB", "nucleus/Z-Microkernel/data/microkernel.db"
  ```

### `organs/D-Memory/organs/fact_graph.py`

**References found**: 2

- Line 47: `organs/D-Memory/data/fact_graph.db`
  ```python
  self.db_path = db_path or os.path.join(root, "organs/D-Memory/data/fact_graph.db")
  ```

- Line 47: `organs/D-Memory/data/fact_graph.db`
  ```python
  self.db_path = db_path or os.path.join(root, "organs/D-Memory/data/fact_graph.db")
  ```

### `organs/D-Memory/organs/holo_memory.py`

**References found**: 2

- Line 123: `organs/D-Memory/data/ACT-memory.db`
  ```python
  "BOS_MEMORY_DB", "organs/D-Memory/data/ACT-memory.db"
  ```

- Line 123: `organs/D-Memory/data/ACT-memory.db`
  ```python
  "BOS_MEMORY_DB", "organs/D-Memory/data/ACT-memory.db"
  ```

### `organs/D-Memory/organs/information_pipeline.py`

**References found**: 2

- Line 62: `organs/D-Memory/data/memory.db`
  ```python
  self.db_path = db_path or os.environ.get("BOS_MEMORY_DB", "organs/D-Memory/data/memory.db")
  ```

- Line 62: `organs/D-Memory/data/memory.db`
  ```python
  self.db_path = db_path or os.environ.get("BOS_MEMORY_DB", "organs/D-Memory/data/memory.db")
  ```

### `organs/D-Memory/organs/role_runtime_state.py`

**References found**: 4

- Line 167: `organs/D-Memory/data/role_state.db`
  ```python
  def __init__(self, db_path: str = "organs/D-Memory/data/role_state.db"):
  ```

- Line 167: `organs/D-Memory/data/role_state.db`
  ```python
  def __init__(self, db_path: str = "organs/D-Memory/data/role_state.db"):
  ```

- Line 266: `organs/D-Memory/data/checkpoints.db`
  ```python
  db_path = os.path.join(root, "organs/D-Memory/data/checkpoints.db")
  ```

- Line 266: `organs/D-Memory/data/checkpoints.db`
  ```python
  db_path = os.path.join(root, "organs/D-Memory/data/checkpoints.db")
  ```

### `organs/D-Memory/organs/smart_cache.py`

**References found**: 2

- Line 92: `organs/D-Memory/data/memory.db`
  ```python
  self.db_path = db_path or os.environ.get("BOS_MEMORY_DB", "organs/D-Memory/data/memory.db")
  ```

- Line 92: `organs/D-Memory/data/memory.db`
  ```python
  self.db_path = db_path or os.environ.get("BOS_MEMORY_DB", "organs/D-Memory/data/memory.db")
  ```

### `tests/chaos/test_chaos_e2e_trace_immune.py`

**References found**: 6

- Line 33: `organs/D-Memory/data/traces.db`
  ```python
  self.trace_db = self.test_root / "organs/D-Memory/data/traces.db"
  ```

- Line 33: `organs/D-Memory/data/traces.db`
  ```python
  self.trace_db = self.test_root / "organs/D-Memory/data/traces.db"
  ```

- Line 38: `organs/D-Immunity/data/audit_log.db`
  ```python
  self.audit_db = self.test_root / "organs/D-Immunity/data/audit_log.db"
  ```

- Line 38: `organs/D-Immunity/data/audit_log.db`
  ```python
  self.audit_db = self.test_root / "organs/D-Immunity/data/audit_log.db"
  ```

- Line 65: `organs/D-Immunity/data/frozen_agents.db`
  ```python
  frozen_db = self.test_root / "organs/D-Immunity/data/frozen_agents.db"
  ```

- Line 65: `organs/D-Immunity/data/frozen_agents.db`
  ```python
  frozen_db = self.test_root / "organs/D-Immunity/data/frozen_agents.db"
  ```

### `tests/chaos/test_db_wal_chaos.py`

**References found**: 2

- Line 13: `organs/D-Immunity/data/chaos_test.db`
  ```python
  TEST_DB = "organs/D-Immunity/data/chaos_test.db"
  ```

- Line 13: `organs/D-Immunity/data/chaos_test.db`
  ```python
  TEST_DB = "organs/D-Immunity/data/chaos_test.db"
  ```

### `tests/chaos/test_digital_oblivion.py`

**References found**: 2

- Line 23: `organs/D-Memory/data/traces.db`
  ```python
  self.trace_db = self.test_root / "organs/D-Memory/data/traces.db"
  ```

- Line 23: `organs/D-Memory/data/traces.db`
  ```python
  self.trace_db = self.test_root / "organs/D-Memory/data/traces.db"
  ```

### `tests/chaos/test_immune_auto_heal.py`

**References found**: 2

- Line 19: `organs/D-Immunity/data/frozen_agents.db`
  ```python
  self.frozen_db = os.path.join(self.test_root, "organs/D-Immunity/data/frozen_agents.db")
  ```

- Line 19: `organs/D-Immunity/data/frozen_agents.db`
  ```python
  self.frozen_db = os.path.join(self.test_root, "organs/D-Immunity/data/frozen_agents.db")
  ```

### `tests/chaos/test_metabolic_starvation.py`

**References found**: 2

- Line 11: `organs/D-Economy/data/starvation_test.db`
  ```python
  DB_PATH = "organs/D-Economy/data/starvation_test.db"
  ```

- Line 11: `organs/D-Economy/data/starvation_test.db`
  ```python
  DB_PATH = "organs/D-Economy/data/starvation_test.db"
  ```

### `tests/chaos/test_omni_evolution_p2p.py`

**References found**: 2

- Line 28: `nucleus/Z-Microkernel/data/discovery.db`
  ```python
  Discovery.db_path = str(self.test_root / "nucleus/Z-Microkernel/data/discovery.db")
  ```

- Line 28: `nucleus/Z-Microkernel/data/discovery.db`
  ```python
  Discovery.db_path = str(self.test_root / "nucleus/Z-Microkernel/data/discovery.db")
  ```

### `tests/chaos/test_role_state_persistence.py`

**References found**: 2

- Line 15: `organs/D-Memory/data/persistence_test.db`
  ```python
  DB_PATH = "organs/D-Memory/data/persistence_test.db"
  ```

- Line 15: `organs/D-Memory/data/persistence_test.db`
  ```python
  DB_PATH = "organs/D-Memory/data/persistence_test.db"
  ```

### `tests/integration/domains/test_metabolism_smoke.py`

**References found**: 2

- Line 49: `organs/D-Execution/data/tasks.db`
  ```python
  db_path = BOS_ROOT / "organs/D-Execution/data/tasks.db"
  ```

- Line 49: `organs/D-Execution/data/tasks.db`
  ```python
  db_path = BOS_ROOT / "organs/D-Execution/data/tasks.db"
  ```

### `tests/performance/stress_test_omni.py`

**References found**: 2

- Line 83: `organs/D-Memory/data/traces.db`
  ```python
  trace_db = self.test_root / "organs/D-Memory/data/traces.db"
  ```

- Line 83: `organs/D-Memory/data/traces.db`
  ```python
  trace_db = self.test_root / "organs/D-Memory/data/traces.db"
  ```

### `tests/performance/test_async_db_stress.py`

**References found**: 2

- Line 24: `organs/D-Memory/data/traces.db`
  ```python
  self.db_path = self.test_root / "organs/D-Memory/data/traces.db"
  ```

- Line 24: `organs/D-Memory/data/traces.db`
  ```python
  self.db_path = self.test_root / "organs/D-Memory/data/traces.db"
  ```

### `tests/performance/test_async_lock_stress.py`

**References found**: 2

- Line 22: `nucleus/Z-Microkernel/data/resource_locks.db`
  ```python
  self.db_path = self.test_root / "nucleus/Z-Microkernel/data/resource_locks.db"
  ```

- Line 22: `nucleus/Z-Microkernel/data/resource_locks.db`
  ```python
  self.db_path = self.test_root / "nucleus/Z-Microkernel/data/resource_locks.db"
  ```

### `tests/unit/nucleus/test_dashboard_enhancement.py`

**References found**: 2

- Line 13: `nucleus/Z-Microkernel/data/sessions.db`
  ```python
  session_db = root / "nucleus/Z-Microkernel/data/sessions.db"
  ```

- Line 13: `nucleus/Z-Microkernel/data/sessions.db`
  ```python
  session_db = root / "nucleus/Z-Microkernel/data/sessions.db"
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
db_path = "nucleus/Z-Microkernel/data/sessions.db"

# NEW
db_path = str(ProjectPaths.get_core_db_path("sessions.db"))
```

#### Organ Databases

```python
# OLD
db_path = "organs/D-Economy/data/ACT-metabolic.db"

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
