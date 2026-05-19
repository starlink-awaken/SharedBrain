---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Critical Fixes Roadmap

> Roadmap / proposal only. This document records an earlier remediation plan and
> should not be treated as the live status board.
> The active debt source of truth is
> `docs/25-implementation/milestones/tech-debt-tracker.md`.

**Priority:** P0 - Immediate Action Required  
**Target Release:** v10.1.0  
**Estimated Effort:** 4-6 weeks

---

## Phase 1: Security Hardening (Week 1)

### 1.1 Remove eval() Calls

**Files to Audit:**
```bash
grep -rn "eval(" nucleus/ organs/ --include='*.py' | grep -v "literal_eval"
```

**Fix Pattern:**
```python
# BEFORE (nucleus/Z_Core/config_loader.py)
def parse_config_value(value):
    if value.startswith('eval:'):
        return eval(value[5:])  # DANGEROUS
    return value

# AFTER
import ast
import json

def parse_config_value(value):
    if value.startswith('json:'):
        return json.loads(value[5:])
    elif value.startswith('literal:'):
        return ast.literal_eval(value[8:])
    return value
```

**Validation:**
```python
# test_security.py
def test_no_eval_in_codebase():
    result = subprocess.run(
        ['grep', '-r', 'eval(', 'nucleus/', 'organs/'],
        capture_output=True
    )
    assert result.stdout == b'', "Found eval() calls"
```

---

### 1.2 Remove exec() Calls

**Common Patterns Found:**
```python
# BEFORE
exec(f"from {module_name} import {class_name}")

# AFTER
import importlib
module = importlib.import_module(module_name)
cls = getattr(module, class_name)
```

**Whitelist Approach:**
```python
# Safe dynamic loading with whitelist
ALLOWED_MODULES = {
    'organs.D_Execution.organs': ['AgentOrchestrator', 'WorkerPool'],
    'organs.D_Memory.organs': ['MemoryManager', 'VectorIndex'],
}

def safe_import(module_path, class_name):
    if module_path not in ALLOWED_MODULES:
        raise SecurityError(f"Module {module_path} not whitelisted")
    if class_name not in ALLOWED_MODULES[module_path]:
        raise SecurityError(f"Class {class_name} not whitelisted")
    
    module = importlib.import_module(module_path)
    return getattr(module, class_name)
```

---

### 1.3 Add Security Scanning to CI

```yaml
# .github/workflows/security.yml
name: Security Scan

on: [push, pull_request]

jobs:
  security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Run Bandit
        run: |
          pip install bandit
          bandit -r nucleus/ organs/ -f json -o bandit-report.json
          bandit -r nucleus/ organs/ -ll || true
      
      - name: Check for eval/exec
        run: |
          if grep -r "eval(" nucleus/ organs/ --include='*.py' | grep -v "literal_eval"; then
            echo "ERROR: Found eval() calls"
            exit 1
          fi
          
          if grep -r "exec(" nucleus/ organs/ --include='*.py'; then
            echo "ERROR: Found exec() calls"
            exit 1
          fi
          
      - name: Safety Check
        run: |
          pip install safety
          safety check -r requirements.txt
```

---

## Phase 2: Architecture Compliance (Week 2-3)

### 2.1 Fix Layer Violations

**Current State:**
```
46 L2 violations detected
```

**Fix Strategy:**

For each violation:
```python
# Violation in organs/D_Execution/organs/agent_orchestrator.py:22
from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

# FIX: Use facade instead
from nucleus.Z_Microkernel.facades.path_facade import resolve_path

class AgentOrchestrator(BaseMembrane):
    async def resolve_task_path(self, task_id):
        # OLD: path = PathResolver.resolve(task_id)
        # NEW:
        path = await resolve_path(f"bos://D-Execution/task/{task_id}")
```

**Missing Facades Checklist:**
- [ ] path_facade.py (exists, extend if needed)
- [ ] dna_facade.py (create if missing)
- [ ] identity_facade.py (create if missing)

---

### 2.2 Create Missing Facades

```python
# nucleus/Z_Microkernel/facades/dna_facade.py
"""Facade for accessing L0 DNA without direct imports."""

from typing import Any
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

class DNAFacade(BaseMembrane):
    """Provides safe access to L0 DNA."""
    
    async def get_constant(self, name: str) -> Any:
        """Get DNA constant via BOS-URI."""
        result = await self.call_uri(
            "bos://Z-Spore/dna/get",
            {"name": name}
        )
        return result.get("value")
    
    async def get_archetype(self, archetype_id: str) -> dict:
        """Get archetype definition."""
        result = await self.call_uri(
            "bos://Z-Spore/dna/archetype",
            {"id": archetype_id}
        )
        return result

# Singleton instance
dna_facade = DNAFacade()

# Convenience functions
async def get_constant(name: str) -> Any:
    return await dna_facade.get_constant(name)
```

