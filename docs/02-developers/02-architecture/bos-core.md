---
Type: Law
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L2
Constraint: "[!]"
Membrane:
  Protocol: Standard_Contract_v1
  Interfaces:
  - name: lint
    hook: Z-Spore/engine/primordial_toolkit.py
    desc: 根据此标准执行格式化或规范检查。
  Constraints:
  - trigger: POST_WRITE
    action: audit_compliance
    desc: 产出物必须 100% 符合此标准细则。
Class: Gene
Created: '2026-03-02'
Updated: '2026-03-02'
Version: 2.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-01_architecture_standard.md
Summary: B-OS 系统架构文档，描述软编码、单数据源、线程安全和实体化原则
Tags:
- architecture
- design
- system-core
---

# B-OS Architecture Documentation

**Version**: 2.0 (Post-Repairs)
**Last Updated**: March 2, 2026
**Status**: Production Ready

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
B_OS_Architecture(System) :
    Implements(Soft_Coding_Axiom) ∧ Implements(SSOT_Principle) ∧
    Implements(Thread_Safe_State_Management) ∧ Implements(Materialization_Axiom)
    Define(EnvResolver) : LogicalPath → PhysicalPath
    Define(Bootstrap) : SeedCode ↔ RuntimeMappings
    Define(Metrics) : System_Observability ∧ Performance_Monitoring
    Define(Health_Check) : Component_Health ↔ System_Integrity
□ (System_Completeness ↔ ∀ principle ∈ Core_Principles: Implements(principle))
Constraint: "[!]" (System_Design_Enforcement)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **软编码强制**: 所有代码必须通过 EnvResolver 解析路径，禁止硬编码物理路径。 | MANDATORY |
| **[!!]** | **单数据源**: 代码必须存在于单一位置（seed 仓库），通过符号链接映射到多个位置。 | MANDATORY |
| **[!]** | **线程安全**: 并发操作必须安全处理，使用锁保护关键区域。 | MANDATORY |
| **[!]** | **实体化原则**: 每个操作必须产生具体的、可观察的输出。 | MANDATORY |
| **[!]** | **可观测性**: 系统必须提供指标收集、健康检查和性能基准测试。 | MANDATORY |

## Overview

SharedBrain B-OS is a biologically-inspired operating system built on the principle of soft-coding and anatomical mapping. This document describes the architecture after the short-term repair implementation (57% complete).

## Core Principles

### 1. Soft Coding Axiom

**Definition**: The system must avoid hard-coded physical paths, ensuring portability and flexibility.

**Implementation**:
- All paths resolved through `EnvResolver`
- Configuration files for logical-to-physical mapping
- Environment variable overrides
- No hardcoded file paths in production code

**Status**: ✅ Complete (P1.1)

### 2. Single Source of Truth (SSOT)

**Definition**: Code exists in one place (seed repository) and is mapped to multiple locations via symbolic links.

**Implementation**:
- Seed code: `nucleus/Z-Spore/`
- Runtime mappings: `nucleus/Z-Microkernel/`, `organs/`, etc.
- Bootstrap system manages all mappings
- Updates propagate through symbolic links

**Status**: ✅ Complete (P1.4)

### 3. Thread-Safe State Management

**Definition**: Concurrent operations must be handled safely without race conditions.

**Implementation**:
- `_SandboxManager` class with threading locks
- Reference counting for activation/deactivation
- Thread-safe singleton pattern in `EnvResolver`
- Protected critical sections with locks

**Status**: ✅ Complete (P1.2)

### 4. Materialization Axiom

**Definition**: Every action produces concrete, observable output; void operations are explicit.

**Implementation**:
- All functions return meaningful values
- `None` returns are documented and intentional
- LinkManager provides detailed statistics
- Operation summaries printed to console

**Status**: ✅ Complete (P1.4, P1.5)

## Architecture Layers

> **Naming note**: This document uses the **L1–L5** layer model (legacy). The current
> codebase uses **Z-Spore / Z-Core / Z-Microkernel** naming:
> - Z-Spore (Genome/Seed) ≈ L3 Infrastructure + L4 Execution
> - Z-Core (Constitutional DNA) ≈ governance & constraints
> - Z-Microkernel (Runtime) ≈ L1 Physical + L2 Metabolic
> See [system-architecture.md](./system-architecture.md) for the Z-layer model.

### L1: Physical Layer

**Purpose**: Hardware and operating system abstraction.

**Components**:
- File system operations
- Process management
- Network communication
- Hardware interfaces

**Key Files**:
- `nucleus/Z-Microkernel/hardware/` (future)

### L2: Metabolic Layer

**Purpose**: Resource management, energy tracking, and billing.

