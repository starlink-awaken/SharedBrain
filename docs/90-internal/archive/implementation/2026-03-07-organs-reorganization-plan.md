---
Type: Documentation
Status: ARCHIVED
Layer: L4-Operations
Version: 1.0.0
Owner: '@Kiro'
Authority: AGENTS.md
Created: 2026-03-07
Updated: 2026-03-07
Summary: Organs directory reorganization plan — Phase 1 cleanup completed, standardization phases pending
Tags:
  - documentation
  - archive
  - reorganization
  - cleanup
  - implementation-plan
---

# Organs Directory Reorganization Plan

> **状态**: Phase 1 已完成 (2026-03-07)  
> **原始位置**: `organs/REORGANIZATION_PLAN.md`  
> **相关修复**: [2026-03-07-invalid-organ-directories](../reports/2026-03-07-invalid-organ-directories/)

---

## 完成状态

### ✅ Phase 1: Cleanup Artifacts (已完成 - 2026-03-07)

**完成的工作**:
- ✅ 删除了 26 个 orphaned artifact 目录 (`organs/*.py/`)
- ✅ 修复了 `BaseMembrane._ensure_data_directory()` 根本原因
- ✅ 创建了清理脚本 `bin/devtools/cleanup/remove_invalid_organ_directories.py`
- ✅ 所有测试通过

**详细报告**: `docs/90-internal/reports/2026-03-07-invalid-organ-directories/`

### ⏸️ Phase 2: Standardize Domain Structure (待定)

标准化各个 Domain 的内部结构，建立统一的组织模式。

### ⏸️ Phase 3: File Classification (待定)

按职责重新分类和组织文件。

---

## Current State Analysis

### Directory Structure
```
organs/
├── __init__.py
├── D-Economy/
│   └── organs/
├── D-Excretion/
│   └── organs/
├── D-Execution/
│   └── organs/
│       ├── communication/
│       ├── engine/
│       ├── mapping/
│       └── symphony/
├── D-Gateway/
│   └── organs/
├── D-Genesis/
│   └── organs/
│       └── memrl/
├── D-Immunity/
│   └── organs/
│       ├── data/
│       ├── l0_genome/
│       ├── monitoring/
│       └── static/
├── D-Logos/
│   └── organs/
├── D-Memory/
│   └── organs/
│       └── nks/
├── D-Test/
├── D_Economy -> D-Economy (symlink)
├── D_Excretion -> D-Excretion
├── D_Execution -> D-Execution
├── D_Gateway -> D-Gateway
├── D_Genesis -> D-Genesis
├── D_Immunity -> D-Immunity
├── D_Logos -> D-Logos
├── D_Memory -> D-Memory
├── arbitrator.py/ (artifact - empty data dir) ✅ 已删除
├── archetype_writer.py/ (artifact - empty data dir) ✅ 已删除
├── capability_matcher.py/ (artifact - empty data dir) ✅ 已删除
├── capability_registry.py/ (artifact - empty data dir) ✅ 已删除
├── cognitive_bus.py/ (artifact - empty data dir) ✅ 已删除
├── cognitive_gateway.py/ (artifact - empty data dir) ✅ 已删除
├── crystallization_gate.py/ (artifact - empty data dir) ✅ 已删除
├── energy_ledger.py/ (artifact - empty data dir) ✅ 已删除
├── execution_coordinator.py/ (artifact - empty data dir) ✅ 已删除
├── execution_scheduler.py/ (artifact - empty data dir) ✅ 已删除
├── exploration_engine.py/ (artifact - empty data dir) ✅ 已删除
├── health_check.py/ (artifact - empty data dir) ✅ 已删除
├── holo_memory.py/ (artifact - empty data dir) ✅ 已删除
├── immunity_guard.py/ (artifact - empty data dir) ✅ 已删除
├── learning_orchestrator.py/ (artifact - empty data dir) ✅ 已删除
├── meta_learning_engine.py/ (artifact - empty data dir) ✅ 已删除
├── metabolic_lock.py/ (artifact - empty data dir) ✅ 已删除
├── nectar_engine.py/ (artifact - empty data dir) ✅ 已删除
├── performance_scorer.py/ (artifact - empty data dir) ✅ 已删除
├── quality_judge.py/ (artifact - empty data dir) ✅ 已删除
├── reinforcement_learning_engine.py/ (artifact - empty data dir) ✅ 已删除
├── resource_lock.py/ (artifact - empty data dir) ✅ 已删除
├── synapse_hub.py/ (artifact - empty data dir) ✅ 已删除
├── synapse_ollama.py/ (artifact - empty data dir) ✅ 已删除
├── tool_dispatcher.py/ (artifact - empty data dir) ✅ 已删除
└── meta-validate-report.json
```

