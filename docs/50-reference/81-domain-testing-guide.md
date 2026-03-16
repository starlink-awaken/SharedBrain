# Domain Testing Guide

## Overview

This guide covers domain-specific testing patterns for SharedBrain B-OS, focusing on testing critical functionality within each domain organ.

## Domain Testing Matrix

| Domain | Critical Areas | Test Focus |
|---------|----------------|-------------|
| **D-Execution** | Agent spawning, task routing, cognitive gateway | Orchestration, state management |
| **D-Memory** | Fact graph operations, CRDT merge, semantic search | Data integrity, concurrent access |
| **D-Immunity** | Permission checks, resource locks, rate limiting | Security enforcement, audit trails |
| **D-Gateway** | MCP server, HTTP RPC, SSE events | Protocol compliance, event delivery |
| **D-Economy** | Energy optimization, resource allocation | Efficiency metrics |
| **D-Monitoring** | Metrics collection, alerts, SLO calculation | Accuracy, thresholds |

## D-Execution Domain Tests

### Agent Spawning Tests

```python
import pytest
import asyncio
from organs.D_Execution.organs.engine.cognitive_gateway import CognitiveGateway

@pytest.mark.asyncio
async def test_agent_spawn_success():
    """Test successful agent spawning."""
    gateway = CognitiveGateway(":execution:")

    result = await gateway.spawn_agent("test_agent", {"domain": "D-Memory"})

    assert result["success"] is True
    assert "agent_id" in result
    assert result["agent_id"].startswith("agent-")

@pytest.mark.asyncio
async def test_agent_spawn_with_invalid_domain():
    """Test agent spawning fails with invalid domain."""
    gateway = CognitiveGateway(":execution:")

    result = await gateway.spawn_agent("test_agent", {"domain": "D-Invalid"})

    assert result["success"] is False
    assert "error" in result
```

### Task Routing Tests

```python
@pytest.mark.asyncio
async def test_task_routing_to_correct_organ():
    """Test tasks are routed to correct domain organs."""
    gateway = CognitiveGateway(":execution:")

    # Spawn agent in D-Memory domain
    await gateway.spawn_agent("memory_agent", {"domain": "D-Memory"})

    # Execute memory task
    result = await gateway.execute_task("memory_agent", "query_fact", {"sub": "test"})

    assert result["success"] is True
    assert "executed_by" in result
    assert result["executed_by"] == "D-Memory"
```

### Cognitive Gateway State Tests

```python
@pytest.mark.asyncio
async def test_gateway_state_persistence():
    """Test gateway maintains state across restarts."""
    from pathlib import Path
    import tempfile

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "execution.db"

        gateway = CognitiveGateway(f"file://{db_path}")

        # Spawn agent
        await gateway.spawn_agent("test_agent", {})

        # Simulate restart
        del gateway
        gateway2 = CognitiveGateway(f"file://{db_path}")

        # Verify agent still registered
        agents = await gateway2.list_agents()
        assert any(a["name"] == "test_agent" for a in agents)
```

## D-Memory Domain Tests

### Fact Graph Integrity Tests

```python
import pytest
from organs.D_Memory.organs.fact_graph import FactGraph

def test_fact_add_retrieves_correctly():
    """Test added facts can be retrieved."""
    graph = FactGraph(":memory:")

    result = graph.add_fact("subject", "predicate", "object")
    assert result["success"] is True

    facts = graph.query(sub="subject", pred="predicate")
    assert len(facts) == 1
    assert facts[0]["obj"] == "object"

def test_fact_lamport_clock():
    """Test Lamport clock increments correctly."""
    graph = FactGraph(":memory:")

    result1 = graph.add_fact("s1", "p1", "o1")
    result2 = graph.add_fact("s2", "p2", "o2")

    facts1 = graph.query(sub="s1")
    facts2 = graph.query(sub="s2")

    assert facts1[0]["lamport_clock"] < facts2[0]["lamport_clock"]
```

### CRDT Merge Tests