**Components**:
- `D-Metabolism`: Energy taxation and billing
- `D-Storage`: Persistent storage management
- `D-Network`: Communication protocols

**Key Files**:
- `organs/D-Metabolism/`
- `organs/D-Storage/`
- `organs/D-Network/`

### L3: Infrastructure Layer

**Purpose**: Core services and utilities.

**Components**:
- `EnvResolver`: Path resolution and configuration
- `LinkManager`: Symbolic link management
- `_SandboxManager`: Sandbox state management
- `CognitiveBus`: LLM integration and reasoning

**Key Files**:
- `nucleus/Z-Spore/engine/env_resolver.py`
- `nucleus/Z-Spore/bootstrap.py` (LinkManager)
- `nucleus/Z-Spore/init/base_membrane.py` (_SandboxManager)
- `nucleus/Z-Spore/engine/cognitive_bus.py`

**Status**: ✅ Complete

### L4: Execution Layer

**Purpose**: Task execution, agent routing, and intent processing.

**Components**:
- `D-Execution`: Task execution engine
- `Agent Router Bridge`: Agent communication
- Intent processing and particle systems

**Key Files**:
- `organs/D-Execution/`
- `nucleus/Z-Microkernel/organs/bos_agent_router_bridge.py`
- `organs/D-Execution/organs/intent_digestor.py`

**Status**: ⚠️ Partial (intent systems in development)

### L5: Cognitive Layer

**Purpose**: Intelligence, reasoning, and decision-making.

**Components**:
- `CognitiveBus`: LLM adapter and reasoning interface
- `Archetype Distiller`: Pattern extraction
- Memory and learning systems

**Key Files**:
- `nucleus/Z-Spore/engine/cognitive_bus.py`
- `nucleus/Z-Spore/engine/archetype_distiller.py`

**Status**: ✅ Complete (API improved in P1.5)

## Key Components

### EnvResolver

**Purpose**: Centralized path resolution and configuration management.

**Features**:
- Singleton pattern with lazy initialization
- Environment variable overrides
- YAML/JSON configuration file support
- Path alias resolution
- Threshold and parameter management

**Usage**:
```python
from nucleus.Z_Spore.engine.env_resolver import EnvResolver, Config

# Get singleton instance
resolver = EnvResolver()

# Resolve paths
data_dir = resolver.resolve("DATA_DIR")
log_file = resolver.resolve("LOG_FILE")

# Access through global Config
root = Config.get_root()
threshold = Config.get_threshold("MAX_RETRIES")
```

**Improvements** (P1.1):
- Removed hardcoded default path
- Made BOS_ROOT mandatory
- Added error handling for invalid YAML
- Implemented absolute path resolution
- Added Config proxy for lazy initialization

### LinkManager

**Purpose**: Manages symbolic links between seed and runtime code.

**Features**:
- Automatic link verification
- Broken link recovery
- Regular file replacement
- Operation statistics
- Detailed logging

**Usage**:
```python
from nucleus.Z_Spore.bootstrap import LinkManager

manager = LinkManager(workspace, spore_root)

# Create/update links
manager.create_or_update_link("engine/env_resolver.py", "target/link.py")

# Verify links
is_valid = manager.verify_symlink(dst_path, src_path)

# View statistics
manager.print_summary()
```

**Improvements** (P1.4):
- Added verification method
- Automatic recovery of broken links
- Can replace regular files with symlinks
- Comprehensive operation summaries
- Better error handling

### _SandboxManager

**Purpose**: Thread-safe sandbox state management with reference counting.

**Features**:
- Thread-safe activation/deactivation
- Reference counting for multiple activations
- Prevents premature deactivation
- State query methods

**Usage**:
```python
from nucleus.Z_Spore.init.base_membrane import _SandboxManager

# Activate sandbox
_SandboxManager.activate()

# Check if active
if _SandboxManager.is_active():
    print("Sandbox is active")

# Deactivate when done
_SandboxManager.deactivate()
```

**Improvements** (P1.2):
- Replaced global variable with class
- Added threading.Lock for thread safety
- Implemented reference counting
- Removed global keyword usage
- Prevents race conditions

### CognitiveBus

**Purpose**: LLM integration and reasoning interface.

**Features**:
- Two-mode operation (Possession/Self)
- Structured output via schema
- Context management
- Type-safe API

**Usage**:
```python
from nucleus.Z_Spore.engine.cognitive_bus import CognitiveBus

# Create bus in Self mode
bus = CognitiveBus(mode="Self")

# Perform reasoning
result = bus.think(
    prompt="What is the meaning of life?",
    context={"session": "1"},
    schema={"response": "string"}
)
```

**Improvements** (P1.5):
- Complete type hints
- Enhanced docstrings with examples
- Clarified mode behavior
- Better IDE support

## Anatomical Mapping