## Issues Identified

### 1. Orphaned Directories (Artifact Cleanup) ✅ 已完成

~~The following directories in root `organs/` contain only empty `data/` subdirectories - these are artifacts:~~

**已删除的目录** (2026-03-07):
- ✅ `arbitrator.py/`
- ✅ `archetype_writer.py/`
- ✅ `capability_matcher.py/`
- ✅ `capability_registry.py/`
- ✅ `cognitive_bus.py/`
- ✅ `cognitive_gateway.py/`
- ✅ `crystallization_gate.py/`
- ✅ `energy_ledger.py/`
- ✅ `execution_coordinator.py/`
- ✅ `execution_scheduler.py/`
- ✅ `exploration_engine.py/`
- ✅ `health_check.py/`
- ✅ `holo_memory.py/`
- ✅ `immunity_guard.py/`
- ✅ `learning_orchestrator.py/`
- ✅ `meta_learning_engine.py/`
- ✅ `metabolic_lock.py/`
- ✅ `nectar_engine.py/`
- ✅ `performance_scorer.py/`
- ✅ `quality_judge.py/`
- ✅ `reinforcement_learning_engine.py/`
- ✅ `resource_lock.py/`
- ✅ `synapse_hub.py/`
- ✅ `synapse_ollama.py/`
- ✅ `tool_dispatcher.py/`

### 2. Duplicate Symlinks ⏸️ 待处理

All `D_*` symlinks duplicate the `D-*` directories.

**注意**: 根据 AGENTS.md，这些符号链接是必需的（Python 不能 import 连字符名称），**不应删除**。

### 3. Files Outside Domain Scope ⏸️ 待处理

Some files at root `organs/` level may belong in specific domains:
- `meta-validate-report.json` - should be in D-Logos or removed

### 4. Inconsistent Internal Structure ⏸️ 待处理

| Domain | Has organs/ subdir | Internal organization |
|--------|-------------------|----------------------|
| D-Economy | Yes | Flat |
| D-Excretion | Yes | Flat |
| D-Execution | Yes | Organized (communication, engine, mapping, symphony) |
| D-Gateway | Yes | Flat |
| D-Genesis | Yes | Flat + memrl |
| D-Immunity | Yes | Organized (data, l0_genome, monitoring, static) |
| D-Logos | Yes | Flat |
| D-Memory | Yes | Flat + nks |

## Proposed Reorganization

### Phase 1: Cleanup Artifacts ✅ 已完成

~~Remove orphaned directories and symlinks:~~

```bash
# ✅ 已完成 - 使用脚本清理
python3 bin/devtools/cleanup/remove_invalid_organ_directories.py --force

# ⚠️ 不要删除 D_* 符号链接（架构约束要求保留）
# rm organs/D_Economy  # 不执行
# rm organs/D_Excretion  # 不执行
# ... (保留所有 D_* 符号链接)

# ⏸️ 待处理
# Remove or relocate meta-validate-report.json
# rm organs/meta-validate-report.json
```

### Phase 2: Standardize Domain Structure ⏸️ 待定

Each domain should follow this pattern:
```
D-{Domain}/
├── __init__.py              # Domain exports
├── README.md                # Domain documentation
├── ARCHITECTURE.md         # Domain architecture
├── config/                  # Configuration files
│   └── __init__.py
├── organs/                  # Organ implementations
│   ├── __init__.py
│   ├── core/               # Core organs (required)
│   │   └── __init__.py
│   ├── adapters/           # External adapters
│   │   └── __init__.py
│   ├── models/             # Data models
│   │   └── __init__.py
│   ├── services/           # Business logic services
│   │   └── __init__.py
│   └── utils/              # Utilities
│       └── __init__.py
├── tests/                  # Domain-specific tests
│   └── __init__.py
└── data/                   # Runtime data (gitignored)
    └── .gitkeep
```

### Phase 3: File Classification by Responsibility ⏸️ 待定