---

### 2.3 Add CI Check for Layer Compliance

```yaml
# .github/workflows/architecture.yml
name: Architecture Compliance

on: [push, pull_request]

jobs:
  layer-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Check Layer Violations
        run: |
          python3 bin/validate_layer_isolation.py --strict
          if [ $? -ne 0 ]; then
            echo "ERROR: Architecture layer violations detected"
            exit 1
          fi
      
      - name: Check Import Patterns
        run: |
          # Ensure L2 doesn't import from nucleus.Z_Core or nucleus.Z_Spore directly
          if grep -r "from nucleus.Z_Core" organs/ --include='*.py'; then
            echo "ERROR: Direct Z_Core imports in organs"
            exit 1
          fi
          
          if grep -r "from nucleus.Z_Spore" organs/ --include='*.py' | grep -v "interfaces"; then
            echo "ERROR: Direct Z_Spore imports in organs"
            exit 1
          fi
```

---

## Phase 3: Module Refactoring (Week 3-4)

### 3.1 Split Large Modules

**Target:** execution_coordinator.py (907 lines)

```python
# BEFORE: organs/D_Execution/organs/execution_coordinator.py
class ExecutionCoordinator(BaseMembrane):
    # 907 lines handling everything

# AFTER: Split into focused modules

# organs/D_Execution/organs/coordinator/__init__.py
from .coordinator import ExecutionCoordinator

# organs/D_Execution/organs/coordinator/coordinator.py (200 lines)
class ExecutionCoordinator(BaseMembrane):
    def __init__(self):
        self.scheduler = TaskScheduler()
        self.worker_pool = WorkerPool()
        self.error_handler = ErrorHandler()
        self.metrics = MetricsReporter()
    
    async def coordinate(self, task):
        scheduled = await self.scheduler.schedule(task)
        worker = await self.worker_pool.acquire()
        try:
            result = await worker.execute(scheduled)
            await self.metrics.report_success(task)
            return result
        except Exception as e:
            await self.error_handler.handle(e, task)
            await self.metrics.report_failure(task)
        finally:
            await self.worker_pool.release(worker)

# organs/D_Execution/organs/coordinator/scheduler.py (150 lines)
class TaskScheduler:
    async def schedule(self, task: Task) -> ScheduledTask:
        # Scheduling logic

# organs/D_Execution/organs/coordinator/worker_pool.py (150 lines)
class WorkerPool:
    async def acquire(self) -> Worker:
        # Worker management

# organs/D_Execution/organs/coordinator/error_handler.py (100 lines)
class ErrorHandler:
    async def handle(self, error: Exception, task: Task):
        # Error handling

# organs/D_Execution/organs/coordinator/metrics.py (100 lines)
class MetricsReporter:
    async def report_success(self, task: Task):
        # Metrics
```

---

### 3.2 Complexity Analysis

```python
# tools/analyze_complexity.py
import ast
import os
from pathlib import Path
from radon.complexity import cc_visit

def analyze_module_complexity(filepath):
    with open(filepath) as f:
        code = f.read()
    
    blocks = cc_visit(code)
    complexities = {b.name: b.complexity for b in blocks}
    
    return {
        'file': filepath,
        'lines': len(code.splitlines()),
        'complexity': complexities,
        'max_complexity': max(complexities.values()) if complexities else 0
    }

def find_complex_modules(threshold=10):
    results = []
    for root, _, files in os.walk('organs'):
        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                analysis = analyze_module_complexity(filepath)
                if analysis['max_complexity'] > threshold:
                    results.append(analysis)
    return sorted(results, key=lambda x: x['max_complexity'], reverse=True)

if __name__ == '__main__':
    complex_modules = find_complex_modules()
    for mod in complex_modules[:20]:
        print(f"{mod['file']}: {mod['max_complexity']} (Cyclomatic)")
```

---

## Phase 4: Dependency Management (Week 4)

### 4.1 Migrate to Poetry