### Seed vs Runtime

**Seed Code** (`nucleus/Z-Spore/`):
- Source of truth for all code
- Version controlled
- Updated via git
- Contains DNA patterns

**Runtime Code** (mapped locations):
- `nucleus/Z-Microkernel/` - Core kernel components
- `organs/` - Specialized organs
- `bin/` - Executable scripts
- Symbolic links to seed code

### Bootstrap Process

1. **Load Configuration**: Read environment variables and config files
2. **Initialize LinkManager**: Create manager instance
3. **Map Engines**: Link kernel engine components
4. **Map Organs**: Link specialized organs
5. **Map DNA**: Link DNA patterns
6. **Verify**: Validate all links
7. **Report**: Print summary statistics

**Execution**:
```bash
python3 -m nucleus.Z_Spore.bootstrap
```

Or programmatically:
```python
from nucleus.Z_Spore.bootstrap import genesis_reboot
genesis_reboot()
```

## Environment Configuration

### Required Variables

```bash
export BOS_ROOT=/path/to/SharedBrain
```

**Required**: Yes
**Purpose**: Root directory of B-OS installation
**Enforced by**: EnvResolver (throws error if not set)

### Optional Variables

```bash
export CC_SWITCH_DB=/path/to/cc-switch.db
export ANTIGRAVITY_CFG=/path/to/.antigravity_tools/accounts.json
export BOS_AGENT_ID=your-agent-id
```

**Purpose**: Optional tool configurations
**Default**: None

### Configuration Files

**ACT-env.yaml** (priority 1):
```yaml
PATHS:
  DATA_DIR: "data/storage"
  LOG_DIR: "logs"

THRESHOLD:
  MAX_RETRIES: 5
  TIMEOUT: 30
```

**ACT-env.json** (priority 2):
```json
{
  "PATHS": {
    "DATA_DIR": "data/storage"
  },
  "THRESHOLD": {
    "MAX_RETRIES": 5
  }
}
```

**Resolution Priority**:
1. Environment variable (highest)
2. YAML file
3. JSON file
4. Not found error

## Testing

### Unit Tests

**Location**: `tests/unit/microkernel/engine/`

**Test Coverage**:
- `test_env_resolver.py` - EnvResolver tests (13 tests)
- `test_link_manager.py` - LinkManager tests (11 tests)
- `test_sandbox_manager.py` - _SandboxManager tests (12 tests)

**Running Tests**:
```bash
# Run all unit tests
python3 -m pytest tests/unit/microkernel/engine/ -v

# Run specific test file
python3 -m pytest tests/unit/microkernel/engine/test_env_resolver.py -v

# Run with coverage
python3 -m pytest tests/unit/microkernel/engine/ --cov=nucleus.Z_Spore
```

**Test Status**: ✅ All 36 tests passing

### Integration Tests

**Location**: `tests/integration/`

**Purpose**: Test component interactions and end-to-end workflows

**Status**: ⚠️ In development

## Repair Status (Short-Term Architecture)

### Completed (4/7 - 57%)

✅ **P1.1: AST Path Scanner & Hardcoded Path Fixes**
- Created `scan_hardcoded_paths.py` scanner
- Fixed all 13 error-level hardcoded paths
- Removed default path from EnvResolver
- Made BOS_ROOT mandatory

✅ **P1.2: Sandbox State Management Refactor**
- Replaced global variable with _SandboxManager class
- Added thread-safe locks
- Implemented reference counting
- Removed global keyword usage

✅ **P1.4: Bootstrap Symlink Validation & Recovery**
- Introduced LinkManager class
- Added verification method
- Implemented automatic recovery
- Added operation summaries

✅ **P1.5: CognitiveBus API Improvements**
- Added complete type hints
- Enhanced docstrings
- Added usage examples
- Clarified mode behavior

### In Progress (1/7 - 14%)

⏳ **P1.7: Unit Test Coverage**
- Created test files for EnvResolver, LinkManager, _SandboxManager
- Fixed import issues (created Z_Spore symlink)
- All 36 tests passing

### Not Started (1/7 - 14%)

⏳ **P2.1: Documentation Completion**
- Created ENVIRONMENT_SETUP.md
- Created BOOTSTRAP_USAGE.md
- Created this ARCHITECTURE.md

### Skipped (1/7 - 14%)

❌ **P1.6: Windows Compatibility**
- Skipped per user request
- Symlinks behave differently on Windows
- Would require alternative approach

## Future Improvements

### Short-Term

1. **Complete Documentation**
   - API reference for all components
   - Troubleshooting guide
   - Developer tutorial

2. **Integration Tests**
   - End-to-end workflow testing
   - Component interaction testing
   - Performance benchmarks