```python
@pytest.mark.asyncio
async def test_crdt_merge_no_conflicts():
    """Test CRDT merge without conflicts produces correct result."""
    from organs.D_Memory.organs.fact_graph import FactGraph

    # Create two graph instances
    graph1 = FactGraph(":memory:")
    graph2 = FactGraph(":memory:")

    # Add same fact to both
    graph1.add_fact("user", "name", "Alice")
    graph2.add_fact("user", "name", "Alice")

    # Merge graph2 into graph1
    await graph1.merge_crdt(graph2)

    # Verify no duplicates
    facts = graph1.query(sub="user")
    assert len(facts) == 1

@pytest.mark.asyncio
async def test_crdt_merge_with_conflicts():
    """Test CRDT merge with conflicts uses resolution strategy."""
    graph1 = FactGraph(":memory:")
    graph2 = FactGraph(":memory:")

    # Add conflicting facts
    graph1.add_fact("user", "status", "active")
    graph2.add_fact("user", "status", "inactive")

    # Merge with conflict resolution
    await graph1.merge_crdt(graph2, resolve="latest_wins")

    # Verify resolution applied
    facts = graph1.query(sub="user", pred="status")
    assert len(facts) == 1
    assert facts[0]["obj"] in ["active", "inactive"]  # One won
```

### Semantic Search Tests

```python
@pytest.mark.asyncio
async def test_semantic_search_with_embeddings():
    """Test semantic search uses embeddings correctly."""
    from organs.D_Memory.organs.nks.semantic_search import SemanticSearch

    search = SemanticSearch(":memory:")

    # Add searchable facts
    await search.index_fact("user Alice works at Google")
    await search.index_fact("user Bob works at Microsoft")

    # Semantic query
    results = await search.search("employment companies")

    assert len(results) == 2
    assert any("Google" in r["obj"] for r in results)
    assert any("Microsoft" in r["obj"] for r in results)

@pytest.mark.asyncio
async def test_semantic_search_relevance_ranking():
    """Test semantic search ranks by relevance."""
    search = SemanticSearch(":memory:")

    # Add related facts
    await search.index_fact("Python programming language")
    await search.index_fact("Python snake species")
    await search.index_fact("Python tutorial")

    # Query for programming
    results = await search.search("Python code")

    # Programming context should rank higher
    assert results[0]["relevance_score"] > results[1]["relevance_score"]
```

## D-Immunity Domain Tests

### Permission Check Tests

```python
import pytest
from organs.D_Immunity.organs.immunity_guard import ImmunityGuard

def test_permission_granted_for_valid_role():
    """Test permission check grants access with valid role."""
    guard = ImmunityGuard(":immunity:")

    result = guard.check_permission(
        agent_id="agent-001",
        role="admin",
        resource="memory",
        action="delete"
    )

    assert result["status"] == "granted"

def test_permission_denied_for_insufficient_role():
    """Test permission check denies access with insufficient role."""
    guard = ImmunityGuard(":immunity:")

    result = guard.check_permission(
        agent_id="agent-002",
        role="observer",  # Read-only role
        resource="memory",
        action="delete"  # Write action
    )

    assert result["status"] == "denied"
    assert "reason" in result
```

### Resource Lock Tests

```python
@pytest.mark.asyncio
async def test_exclusive_lock_blocks_concurrent_writes():
    """Test exclusive lock prevents concurrent modifications."""
    from organs.D_Immunity.organs.resource_lock import ResourceLock
    import asyncio

    lock = ResourceLock()
    results = []

    async def writer1():
        async with lock.acquire("resource_1", mode="exclusive"):
            results.append("writer1_acquired")
            await asyncio.sleep(0.1)
            results.append("writer1_released")

    async def writer2():
        # Should wait for writer1 to release
        async with lock.acquire("resource_1", mode="exclusive"):
            results.append("writer2_acquired")

    await asyncio.gather(writer1(), writer2())

    assert results[0] == "writer1_acquired"
    assert results[1] == "writer1_released"
    assert results[2] == "writer2_acquired"  # After writer1

@pytest.mark.asyncio
async def test_read_lock_allows_concurrent_reads():
    """Test read lock allows concurrent reads."""
    lock = ResourceLock()
    read_count = 0

    async def reader():
        nonlocal read_count
        async with lock.acquire("resource_2", mode="read"):
            read_count += 1
            await asyncio.sleep(0.05)

    # 5 concurrent readers
    await asyncio.gather(*[reader() for _ in range(5)])

    assert read_count == 5  # All reads completed
```

