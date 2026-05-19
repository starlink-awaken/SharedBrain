---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Architecture Simplification Technical Implementation Plan
**Date**: 2026-03-24
**Team": Team A (Architecture Simplification)
**Duration": 14 weeks
**Status": Phase 1 - Planning

## Overview

This document provides detailed technical guidance for completing 30 ISC-P0 standards for SharedBrain B-OS architecture simplification and decoupling.

## Phase 1: Analysis & Detection (Week 1-2)

### 1.1 Comprehensive Dependency Analysis
**Objective**: Identify and document ALL circular dependencies

**Tools**:
- Enhanced `bin/devtools/architecture/architecture_review.py`
- Custom AST-based dependency graph builder
- Visualization with graphviz

**Deliverables**:
- [ ] Complete dependency graph (all 12 domains)
- [ ] List of all circular dependency cycles with full paths
- [ ] Complexity hotspot ranking with coupling density scores
- [ ] Cross-domain violation report (51+ files)

**ISC Criteria**: ISC-P0-01 through ISC-P0-03

### 1.2 Performance Baseline Establishment
**Objective**: Establish current performance metrics for EventBus

**Metrics to Capture**:
- Publish latency (P50, P95, P99)
- Queue depth under load
- Subscriber count distribution
- Error rates
- Connection pool utilization (if any)

**Tools**:
- pytest-benchmark for microbenchmarks
- Custom load testing scripts
- Existing monitoring infrastructure

**Deliverables**:
- [ ] Performance baseline report
- [ ] Load testing methodology
- [ ] Performance regression test suite

**ISC Criteria**: Foundation for ISC-P0-23 through ISC-P0-27

## Phase 2: Foundation & Tooling (Week 3-4)

### 2.1 Automated Dependency Detection
**Objective**: Build tools to prevent circular dependencies

**Components**:
1. **Circular Dependency Detector**
   ```python
   # bin/devtools/circular_dep_detector.py
   - AST-based import analysis
   - Cycle detection using Tarjan's algorithm
   - CI integration
   ```

2. **Layering Violation Detector**
   ```python
   # bin/devtools/layering_checker.py
   - Enforce organs → nucleus only
   - Flag reverse dependencies
   - Support approved exceptions via whitelist
   ```

3. **Naming Convention Validator**
   ```python
   # bin/devtools/naming_validator.py
   - Check for D_XXX references
   - Validate D-XXX format usage
   - Update CI checks
   ```

**ISC Criteria**: ISC-P0-12, ISC-P0-33

### 2.2 Architecture Review Process
**Objective**: Establish governance for new components

**Components**:
1. **Review Checklist** (`docs/90-internal/governance/architecture-review-checklist.md`)
   - Dependency analysis
   - Naming convention check
   - Layering verification
   - Performance impact assessment
   - Test coverage requirements

2. **Approval Workflow**
   ```python
   # bin/devtools/architecture_review.py --check-before-commit
   - Pre-commit hook integration
   - GitHub Actions integration
   - Automated approval for simple changes
   - Manual review for complex changes
   ```

3. **Metrics Dashboard**
   ```python
   # bin/bos_cli/architecture_metrics.py
   - Dependency graph visualization
   - Complexity trends over time
   - Architecture compliance score
   ```

**ISC Criteria**: ISC-P0-28 through ISC-P0-35

### 2.3 Architectural Unit Test Framework
**Objective**: Create tests to prevent regression

**Test Categories**:
1. **Import Hygiene Tests**
   ```python
   # tests/unit/architecture/test_import_hygiene.py
   - No D_XXX imports
   - No cross-domain direct imports
   - No reverse dependencies (nucleus → organs)
   ```

2. **Layering Tests**
   ```python
   # tests/unit/architecture/test_layering.py
   - Z-Spore doesn't import from D-Domains
   - Z-Core doesn't import from D-Domains
   - Z-Microkernel doesn't import from D-Domains
   ```