#### D-Execution (Task Execution)
| Current | Proposed | Reason |
|---------|----------|--------|
| `agent_orchestrator.py` | `organs/services/agent_orchestrator.py` | Service |
| `execution_scheduler.py` | `organs/core/execution_scheduler.py` | Core |
| `execution_coordinator.py` | `organs/services/coordinator.py` | Service |
| `tool_dispatcher.py` | `organs/services/tool_dispatcher.py` | Service |
| `symphony/` | Keep as `organs/services/symphony/` | Subsystem |

#### D-Memory (Knowledge & Storage)
| Current | Proposed | Reason |
|---------|----------|--------|
| `holo_memory.py` | `organs/core/holo_memory.py` | Core |
| `memory_gateway.py` | `organs/adapters/gateway.py` | Adapter |
| `knowledge_graph_engine.py` | `organs/services/knowledge_graph.py` | Service |
| `fact_graph.py` | `organs/models/fact_graph.py` | Model |

#### D-Immunity (Security & Governance)
| Current | Proposed | Reason |
|---------|----------|--------|
| `immunity_guard.py` | `organs/core/immunity_guard.py` | Core |
| `audit_ledger.py` | `organs/services/audit.py` | Service |
| `health_check.py` | `organs/services/health.py` | Service |
| `permission_checker.py` | `organs/services/permission.py` | Service |
| `static/` | `organs/utils/static/` | Utils |

#### D-Economy (Resource Management)
| Current | Proposed | Reason |
|---------|----------|--------|
| `energy_ledger.py` | `organs/core/ledger.py` | Core |
| `nectar_engine.py` | `organs/services/nectar.py` | Service |
| `quality_judge.py` | `organs/services/quality.py` | Service |
| `reward_engine.py` | `organs/services/reward.py` | Service |

#### D-Gateway (Network & Communication)
| Current | Proposed | Reason |
|---------|----------|--------|
| `api_gateway.py` | `organs/adapters/api_gateway.py` | Adapter |
| `ws_server.py` | `organs/adapters/ws_server.py` | Adapter |
| `p2p_discovery.py` | `organs/services/p2p_discovery.py` | Service |
| `federation_router.py` | `organs/core/router.py` | Core |

#### D-Genesis (Evolution & Learning)
| Current | Proposed | Reason |
|---------|----------|--------|
| `evolution_forge.py` | `organs/services/evolution.py` | Service |
| `archetype_writer.py` | `organs/services/archetype_writer.py` | Service |
| `meta_learning_engine.py` | `organs/services/meta_learning.py` | Service |
| `organ_incubator.py` | `organs/services/incubator.py` | Service |

#### D-Logos (Documentation & Analysis)
| Current | Proposed | Reason |
|---------|----------|--------|
| `pipeline.py` | `organs/services/pipeline.py` | Service |
| `meta_validate.py` | `organs/services/validator.py` | Service |
| `doc_generator.py` | `organs/services/doc_generator.py` | Service |

## Implementation Order

1. **Cleanup Phase** (Low Risk) ✅ 已完成
   - ✅ Remove orphaned artifact directories
   - ⚠️ Keep D_* symlinks (架构约束)
   - ⏸️ Remove meta-validate-report.json

2. **Restructure Phase** (Medium Risk) ⏸️ 待定
   - Create standard directory structure for each domain
   - Move files to appropriate subdirectories
   - Update imports

3. **Verify Phase** (Validation) ⏸️ 待定
   - Run import tests
   - Run basic functionality tests
   - Update documentation

## Naming Conventions

### Files
- Use `snake_case`: `agent_orchestrator.py`, `execution_scheduler.py`
- Use `_` for internal modules: `core/`, `services/`, `adapters/`

### Directories
- Use singular for collection: `model/`, `service/`, `adapter/`
- Use `core/` for essential organs
- Use `services/` for business logic
- Use `adapters/` for external integrations
- Use `models/` for data structures
- Use `utils/` for helper functions

### Classes
- Follow existing convention: `CamelCase`
- Suffix core classes with `Core`: `MemoryCore`, `LedgerCore`
- Suffix adapters with `Adapter`: `GatewayAdapter`, `SynapseAdapter`

---

## 相关文档

- **修复报告**: `docs/90-internal/reports/2026-03-07-invalid-organ-directories/`
- **清理脚本**: `bin/devtools/cleanup/remove_invalid_organ_directories.py`
- **架构约束**: `organs/AGENTS.md` (D_* 符号链接规则)