3. **Error Handling**
   - Centralized error handling
   - Better error messages
   - Recovery strategies

### Medium-Term

1. **Performance Optimization**
   - Lazy loading improvements
   - Caching strategies
   - Reduced overhead

2. **Monitoring & Observability**
   - Metrics collection
   - Performance tracking
   - Health checks

3. **Enhanced Testing**
   - Property-based testing
   - Fuzz testing
   - Chaos engineering

### Long-Term

1. **Windows Support**
   - Alternative to symlinks
   - Cross-platform compatibility
   - Unified API

2. **Distributed Architecture**
   - Multi-node deployment
   - Service discovery
   - Load balancing

3. **Advanced Features**
   - Hot reloading
   - Zero-downtime updates
   - Automatic scaling

## Design Patterns Used

### Singleton Pattern
- **Components**: EnvResolver, Config
- **Purpose**: Single instance for global state
- **Implementation**: Lazy initialization with proxy

### Proxy Pattern
- **Components**: Config (via _ConfigProxy)
-Purpose**: Lazy initialization, backward compatibility
- **Implementation**: Attribute delegation

### Manager Pattern
- **Components**: LinkManager, _SandboxManager
- **Purpose**: Encapsulate complex operations
- **Implementation**: State management, statistics tracking

### Strategy Pattern
- **Components**: CognitiveBus (Possession/Self modes)
- **Purpose**: Different behaviors based on context
- **Implementation**: Mode selection, conditional logic

## Conventions

### File Naming
- Python files: `snake_case.py`
- Classes: `PascalCase`
- Functions/variables: `snake_case`
- Constants: `UPPER_SNAKE_CASE`

### Directory Structure
```
nucleus/
  Z-Spore/           # Seed code (SSOT)
    engine/          # Core engine components
    init/            # Initialization code
    dna/             # DNA patterns
  Z-Microkernel/     # Runtime kernel (symlinks)
    organs/          # Kernel organs

organs/
  D-Economy/        # Energy metabolism and resource management
  D-Excretion/      # Metabolic cleanup and garbage collection
  D-Execution/      # Task execution and agent orchestration
  D-Gateway/        # P2P communication and federation gateway
  D-Genesis/        # System bootstrap and evolution
  D-Governance/     # Role governance and policy approval
  D-Harvest/        # Knowledge harvesting and data sources
  D-Immunity/       # Security audit and threat protection
  D-KnowledgeIntegration/  # Semantic search and FactGraph
  D-Logos/          # Documentation governance and meta-validation
  D-Memory/         # Knowledge persistence and semantic index
  D-Monitoring/     # Topology monitoring, metrics, and alerting

tests/
  unit/             # Unit tests
  integration/      # Integration tests

docs/               # Documentation
```

### Import Style
```python
# Absolute imports preferred
from nucleus.Z_Spore.engine.env_resolver import EnvResolver

# Relative imports within package
from .env_resolver import EnvResolver

# Module-level imports at top
import os
import sys
from pathlib import Path
```

## Security Considerations

### Path Traversal Prevention
- All paths resolved through EnvResolver
- No user-supplied paths used directly
- Path validation before file operations

### Sandbox Enforcement
- BaseMembrane enforces access controls
- Threat reporting and logging
- Energy taxation for resource usage

### Thread Safety
- Critical sections protected by locks
- No race conditions in state management
- Safe concurrent operations

## Performance Considerations

### Path Resolution
- Cached after first lookup
- Minimal overhead for repeated access
- Lazy initialization reduces startup time

### Link Management
- Verification only on changes
- Statistics tracking is O(1)
- Batch operations supported

### Sandbox Management
- Lock acquisition is lightweight
- Reference counting is O(1)
- No unnecessary synchronization

## Maintenance Guidelines

### Adding New Mappings

1. Add source file to `nucleus/Z-Spore/`
2. Add mapping to appropriate list in `bootstrap.py`
3. Run bootstrap to create link
4. Test new functionality
5. Update documentation

### Updating Existing Code

1. Modify source in `nucleus/Z-Spore/`
2. Run bootstrap to verify mappings
3. Run tests to ensure compatibility
4. Update documentation if needed

### Debugging Tips

1. Check BOS_ROOT is set
2. Verify configuration files exist
3. Run bootstrap and check output
4. Review LinkManager statistics
5. Check test output for errors

## References

- **Z-Core Genome**: `nucleus/Z-Core/00-genome/`
- **DNA Patterns**: `nucleus/Z-Spore/dna/`
- **Repair Summary**: `IMPLEMENTATION_PROGRESS.md`
- **Task Summaries**: `P1.*_summary.md`

---

**Document Version**: 2.0
**Last Modified**: March 2, 2026
**Maintained By**: B-OS Architecture Team
**Review Cycle**: Quarterly