### Rate Limiting Tests

```python
@pytest.mark.asyncio
async def test_rate_limit_allows_within_threshold():
    """Test rate limiter allows requests within limit."""
    from organs.D_Immunity.organs.persistent_rate_limiter import RateLimiter

    limiter = RateLimiter(max_requests=10, window_seconds=60)

    # 10 requests should all pass
    results = [await limiter.allow_request("agent_001") for _ in range(10)]

    assert all(results)

@pytest.mark.asyncio
async def test_rate_limit_blocks_exceeded():
    """Test rate limiter blocks when limit exceeded."""
    limiter = RateLimiter(max_requests=5, window_seconds=60)

    # First 5 should pass
    for _ in range(5):
        assert await limiter.allow_request("agent_001")

    # 6th should be blocked
    assert not await limiter.allow_request("agent_001")
```

## D-Gateway Domain Tests

### MCP Server Tests

```python
import pytest
from organs.D_Gateway.mcp_server.server import MCPServer

@pytest.mark.asyncio
async def test_mcp_tools_list():
    """Test MCP server returns available tools."""
    server = MCPServer()

    response = await server.list_tools()

    assert response["status"] == "success"
    assert "tools" in response
    assert isinstance(response["tools"], list)

@pytest.mark.asyncio
async def test_mcp_tool_execution():
    """Test MCP tool executes correctly."""
    server = MCPServer()

    response = await server.call_tool(
        name="memory_query",
        arguments='{"sub": "test"}'
    )

    assert response["success"] is True
    assert "result" in response
```

### SSE Events Tests

```python
import pytest
import asyncio
from organs.D_Gateway.mcp_server.server import MCPServer

@pytest.mark.asyncio
async def test_sse_events_delivered():
    """Test SSE events are delivered to subscribers."""
    server = MCPServer()
    events_received = []

    async def event_handler(event):
        events_received.append(event)

    # Subscribe to events
    await server.subscribe_events(event_handler)

    # Emit an event
    await server.emit_event({
        "type": "task_completed",
        "data": {"task_id": "test_001"}
    })

    # Wait for event to be delivered
    await asyncio.sleep(0.1)

    assert len(events_received) == 1
    assert events_received[0]["type"] == "task_completed"
```

## Domain Test Organization

### Test Directory Structure

```
tests/
├── unit/
│   ├── organs/
│   │   ├── D_Execution/
│   │   ├── D_Memory/
│   │   ├── D_Immunity/
│   │   ├── D_Gateway/
│   │   ├── D_Economy/
│   │   └── D_Monitoring/
├── integration/
│   ├── domains/
│   │   ├── memory_to_execution.py
│   │   ├── governance_to_immunity.py
│   │   └── gateway_to_all.py
└── domain_tests/
    ├── d_execution_test_suite.py
    ├── d_memory_test_suite.py
    ├── d_immunity_test_suite.py
    └── d_gateway_test_suite.py
```

### Running Domain-Specific Tests

```bash
# Run tests for specific domain
pytest tests/unit/organs/D_Memory/ -v

# Run all domain tests
pytest tests/domain_tests/ -v

# Run with coverage
pytest tests/domain_tests/ --cov=organs --cov-report=html
```

## Additional Resources

- [Testing Guide](./60-testing-guide.md) - General testing patterns
- [Security Implementation Guide](./70-security-implementation-guide.md) - D-Immunity security tests
- [Performance Guide](./61-performance-guide.md) - Performance testing