```toml
# pyproject.toml
[tool.poetry]
name = "sharedbrain-bos"
version = "10.0.0"
description = "Distributed Federal Sovereign Operating System"
authors = ["@Prime <prime@sharedbrain.local>"]
readme = "README.md"
license = "MIT"

[tool.poetry.dependencies]
python = "^3.13"
# Core dependencies
fastapi = "^0.104.0"
httpx = "^0.25.0"
pydantic = "^2.5.0"
# Database
sqlalchemy = "^2.0.0"
alembic = "^1.12.0"
# Security
cryptography = "^41.0.0"
# Testing
pytest = "^7.4.0"
pytest-asyncio = "^0.21.0"
# Linting
mypy = "^1.7.0"
black = "^23.0.0"
ruff = "^0.1.0"

[tool.poetry.group.dev.dependencies]
pytest-cov = "^4.1.0"
pytest-xdist = "^3.3.0"
bandit = "^1.7.5"
safety = "^2.3.0"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"

[tool.mypy]
python_version = "3.13"
strict = true
warn_return_any = true
warn_unused_configs = true

[tool.black]
line-length = 88
target-version = ['py313']

[tool.ruff]
line-length = 88
select = ["E", "F", "W", "I", "N", "D", "UP", "B", "C4", "SIM"]
```

---

### 4.2 Lock Dependencies

```bash
# Generate lock file
poetry lock

# Export to requirements.txt for backward compatibility
poetry export -f requirements.txt -o requirements.txt --without-hashes
poetry export -f requirements.txt -o requirements-dev.txt --with=dev --without-hashes
```

---

## Phase 5: Type Safety (Week 5-6)

### 5.1 Add Type Hints to Core

```python
# nucleus/Z_Microkernel/facades/state_facade.py
from typing import Any, Optional, Dict, List, TypeVar, Generic
from dataclasses import dataclass

T = TypeVar('T')

@dataclass
class StateResult(Generic[T]):
    success: bool
    data: Optional[T] = None
    error: Optional[str] = None

class StateFacade:
    async def store(
        self, 
        key: str, 
        value: Any, 
        ttl: Optional[int] = None
    ) -> StateResult[bool]:
        ...
    
    async def retrieve(self, key: str) -> StateResult[Any]:
        ...
    
    async def list_keys(
        self, 
        prefix: Optional[str] = None
    ) -> StateResult[List[str]]:
        ...
```

---

### 5.2 Add mypy to Pre-commit

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.7.0
    hooks:
      - id: mypy
        args: [--strict, --ignore-missing-imports]
        additional_dependencies: [types-requests]
  
  - repo: https://github.com/psf/black
    rev: 23.10.0
    hooks:
      - id: black
        language_version: python3.13
  
  - repo: https://github.com/charliermarsh/ruff-pre-commit
    rev: v0.1.0
    hooks:
      - id: ruff
        args: [--fix, --exit-non-zero-on-fix]
```

---

## Testing Strategy

### Security Tests

```python
# tests/security/test_no_eval_exec.py
import subprocess
import pytest

class TestSecurity:
    """Ensure no dangerous functions in codebase."""
    
    def test_no_eval_in_codebase(self):
        result = subprocess.run(
            ['grep', '-r', 'eval(', 'nucleus/', 'organs/', '--include=*.py'],
            capture_output=True
        )
        output = result.stdout.decode()
        # Allow literal_eval
        dangerous = [line for line in output.split('\n') 
                    if 'eval(' in line and 'literal_eval' not in line]
        assert not dangerous, f"Found eval() calls: {dangerous}"
    
    def test_no_exec_in_codebase(self):
        result = subprocess.run(
            ['grep', '-r', 'exec(', 'nucleus/', 'organs/', '--include=*.py'],
            capture_output=True
        )
        assert result.stdout == b'', "Found exec() calls"
```

---

## Rollback Plan

If any phase causes issues:

```bash
# Immediate rollback
git checkout v10.0.0
git checkout -b hotfix/rollback-v10.1

# Restore dependencies
pip install -r requirements.txt.v10.0.0

# Verify
./bin/bos health
pytest tests/ -q
```

---

## Success Criteria

| Metric | Before | Target | Validation |
|--------|--------|--------|------------|
| Security issues | 37 (eval/exec) | 0 | Bandit scan |
| Layer violations | 46 | 0 | validate_layer_isolation.py |
| Avg module size | 245 lines | <200 lines | wc -l |
| Type coverage | ~30% | >80% | mypy coverage |
| Test coverage | ? | >85% | pytest-cov |

---

## Timeline

```
Week 1: Security fixes (eval/exec removal)
Week 2: Architecture compliance (facades)
Week 3: Module refactoring (coordinator)
Week 4: Dependency management (poetry)
Week 5-6: Type safety (mypy)
```

**Target Release:** v10.1.0 (End of Week 6)

---

*This roadmap addresses all critical issues identified in the technical audit.*
