# Performance Guide

## Overview

This guide covers performance optimization, benchmarking, and monitoring for SharedBrain B-OS.

## Performance Baselines

### Current Metrics (from SLO Baseline)

| Metric | Baseline | Target |
|--------|----------|--------|
| **Query Latency** | < 50ms (p95) | < 100ms (p95) |
| **Agent Task Execution** | < 5s (p95) | < 10s (p95) |
| **Memory Operations** | < 10ms (p95) | < 20ms (p95) |
| **API Response Time** | < 100ms (p95) | < 200ms (p95) |

### Historical Performance Data

Performance metrics are tracked in `organs/D-Monitoring/organs/metrics_collector.py` and visualized via `bos dashboard`.

## Performance Testing Tools

### Locust/pytest-benchmark Setup

```bash
# Install tools
pip install locust pytest-benchmark

# Run benchmark on memory operations
pytest-benchmark tests/unit/organs/D-Memory/benchmarks/test_fact_graph.py --benchmark-only
```

### Profiling Tools

#### Python Profiling (cProfile)

```python
import cProfile
import pstats
from io import StringIO

def profile_query():
    """Profile a database query."""
    pr = cProfile.Profile()
    pr.enable()

    # Run operation to profile
    from organs.D_Memory.organs.fact_graph import FactGraph
    graph = FactGraph(":memory:")
    results = graph.query(sub="test")

    pr.disable()

    # Print statistics
    ps = pstats.Stats(pr)
    ps.print_stats()

if __name__ == "__main__":
    profile_query()
```

#### py-spy Profiling

```python
import py_spy

# Profile a function
@py_spy.profile
def my_function():
    return sum(range(10000))

if __name__ == "__main__":
    my_function()

# Analyze results
py-spy stat
```

## Performance Optimization

### Common Bottlenecks

| Bottleneck | Symptoms | Solutions |
|-----------|---------|----------|
| **Database Lock Contention** | High latency under concurrent load | Use connection pooling, minimize transaction duration |
| **Memory Bloat** | Increasing memory usage over time | Implement fact archival, limit retention |
| **Synchronous I/O** | Blocking operations in async contexts | Use async/await consistently |
| **Inefficient Queries** | Full table scans | Add indexes, use specific predicates |

### Database Optimization

```sql
-- Add indexes for common queries
CREATE INDEX idx_fact_sub_pred_obj ON fact_triples(sub, pred, obj);
CREATE INDEX idx_fact_lamport ON fact_triples(lamport_clock);

-- Use parameterized queries
PREPARE stmt FROM fact_triples WHERE sub = ? AND pred = ?;

-- Use EXISTS for existence checks
SELECT 1 FROM fact_triples WHERE EXISTS (
    SELECT 1 FROM fact_triples WHERE sub = ? AND pred = ?
);
```

### Async/Await Best Practices

```python
# Always use async/await for I/O
async def query_with_await():
    # Correct: await all async operations
    results = await db.execute(query)
    processed = await process_results(results)

# Don't block the event loop
async def query_without_blocking():
    # Wrong: this blocks the event loop
    results = db.execute(query)  # blocking!
    return await process_results(results)  # can't await sync function
```

### Memory Management

```python
from organs.D_Memory.organs.fact_graph import FactGraph

# Use fact archival to limit memory
graph = FactGraph(":memory:")

# Archive old facts (keeps only recent 1000)
graph.archive_facts(older_than_days=30)

# Query with limit for large result sets
results = graph.query(sub="test", limit=100)
```

## Load Testing Scenarios

### Concurrent Agent Execution

```python
import pytest
import asyncio

@pytest.mark.asyncio
async def test_concurrent_agents():
    """Test system behavior under concurrent agent load."""
    tasks = [
        execute_agent("agent-1"),
        execute_agent("agent-2"),
        execute_agent("agent-3"),
    ]

    results = await asyncio.gather(*tasks, return_exceptions=True)

    # All should succeed
    for result in results:
        assert result["success"] is True
```

### High-Throughput Memory Operations

```python
@pytest.mark.asyncio
async def test_bulk_facts():
    """Test bulk fact insertion performance."""
    graph = FactGraph(":memory:")

    # Insert 1000 facts in bulk
    facts = [(f"subject_{i}", "pred", f"obj_{i}") for i in range(1000)]
    result = graph.add_facts(facts)

    assert result["inserted_count"] == 1000
```

### MCP Server Stress Testing

```bash
# Using locust for MCP server load testing
# Create locustfile.py in project root

from locust import HttpUser, task, between

class MCPUser(HttpUser):
    @task
    def call_tool(self):
        self.client.post("/tools/call", json={"name": "test", "arguments": "{}"})

if __name__ == "__main__":
    # Simulate 100 concurrent users
    import subprocess
    subprocess.run(["locust", "-f", "locustfile.py", "--users", "100", "--spawn-rate", "10"])
```

## Performance Monitoring

### OpenTelemetry Integration

Metrics are collected via `organs/D-Monitoring/organs/metrics_collector.py`:

```python
from organs.D_Monitoring.organs.metrics_collector import MetricsCollector

collector = MetricsCollector(":monitoring:")

# Record custom metrics
collector.record_metric("query_latency_ms", 42.5)
collector.record_metric("agent_execution_time_ms", 4500)
```

### Prometheus Metrics

Key metrics exposed:
- `sharedbrain_query_latency_seconds` - Histogram
- `sharedbrain_agent_execution_duration_seconds` - Summary
- `sharedbrain_memory_operation_count` - Counter

### Alert Thresholds

Alerts are triggered via `organs/D-Monitoring/organs/alert_router.py`:

| Metric | Warning Threshold | Critical Threshold |
|--------|------------------|------------------|
| Query Latency | > 100ms | > 500ms |
| Error Rate | > 1% | > 5% |
| Memory Usage | > 2GB | > 4GB |

## Additional Resources

- [OpenTelemetry Documentation](https://opentelemetry.io/docs/)
- [Prometheus Documentation](https://prometheus.io/docs/)
- [SLO Calculator Guide](../../40-operations/46-slo-baseline.md)
