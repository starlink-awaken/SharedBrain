# Performance Benchmark Guide

## Overview

This guide covers setting up and running performance benchmarks for SharedBrain B-OS to track performance regressions and validate SLO compliance.

## Benchmark Goals

| Goal | Description | Target |
|-------|-------------|--------|
| **Latency Tracking** | Monitor query, agent execution, and memory operation latencies | Detect +20% regression |
| **Throughput Validation** | Verify system can handle concurrent load | 100 concurrent agents |
| **Resource Profiling** | Track CPU, memory, and I/O usage | < 2GB memory baseline |

## Benchmark Tools

### pytest-benchmark Setup

```bash
# Install dependencies
pip install pytest-benchmark pytest-asyncio pytest-cov

# Run specific benchmarks
pytest tests/benchmarks/ --benchmark-only
```

### Locust Load Testing

```bash
# Install Locust
pip install locust

# Run load test
locust -f tests/load/locustfile.py --host http://localhost:7420 --users 100 --spawn-rate 10
```

### cProfile Integration

```python
import cProfile
import pstats
from io import StringIO

def profile_memory_query():
    """Profile a memory query operation."""
    pr = cProfile.Profile()
    pr.enable()

    # Run operation to profile
    from organs.D_Memory.organs.fact_graph import FactGraph
    graph = FactGraph(":memory:")
    results = graph.query(sub="test")

    pr.disable()

    # Print statistics
    ps = pstats.Stats(pr)
    ps.sort_stats('cumtime')
    ps.print_stats(20)
```

## Benchmark Categories

### 1. Memory Operations

```python
import pytest
import pytest_benchmark

@pytest.mark.asyncio
async def benchmark_fact_query(benchmark):
    """Benchmark fact query performance."""
    from organs.D_Memory.organs.fact_graph import FactGraph
    graph = FactGraph(":memory:")

    @benchmark
    async def query():
        return await graph.query(sub="benchmark_test")

    # Benchmark runs automatically with multiple iterations
```

### 2. Agent Task Execution

```python
@pytest.mark.asyncio
async def benchmark_agent_execution(benchmark):
    """Benchmark agent task execution."""
    from organs.D_Execution.organs.engine.cognitive_gateway import CognitiveGateway
    gateway = CognitiveGateway(":execution:")

    @benchmark
    async def execute():
        return await gateway.execute_task("test_task", {"param": "value"})

    # Track execution time across multiple runs
```

### 3. API Response Time

```python
import requests
import pytest_benchmark

def benchmark_api_call(benchmark):
    """Benchmark API endpoint response time."""
    @benchmark
    def call():
        return requests.get("http://localhost:7420/rpc/health")
```

## Regression Detection

### Baseline Tracking

Store baseline metrics in `organs/D-Monitoring/data/baselines.json`:

```json
{
  "fact_query_p50": 5.2,
  "fact_query_p95": 8.1,
  "agent_execution_p50": 1200,
  "agent_execution_p95": 3500,
  "api_response_p50": 25,
  "api_response_p95": 85
}
```

### Regression Thresholds

| Metric | Warning Threshold | Critical Threshold | Action |
|--------|------------------|------------------|--------|
| Query Latency (p95) | +10% | +20% | Alert + investigation |
| Agent Execution (p95) | +15% | +30% | Alert + investigation |
| Error Rate | > 1% | > 5% | Alert + investigation |

### Automated Regression Checks

```python
def check_regression(new_metrics: dict, baseline_file: str) -> dict:
    """Check if new metrics exceed regression thresholds."""
    import json

    with open(baseline_file) as f:
        baseline = json.load(f)

    regression_alerts = []

    for metric, threshold in {
        "fact_query_p95": 1.20,
        "agent_execution_p95": 1.30,
    }.items():
        new_value = new_metrics.get(metric)
        baseline_value = baseline.get(metric)

        if new_value and baseline_value:
            ratio = new_value / baseline_value
            if ratio > threshold:
                regression_alerts.append({
                    "metric": metric,
                    "baseline": baseline_value,
                    "current": new_value,
                    "ratio": f"{ratio:.2f}x"
                })

    return {
        "has_regression": len(regression_alerts) > 0,
        "alerts": regression_alerts
    }
```

## Locust Scenarios

### Scenario 1: Concurrent Memory Operations

```python
from locust import HttpUser, task, between

class MemoryUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def query_facts(self):
        self.client.get("/rpc/execute", json={
            "task_id": "memory_query",
            "params": {"sub": "test"}
        })

    @task(1)
    def add_fact(self):
        self.client.post("/rpc/execute", json={
            "task_id": "memory_add",
            "params": {"sub": "test", "pred": "has", "obj": "value"}
        })
```

### Scenario 2: Agent Spawning Load

```python
class AgentUser(HttpUser):
    wait_time = between(2, 5)

    @task
    def spawn_agent(self):
        self.client.post("/rpc/execute", json={
            "task_id": "agent_spawn",
            "params": {"domain": "D-Execution"}
        })
```

## Benchmark Execution

### Pre-Benchmark Checklist

- [ ] Clear caches: `rm -rf .cache/`
- [ ] Restart services: `bos daemon restart`
- [ ] Verify no background jobs: `bos jobs list`
- [ ] Set environment for benchmarks: `export BENCHMARK_MODE=1`

### Running Benchmarks

```bash
# Run all benchmarks
pytest tests/benchmarks/ --benchmark-only --benchmark-autosave

# Run specific benchmark file
pytest tests/benchmarks/test_memory_benchmark.py --benchmark-only

# Compare against baseline
pytest tests/benchmarks/ --benchmark-compare-file baseline.json
```

## Results Analysis

### Benchmark Report Format

```json
{
  "timestamp": "2026-03-16T15:00:00Z",
  "test_duration_seconds": 300,
  "iterations": 1000,
  "results": {
    "fact_query_ms": {
      "mean": 5.2,
      "median": 4.8,
      "p95": 8.1,
      "p99": 12.3,
      "stddev": 1.2
    },
    "agent_execution_ms": {
      "mean": 1200,
      "median": 1150,
      "p95": 3500,
      "p99": 4200,
      "stddev": 450
    }
  },
  "regression_detected": false,
  "recommendations": []
}
```

### CI Integration

```yaml
# .github/workflows/benchmark.yml
name: Performance Benchmarks

on:
  push:
    branches: [main]
  schedule:
    - cron: '0 0 * * *'  # Daily

jobs:
  benchmark:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r requirements-benchmark.txt
      - run: pytest tests/benchmarks/ --benchmark-only --benchmark-json=benchmark.json
      - uses: benchmark-action/github-action-benchmark@v1
        with:
          tool: 'pytest.benchmark'
          output-file-path: benchmark.json
          external-data-json-path: ./benchmark-data.json
```

## Additional Resources

- [Performance Guide](./61-performance-guide.md) - General performance optimization
- [SLO Baseline](../../40-operations/46-slo-baseline.md) - Service level objectives
- [Testing Guide](./60-testing-guide.md) - Testing patterns
