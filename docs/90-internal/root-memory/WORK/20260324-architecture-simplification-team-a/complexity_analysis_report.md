---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain B-OS Architecture Complexity Analysis
**Date**: 2026-03-24
**Team**: Team A (Architecture Simplification)
**Phase": OBSERVE/BUILD

## Executive Summary

Initial analysis reveals significant architectural complexity and technical debt across 12 domains. This report documents the current state and identifies the Top 10 complexity hotspots requiring immediate attention.

## System Scale

- **Total Domains**: 12 (D-Economy, D-Excretion, D-Execution, D-Gateway, D-Genesis, D-Governance, D-Harvest, D-Immunity, D-KnowledgeIntegration, D-Logos, D-Memory, D-Monitoring)
- **Python Files**: 7,140+ files in organs directory
- **Test Files**: 638 test files with 9,560+ test functions
- **Passing Tests**: 561+ tests passing

## Top 10 Complexity Hotspots

### 1. D-Execution (151 organ files)
**Rank**: #1 (Highest Complexity)
**Metrics**:
- 151 Python organ files
- High internal coupling with overlapping orchestration layers
- Multiple orchestrators: agent_orchestrator, semantic_orchestrator, ils_engine, mapping_engine, workflow_engine_v4
- Cross-domain imports: 375 occurrences of D_XXX imports in 164 files

**Issues**:
- No clear single-responsibility decomposition
- Multiple orchestration layers without clear boundaries
- agent_orchestrator.py (1,072 LOC) with excessive coupling

### 2. Naming Convention Chaos (Dual Import Paths)
**Rank**: #2 (Systemic Issue)
**Metrics**:
- 375 occurrences of `from organs.D_XXX` imports across 164 files
- 33 occurrences of `from organs.D-XXX` imports across 12 files
- 12 domains with symlink aliases (D_XXX → D-XXX)

**Issues**:
- Dual import paths break static analysis tools
- Hyphenated names (D-XXX) invalid for PEP 503 package names
- mypy cannot analyze full repository
- Creates migration burden for all new code

### 3. Cross-Domain Violations (51 files)
**Rank**: #3 (Architecture Violation)
**Metrics**:
- 51 files import across organ domains directly
- 7 files in Z-Spore/archetypes/organs import from D-Execution (reverse dependency)

**Issues**:
- Violates layered architecture (organs → nucleus only)
- Z-Spore should not import from D-Domains
- Lazy imports used to bypass architectural boundaries

### 4. EventBus Performance Issues
**Rank**: #4 (Infrastructure Bottleneck)
**Metrics**:
- No connection pooling for SQLite operations
- Missing automatic cleanup mechanisms
- No performance monitoring or metrics
- Single table with no indexes

**Issues**:
- Connection leaks (332+ detected)
- No backpressure mechanism
- P99 query latency unknown
- Missing dead letter queue

### 5. Circular Dependencies (31 documented)
**Rank**: #5 (Architectural Debt)
**Metrics**:
- 31 circular dependencies detected
- Multiple dependency cycles across domains
- Lazy imports hide true dependency graph

**Issues**:
- Breaks DAG requirement for layered architecture
- Makes system hard to reason about
- Complicates testing and maintenance

### 6. Resource Leaks (332+ connection leaks)
**Rank**: #6 (Stability Risk)
**Metrics**:
- 332 sqlite3 connection leaks detected
- Connections not closed under exceptions
- Database locks causing test failures

**Issues**:
- Database disk image corruption (traces.db 123M)
- Test cascade failures
- Resource exhaustion under load

### 7. Path Persistence Issues (/tmp/ usage)
**Rank**: #7 (Production Risk)
**Metrics**:
- /tmp/ used for persistent data in multiple locations
- BOS_MEMORY_DIR, BOS_WORKSPACE_DIR, BOS_SHARED_DIR all default to /tmp/
- POSIX violation (/tmp/ not guaranteed persistent)

**Issues**:
- Data loss on system reboot
- Inappropriate for production use
- Configuration management needed

### 8. Z-Microkernel Scope Creep
**Rank**: #8 (Architectural Boundary Issue)
**Metrics**:
- 17 subdirectories in Z-Microkernel
- 256-line __init__.py with high re-export overhead
- Acts as both routing AND operational layer

**Issues**:
- Unclear boundary between routing vs operations
- Contains monitoring, logging, session management
- Should be routing/syscall only

### 9. D-Logos Complexity (28 components)
**Rank**: #9 (Domain Complexity)
**Metrics**:
- meta_validate.py (1,224 LOC)
- pipeline_steps.py (999 LOC)
- cli.py (921 LOC)
- All directly coupled

**Issues**:
- Large files with multiple responsibilities
- No clear decomposition
- Hard to test and maintain

### 10. Test Coverage Gaps
**Rank": #10 (Quality Risk)
**Metrics**:
- 638 test files but architecture violations not caught
- Tests don't enforce layering rules
- Missing architectural unit tests

**Issues**:
- Current tests don't prevent regression
- Need architectural test framework
- Dependency violations not caught in CI

## Key Findings

### Critical Issues (P0)
1. **31 circular dependencies** must be resolved
2. **Dual naming conventions** (D_XXX vs D-XXX) must be unified
3. **332+ connection leaks** must be fixed
4. **EventBus lacks** connection pooling and monitoring
5. **51 cross-domain violations** of layered architecture

### High Priority Issues (P1)
1. **Path persistence** using /tmp/ in production
2. **Z-Microkernel scope** needs boundary clarification
3. **Large files** (>1000 LOC) need decomposition
4. **Test coverage** for architecture violations needed

### Medium Priority Issues (P2)
1. **Static analysis tools** blocked by naming
2. **Performance monitoring** gaps
3. **Documentation** needs updating for D-XXX names

## Recommendations

### Immediate Actions (Week 1-2)
1. Run comprehensive dependency analysis to identify ALL circular dependencies
2. Establish performance baselines for EventBus
3. Create architectural unit test framework
4. Document all 31 circular dependency paths

### Short-term Actions (Week 3-8)
1. Build automated dependency detection tools
2. Establish architecture review workflow
3. Begin D_XXX → D-XXX migration (pilot with D_Harvest)
4. Start circular dependency resolution

### Medium-term Actions (Week 9-14)
1. Complete naming unification
2. Implement EventBus connection pooling
3. Fix all connection leaks
4. Establish architecture review CI checks

## Next Steps

1. **Detailed dependency analysis**: Map all 31 circular dependencies with full paths
2. **Complexity scoring**: Assign coupling density scores to each hotspot
3. **Risk assessment**: Prioritize fixes by impact and risk
4. **Tooling**: Build automated detection and prevention tools

---

**Status**: Initial analysis complete
**Progress**: ISC-P0-01 through ISC-P0-03 pending detailed analysis
**Next**: Execute detailed dependency analysis and complexity scoring