3. **Circular Dependency Tests**
   ```python
   # tests/unit/architecture/test_circular_deps.py
   - Dependency graph is DAG
   - No cycles detected
   - All dependencies are acyclic
   ```

**ISC Criteria**: ISC-P0-18, ISC-P0-53

## Phase 3: Naming Unification (Week 5-6)

### 3.1 Pilot Migration: D_Harvest → D-Harvest
**Objective**: Test migration process on single domain

**Steps**:
1. **Preparation**
   ```bash
   # Create backup
   cp -r organs/D_Harvest organs/D_Harvest.backup

   # Find all imports
   grep -r "D_Harvest" --include="*.py" .
   ```

2. **Directory Rename**
   ```bash
   git mv organs/D_Harvest organs/D-Harvest
   ```

3. **Import Updates**
   ```bash
   # Update all imports
   find . -name "*.py" -type f -exec sed -i '' 's/from organs\.D_Harvest/from organs.D-Harvest/g' {} +
   find . -name "*.py" -type f -exec sed -i '' 's/import organs\.D_Harvest/import organs.D-Harvest/g' {} +
   ```

4. **Validation**
   ```bash
   # Run tests
   pytest tests/unit/organs/D-Harvest/ -v
   pytest tests/integration/ -k "harvest" -v

   # Check imports
   python3 -c "from organs.D-Harvest import ..."
   ```

5. **Symlink Removal**
   ```bash
   # Remove old symlink if exists
   rm organs/D_Harvest  # if symlink
   ```

**Rollback Plan**:
```bash
git mv organs/D-Harvest organs/D_Harvest
# Revert import changes
git checkout .
```

**ISC Criteria**: ISC-P0-13 through ISC-P0-18

### 3.2 Full Domain Migration
**Objective**: Apply migration to remaining domains

**Domains to Migrate**:
- D_Economy → D-Economy (symlink)
- D_Excretion → D-Excretion (symlink)
- D_Execution → D-Execution (symlink)
- D_Gateway → D-Gateway (symlink)
- D_Genesis → D-Genesis (symlink)
- D_Governance → D-Governance (symlink)
- D_Immunity → D-Immunity (symlink)
- D_KnowledgeIntegration → D-KnowledgeIntegration (directory)
- D_Logos → D-Logos (symlink)
- D_Memory → D-Memory (symlink)
- D_Monitoring → D-Monitoring (symlink)

**Batch Migration Strategy**:
```bash
# Use /batch skill for consistent refactoring
Skill("batch", "Apply D_XXX → D-XXX migration across all domains")
```

**ISC Criteria**: ISC-P0-13 through ISC-P0-18

## Phase 4: Circular Dependency Resolution (Week 7-10)

### 4.1 Dependency Injection Pattern
**Objective**: Break circular dependencies using DI

**Pattern**:
```python
# Before (circular)
# organs/D-Execution/organs/agent_orchestrator.py
from organs.D_Memory.organs.fact_graph import FactGraph  # Circular

# After (DI)
class AgentOrchestrator:
    def __init__(self, fact_graph: FactGraph):
        self.fact_graph = fact_graph

# Factory/function main
fact_graph = FactGraph()
orchestrator = AgentOrchestrator(fact_graph)
```

### 4.2 EventBus for Cross-Domain Communication
**Objective**: Replace direct imports with event-driven communication

**Pattern**:
```python
# Before (direct import)
from organs.D_Memory.organs.fact_graph import FactGraph
fg = FactGraph()
fg.add_triple(...)

# After (event-driven)
from nucleus.Z-Microkernel.organs.event_bus import publish_event
await publish_event(
    event_type=EventType.TRIPLE_ADDED,
    source="execution",
    payload={"triple": ...}
)
```

### 4.3 Layering Enforcement
**Objective**: Eliminate reverse dependencies

**Rules**:
1. **Z-Spore** (L0) → NO imports from D-Domains
2. **Z-Core** (L1) → NO imports from D-Domains
3. **Z-Microkernel** (L2) → NO imports from D-Domains
4. **D-Domains** (L3) → Can import from Z-layers, not other D-Domains

