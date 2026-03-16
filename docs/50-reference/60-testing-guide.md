# Testing Guide

## Overview

This guide covers testing philosophy, requirements, patterns, and best practices for SharedBrain B-OS.

## Testing Philosophy

### Unit vs Integration vs E2E

| Test Type | Scope | Purpose | Tools |
|-----------|-------|---------|-------|
| **Unit Tests** | Single function/class in isolation | pytest |
| **Integration Tests** | Multiple components interacting | pytest |
| **E2E Tests** | Full system workflows | Playwright + pytest |

**Rule of Thumb:** Prefer unit tests for logic and integration tests for component interaction. Use E2E only for critical user journeys.

## Coverage Requirements

### Baseline: 55%

All code must maintain a minimum of 55% line coverage. This is tracked in CI.

### Quality Gates

- PRs cannot merge if coverage drops below baseline
- New modules require 70% coverage on first merge
- Critical components (security, state management) require 80%+ coverage

## Test Structure

### Directory Organization

```
tests/
├── unit/               # Unit tests (component isolation)
│   ├── nucleus/       # Core system tests
│   ├── organs/        # Domain organ tests
│   └── integration/    # Integration tests
├── integration/         # Cross-domain integration
│   ├── domains/       # End-to-end workflows
│   └── e2e/          # Playwright E2E tests
└── chaos/             # Chaos engineering tests
```

### Naming Conventions

- Unit tests: `test_<module>_<function>.py`
- Integration tests: `test_<domain>_<workflow>.py`
- E2E tests: `test_e2e_<feature>.py`

**Example:**
```
test_fact_graph_add.py      # Unit test for add_fact method
test_d_execution_flow.py    # Integration test for agent execution
test_e2e_task_submission.py # E2E test for task submission workflow
```

## Writing Tests

### Unit Test Patterns

```python
import pytest
from organs.D_Memory.organs.fact_graph import FactGraph

def test_add_fact_success():
    """Test successful fact addition."""
    graph = FactGraph(":memory:")
    result = graph.add_fact("Subject", "Predicate", "Object")

    assert result["status"] == "success"
    assert result["fact_id"] is not None
    assert "lamport_clock" in result

def test_add_fact_validation():
    """Test input validation."""
    graph = FactGraph(":memory:")

    # Empty strings should fail
    with pytest.raises(ValueError):
        graph.add_fact("", "Predicate", "Object")

    # None values handled correctly
    result = graph.add_fact("Subject", None, "Object")
    assert result["status"] == "success"
```

### Async Testing (pytest-asyncio)

```python
import pytest
import pytest_asyncio
from organs.D_Memory.organs.fact_graph import FactGraph

@pytest_asyncio
async def test_async_query(async_graph):
    """Test async query with database."""
    results = await async_graph.query(sub="Subject")
    assert isinstance(results, list)
    assert len(results) >= 0
```

### Mock Strategies

```python
from unittest.mock import MagicMock, patch
from nucleus.Z_Microkernel.organs.uri_router import Router

@pytest.mark.asyncio
async def test_router_call_with_mock():
    """Test router call with mocked MCP server."""
    with patch("organs.D_Gateway.mcp_server.server.MCPServer.call") as mock_call:
        mock_call.return_value = {"status": "success", "data": "test"}

        response = await Router.call("mcp://tool/call", {"tool": "test"})
        assert response["status"] == "success"
```

## Running Tests

### Local Development Workflow

```bash
# Run all unit tests
pytest tests/unit/

# Run specific test file
pytest tests/unit/organs/D-Memory/test_fact_graph.py

# Run with coverage report
pytest tests/unit/ --cov=organs --cov-report=html
```

### CI Pipeline

CI runs automatically on every push with:
- Unit tests
- Integration tests
- Code coverage checks
- Type checking (mypy)

## Test Maintenance

### Refactoring Tests

When refactoring code:
1. Write tests for the new structure first
2. Verify existing tests still pass
3. Update coverage if refactored paths changed

### Dealing with Flaky Tests

Flaky tests are marked with `@pytest.mark.flaky`:

```python
@pytest.mark.flaky(max_runs=3)
async def test_external_api_call():
    """Test external API that may be unreliable."""
    result = await call_external_api()
    assert result is not None
```

## Domain-Specific Testing

### D-Execution Agent Testing

```python
@pytest.mark.asyncio
async def test_agent_task_execution():
    """Test complete agent task lifecycle."""
    # Spawn agent
    # Wait for completion
    # Verify result
    assert agent_result["status"] == "completed"
```

### D-Memory Persistence Testing

```python
def test_fact_graph_crudt():
    """Test CRDT merge behavior."""
    graph_a = FactGraph(":memory:node_a")
    graph_b = FactGraph(":memory:node_b")

    # Add facts to both
    fact_a = graph_a.add_fact("Alice", "is", "Architect")
    fact_b = graph_b.add_fact("Bob", "is", "Builder")

    # Apply diff from A to B
    diff = graph_a.get_diff({"since_lamport": 0})
    res = graph_b.apply_sync({"facts": diff["facts"]})

    # Verify B has both facts
    results_b = graph_b.query(sub="Alice")
    assert any(r["sub"] == "Bob" for r in results_b)
```

### D-Immunity Security Testing

```python
def test_permission_denial():
    """Test unauthorized agent blocking."""
    guard = ImmunityGuard(":memory:")

    # Try to execute unauthorized action
    result = guard.check_permission("unauthorized_agent", "delete_all")

    assert result["granted"] is False
    assert "blocked" in result["reason"].lower()
```

### Cross-Domain Integration Testing

```python
@pytest.mark.asyncio
async def test_memory_to_execution_flow():
    """Test memory data used by execution agent."""
    # Store fact in memory
    # Query from execution agent
    # Verify data consistency
    assert retrieved_fact == stored_fact
```

## Performance Testing

```python
import pytest
import time

def test_query_performance():
    """Query should complete within 100ms."""
    graph = FactGraph(":memory:")

    start = time.time()
    results = graph.query(sub="test")
    duration = (time.time() - start) * 1000

    assert duration < 100  # 100ms threshold
    assert len(results) > 0
```

## Troubleshooting

### Common Test Failures

| Issue | Solution |
|-------|----------|
| Import errors | Ensure `PYTHONPATH` includes project root |
| Database locked | Use `tmp_path` fixture for isolation |
| Async timeout | Increase timeout in pytest-asyncio mark |
| Flaky external tests | Use `@pytest.mark.flaky` with retries |

## Additional Resources

- [pytest documentation](https://docs.pytest.org/)
- [pytest-asyncio documentation](https://pytest-asyncio.readthedocs.io/)
- [Playwright documentation](https://playwright.dev/python/)
