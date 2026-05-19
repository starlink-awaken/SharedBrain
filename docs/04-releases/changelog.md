---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Changelog

All notable changes to this project will be documented in this file.

## 2026-03-25

### CRITICAL (8 fixes)

| File | Issue | Fix |
|------|-------|-----|
| nucleus/Z-Microkernel/organs/event_bus.py | Unbounded asyncio.Queue - memory exhaustion | Added maxsize=1000 |
| organs/D-Memory/organs/holo_memory.py | Thread safety data race | Added _wm_lock and _LTM_SOFT_CAPACITY |
| organs/D-Memory/organs/triple_store.py | Unbounded cache memory growth | Implemented bounded LRU caches with eviction |
| organs/D-Memory/organs/triple_store.py | FTS5 SQL WHERE clause bug | Fixed WHERE clause to use correct table alias |
| organs/D-Immunity/organs/privacy_vault.py | Fake encryption placeholder | Added WARNING comments marking as placeholder |
| organs/D-Genesis/organs/evolution_loop.py | EvolutionResult field name mismatch | Fixed field names to match actual dataclass |
| organs/D-Execution/organs/extension_interface.py | InstallContext undefined reference | Defined InstallContext dataclass |
| organs/D-Immunity/organs/threat_response.py | InstallContext parameter mismatch | Fixed parameter name to match dataclass |

### HIGH (5 fixes)

| File | Issue | Fix |
|------|-------|-----|
| nucleus/Z-Microkernel/organs/event_bus.py | Dual singleton pattern confusion | Unified to __new__ singleton only |
| nucleus/Z-Microkernel/organs/event_router.py | Dual singleton pattern confusion | Unified to single get_instance() |
| nucleus/Z-Spore/init/base_membrane.py | f-string syntax errors in logging | Fixed format strings to use % formatting |
| nucleus/Z-Microkernel/mesh/routing/uri_router.py | Log format inconsistency | Unified to % formatting |
| nucleus/Z-Microkernel/infrastructure/hot_loader.py | Class-level mutable default | Fixed to instance attribute |

### MEDIUM (12 fixes)

| File | Issue | Fix |
|------|-------|-----|
| organs/D-Genesis/organs/harvest_trigger.py | Missing confidence threshold constant | Added _HARVEST_CONFIDENCE constant |
| organs/D-Genesis/organs/evolution_loop.py | Sequential operations in async context | Added asyncio.gather for parallel operations |
| organs/D_Harvest/index/auto_indexer.py | Sequential batch processing | Added asyncio.gather for parallel batch operations |
| organs/D_Harvest/index/vector_pipeline.py | Sequential operations | Added asyncio.gather for parallel operations |
| organs/D_Harvest/index/health_checker.py | Sequential health checks | Added asyncio.gather for parallel health checks |
| organs/D_Harvest/integration/sync_event_bus.py | Sequential event collection | Added asyncio.gather for parallel event collection |
| organs/D_Harvest/observability/metrics_collector.py | Sequential metric collection | Added asyncio.gather for parallel metric collection |
| organs/D_Harvest/observability/prometheus_server.py | Sequential handler registration | Added asyncio.gather for parallel handler registration |
| organs/D_Harvest/organs/evolution_bridge.py | Sequential harvest operations | Added asyncio.gather for parallel harvest |
| organs/D-Monitoring/organs/metric_forwarder.py | Sequential batch operations | Added asyncio.gather for parallel batch operations |
| organs/D-Governance/organs/ethical_governance.py | Sequential validation | Added asyncio.gather for parallel validation |
| organs/D-Monitoring/organs/alert_router.py | TaskStatus enum usage | Added TaskStatus enum for task state management |

### LOW (5 fixes)

| File | Issue | Fix |
|------|-------|-----|
| organs/D-Execution/organs/plugin_worker_bridge.py | Sequential task execution | Added asyncio.gather usage for parallel tasks |
| nucleus/Z-Microkernel/organs/event_router.py | Sequential DLQ loading | Added asyncio.gather for parallel DLQ loading |
| organs/D-Monitoring/organs/task_monitor.py | String-based task status | TaskStatus enum replacement for type safety |
| organs/D-Genesis/organs/harvest_trigger.py | Magic number for confidence | _HARVEST_CONFIDENCE constant extraction |
| organs/D_Harvest/observability/alerting.py | String-based alert status | TaskStatus enum replacement for type safety |

---

## 2026-03-24

### Previous Release

- Initial public release
- Core nucleus and organ systems implemented
- Event bus and routing infrastructure
- Memory management with triple store
- Harvest and monitoring systems