**Fix Example**:
```python
# Before (violation - Z-Spore imports D-Execution)
# nucleus/Z-Spore/archetypes/organs/eternal_pulse.py
from organs.D-Execution.organs.execution_coordinator import Coordinator

# After (use EventBus or dependency injection)
from nucleus.Z-Microkernel.organs.event_bus import get_event_bus
event_bus = get_event_bus()
# Subscribe to execution events instead
```

**ISC Criteria**: ISC-P0-04 through ISC-P0-12

## Phase 5: EventBus Enhancement (Week 11-12)

### 5.1 Connection Pool Implementation
**Objective**: Add connection pooling to EventBus

**Design**:
```python
# nucleus/Z-Microkernel/organs/event_bus.py (enhanced)
import sqlite3
from queue import Queue
from contextlib import contextmanager

class EventBusConnectionPool:
    def __init__(self, db_path: str, pool_size: int = 10):
        self.db_path = db_path
        self.pool_size = pool_size
        self.pool = Queue(maxsize=pool_size)
        self._initialize_pool()

    def _initialize_pool(self):
        for _ in range(self.pool_size):
            conn = sqlite3.connect(self.db_path)
            self.pool.put(conn)

    @contextmanager
    def get_connection(self):
        conn = self.pool.get()
        try:
            yield conn
        finally:
            self.pool.put(conn)

    def cleanup(self):
        while not self.pool.empty():
            conn = self.pool.get()
            conn.close()
```

**ISC Criteria**: ISC-P0-19 through ISC-P0-22

### 5.2 Performance Monitoring
**Objective**: Add metrics to EventBus

**Metrics**:
```python
# nucleus/Z-Microkernel/organs/event_bus_metrics.py
class EventBusMetrics:
    def __init__(self):
        self.publish_latency = Histogram()
        self.queue_depth = Gauge()
        self.subscriber_count = Gauge()
        self.error_rate = Counter()

    def record_publish(self, latency_ms: float):
        self.publish_latency.observe(latency_ms)

    def record_error(self):
        self.error_rate.inc()
```

**ISC Criteria**: ISC-P0-21, ISC-P0-23

### 5.3 Database Indexing
**Objective**: Improve query performance

**Migration**:
```sql
-- Event table indexes
CREATE INDEX IF NOT EXISTS idx_events_type ON events(event_type);
CREATE INDEX IF NOT EXISTS idx_events_source ON events(source);
CREATE INDEX IF NOT EXISTS idx_events_target ON events(target);
CREATE INDEX IF NOT EXISTS idx_events_timestamp ON events(timestamp);
CREATE INDEX IF NOT EXISTS idx_events_trace_id ON events(trace_id);
```

**ISC Criteria**: ISC-P0-22, ISC-P0-23

## Phase 6: Path & Resource Management (Week 13)

### 6.1 Path Configuration Migration
**Objective**: Replace /tmp/ with persistent storage

**Configuration**:
```python
# config/paths.py (new)
import os
from pathlib import Path

# Default to persistent locations
BOS_DATA_DIR = Path(os.getenv("BOS_DATA_DIR", "/var/lib/sharedbrain"))
BOS_MEMORY_DIR = Path(os.getenv("BOS_MEMORY_DIR", BOS_DATA_DIR / "memory"))
BOS_WORKSPACE_DIR = Path(os.getenv("BOS_WORKSPACE_DIR", BOS_DATA_DIR / "workspaces"))
BOS_SHARED_DIR = Path(os.getenv("BOS_SHARED_DIR", BOS_DATA_DIR / "shared"))
BOS_STAGING_DIR = Path(os.getenv("BOS_STAGING_DIR", BOS_DATA_DIR / "staging"))
BOS_QUARANTINE_DIR = Path(os.getenv("BOS_QUARANTINE_DIR", BOS_DATA_DIR / "quarantine"))
```

