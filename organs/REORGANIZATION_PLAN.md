# Organs Directory Reorganization Plan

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
├── arbitrator.py/ (artifact - empty data dir)
├── archetype_writer.py/ (artifact - empty data dir)
├── capability_matcher.py/ (artifact - empty data dir)
├── capability_registry.py/ (artifact - empty data dir)
├── cognitive_bus.py/ (artifact - empty data dir)
├── cognitive_gateway.py/ (artifact - empty data dir)
├── crystallization_gate.py/ (artifact - empty data dir)
├── energy_ledger.py/ (artifact - empty data dir)
├── execution_coordinator.py/ (artifact - empty data dir)
├── execution_scheduler.py/ (artifact - empty data dir)
├── exploration_engine.py/ (artifact - empty data dir)
├── health_check.py/ (artifact - empty data dir)
├── holo_memory.py/ (artifact - empty data dir)
├── immunity_guard.py/ (artifact - empty data dir)
├── learning_orchestrator.py/ (artifact - empty data dir)
├── meta_learning_engine.py/ (artifact - empty data dir)
├── metabolic_lock.py/ (artifact - empty data dir)
├── nectar_engine.py/ (artifact - empty data dir)
├── performance_scorer.py/ (artifact - empty data dir)
├── quality_judge.py/ (artifact - empty data dir)
├── reinforcement_learning_engine.py/ (artifact - empty data dir)
├── resource_lock.py/ (artifact - empty data dir)
├── synapse_hub.py/ (artifact - empty data dir)
├── synapse_ollama.py/ ( dir)
├── toolartifact - empty data_dispatcher.py/ (artifact - empty data dir)
└── meta-validate-report.json
```

## Issues Identified

### 1. Orphaned Directories (Artifact Cleanup)
The following directories in root `organs/` contain only empty `data/` subdirectories - these are artifacts:
- `arbitrator.py/`
- `archetype_writer.py/`
- `capability_matcher.py/`
- `capability_registry.py/`
- `cognitive_bus.py/`
- `cognitive_gateway.py/`
- `crystallization_gate.py/`
- `energy_ledger.py/`
- `execution_coordinator.py/`
- `execution_scheduler.py/`
- `exploration_engine.py/`
- `health_check.py/`
- `holo_memory.py/`
- `immunity_guard.py/`
- `learning_orchestrator.py/`
- `meta_learning_engine.py/`
- `metabolic_lock.py/`
- `nectar_engine.py/`
- `performance_scorer.py/`
- `quality_judge.py/`
- `reinforcement_learning_engine.py/`
- `resource_lock.py/`
- `synapse_hub.py/`
- `synapse_ollama.py/`
- `tool_dispatcher.py/`

### 2. Duplicate Symlinks
All `D_*` symlinks duplicate the `D-*` directories (should be removed).

### 3. Files Outside Domain Scope
Some files at root `organs/` level may belong in specific domains:
- `meta-validate-report.json` - should be in D-Logos or removed

### 4. Inconsistent Internal Structure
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

### Phase 1: Cleanup Artifacts
Remove orphaned directories and symlinks:
```bash
# Remove empty artifact directories
rm -rf organs/arbitrator.py/
rm -rf organs/archetype_writer.py/
# ... (all artifact directories)

# Remove duplicate symlinks
rm organs/D_Economy
rm organs/D_Excretion
# ... (all duplicate symlinks)

# Remove or relocate meta-validate-report.json
rm organs/meta-validate-report.json
```

### Phase 2: Standardize Domain Structure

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

### Phase 3: File Classification by Responsibility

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

1. **Cleanup Phase** (Low Risk)
   - Remove orphaned artifact directories
   - Remove duplicate symlinks
   - Remove meta-validate-report.json

2. **Restructure Phase** (Medium Risk)
   - Create standard directory structure for each domain
   - Move files to appropriate subdirectories
   - Update imports

3. **Verify Phase** (Validation)
   - Run import tests
   - Run basic functionality tests
   - Update documentation

## Naming Conventions

### Files
- Use `kebab-case`: `agent_orchestrator.py`, `execution_scheduler.py`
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