**Validation**:
```python
# tests/unit/test_path_configuration.py
def test_no_tmp_paths():
    """Ensure no /tmp/ paths used for persistent data"""
    import config.paths as paths
    assert "/tmp/" not in str(paths.BOS_MEMORY_DIR)
    assert "/tmp/" not in str(paths.BOS_WORKSPACE_DIR)
```

**ISC Criteria**: ISC-P0-36 through ISC-P0-40

### 6.2 Connection Leak Fix
**Objective**: Fix all 332+ connection leaks

**Pattern**:
```python
# Before (leak)
conn = sqlite3.connect(db_path)
conn.execute(...)
conn.close()  # No exception handling

# After (safe)
with sqlite3.connect(db_path) as conn:
    conn.execute(...)
# Automatic cleanup, even on exception
```

**Automated Fix**:
```python
# bin/devtools/fix_connection_leaks.py
import ast
import sys

def fix_connection_leaks(file_path: Path):
    """Convert unsafe connections to context managers"""
    # AST-based transformation
    # Detect: conn = sqlite3.connect(...)
    # Replace with: with sqlite3.connect(...) as conn:
```

**ISC Criteria**: ISC-P0-41 through ISC-P0-48

## Phase 7: Integration & Validation (Week 14)

### 7.1 Full Regression Testing
**Objective**: Ensure no functionality broken

**Test Suite**:
```bash
# Run all tests
pytest tests/ -v --timeout=300

# Specific architectural tests
pytest tests/unit/architecture/ -v
pytest tests/integration/ -v

# Performance benchmarks
pytest tests/benchmark/ --benchmark-only
```

**ISC Criteria**: ISC-P0-61 through ISC-P0-65

### 7.2 Documentation & ADRs
**Objective**: Document all architectural decisions

**Required ADRs**:
1. ADR-circular-dependency-resolution.md
2. ADR-naming-convention-unification.md
3. ADR-eventbus-connection-pooling.md
4. ADR-path-persistence-fix.md
5. ADR-architecture-review-process.md

**ISC Criteria**: ISC-P0-21, ISC-P0-37, ISC-P0-46, ISC-P0-57

### 7.3 Rollback Procedures
**Objective**: Ensure safe deployment

**Rollback Plan**:
```bash
# For each major change, document rollback:
git revert <commit-hash>
# Or
git checkout <previous-tag>
# Re-deploy
```

**ISC Criteria**: ISC-P0-29, ISC-P0-60

## Success Criteria

### Quantitative
- [ ] All 66 ISC-P0 criteria passed
- [ ] 0 circular dependencies detected
- [ ] 0 D_XXX references remaining
- [ ] EventBus P99 latency < 100ms
- [ ] 0 connection leaks detected
- [ ] 0 /tmp/ paths for persistent data
- [ ] All 561+ tests passing
- [ ] Architecture compliance score ≥ 95%

### Qualitative
- [ ] Static analysis tools (mypy, ruff) work on full codebase
- [ ] Layered architecture clearly enforced
- [ ] Cross-domain communication via EventBus only
- [ ] Architecture review process established and followed
- [ ] Team consensus on architectural principles

## Risk Management

### High Risk Areas
1. **Circular dependency resolution** - May require architectural redesign
2. **Naming convention changes** - May break external integrations
3. **EventBus pooling** - May require API changes

### Mitigation Strategies
1. **Phased approach** - Validate each phase independently
2. **Comprehensive testing** - Catch issues early
3. **Rollback procedures** - Safe deployment at each stage
4. **Team communication** - Regular progress reports

## Communication Plan

### Weekly Reports
- Progress against ISC criteria
- Blockers and risks
- Next week's plan

### Stakeholder Updates
- Bi-weekly architecture review meetings
- Demo of working improvements
- Feedback integration

---

**Status**: Technical plan complete
**Next**: Begin Phase 1 execution
**Owner**: Team A (Architecture Simplification)
