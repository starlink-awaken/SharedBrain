---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Performance Optimization Guide

Tips and best practices for optimizing SharedBrain B-OS performance.

## Overview

B-OS is designed for high performance, but optimal configuration depends on your workload. This guide covers:

- System tuning
- Memory optimization
- Database optimization
- Network optimization
- Monitoring and profiling

## System Tuning

### CPU Optimization

#### 1. Worker Pool Sizing

```yaml
# config/execution.yaml
execution:
  worker_pool:
    min_workers: 4      # Base capacity
    max_workers: 32     # Peak capacity
    scaling_threshold: 0.75  # Scale at 75% utilization
```

**Rule of thumb:**
- min_workers = number of CPU cores
- max_workers = 4 × number of CPU cores

#### 2. Async Concurrency

```python
# Use appropriate concurrency limits
import asyncio

# Good - limited concurrency
semaphore = asyncio.Semaphore(100)

async def bounded_operation():
    async with semaphore:
        await do_work()
```

### Memory Optimization

#### 1. Cache Configuration

```yaml
# config/memory.yaml
memory:
  cache:
    enabled: true
    ttl: 3600           # 1 hour default
    max_size: 10000     # Max cached items
    eviction_policy: lru  # LRU eviction
```

#### 2. Streaming Large Data

```python
# Good - streaming
async def process_large_file():
    async for chunk in stream_file():
        await process_chunk(chunk)

# Bad - loading all into memory
async def process_large_file_bad():
    data = await load_entire_file()  # Don't do this
    await process(data)
```

#### 3. Memory Monitoring

```bash
# Monitor memory usage
./bin/bos metrics | grep memory

# Check for memory leaks
./bin/bos profile memory --duration 60
```

## Database Optimization

### SQLite (Development)

```yaml
# config/database.yaml
database:
  sqlite:
    pragmas:
      journal_mode: wal      # Write-ahead logging
      synchronous: normal     # Balance safety/speed
      cache_size: -64000      # 64MB cache
      temp_store: memory
```

### PostgreSQL (Production)

```yaml
# config/database.yaml
database:
  postgresql:
    pool:
      min_size: 5
      max_size: 20
      max_overflow: 10
    
    # Connection options
    connect_args:
      connect_timeout: 10
      command_timeout: 60
```

**PostgreSQL Tuning:**
```sql
-- Increase shared buffers (25% of RAM)
ALTER SYSTEM SET shared_buffers = '2GB';

-- Increase work memory
ALTER SYSTEM SET work_mem = '256MB';

-- Enable parallel queries
ALTER SYSTEM SET max_parallel_workers_per_gather = 4;
```

### Query Optimization

```python
# Good - use indexes
result = await state.retrieve("user:123")  # Indexed

# Good - batch operations
await state.store_batch([
    ("key1", value1),
    ("key2", value2),
])

# Bad - N+1 queries
for key in keys:  # Don't do this
    await state.retrieve(key)
```

## Network Optimization

### Connection Pooling

```python
# HTTP client with connection pooling
import httpx

async with httpx.AsyncClient(
    limits=httpx.Limits(
        max_connections=100,
        max_keepalive_connections=20
    )
) as client:
    # Use client for multiple requests
    pass
```

### BOS-URI Optimization

```python
# Good - batch URI calls
calls = [
    ("bos://D-Memory/store", {"key": k, "value": v})
    for k, v in items.items()
]
results = await asyncio.gather(*[
    self.call_uri(uri, params) for uri, params in calls
])

# Bad - sequential calls
for k, v in items.items():  # Don't do this
    await self.call_uri("bos://D-Memory/store", {...})
```

## Profiling and Monitoring

### Performance Profiling

```bash
# CPU profiling
./bin/bos profile cpu --duration 60 --output profile.json

# Memory profiling
./bin/bos profile memory --duration 60

# Trace slow operations
./bin/bos trace --threshold 1000  # Trace ops > 1000ms
```

### Key Metrics to Monitor

| Metric | Target | Action if High |
|--------|--------|----------------|
| CPU Usage | < 70% | Scale workers |
| Memory Usage | < 80% | Optimize cache |
| DB Connections | < 80% pool | Increase pool |
| API Latency (p99) | < 100ms | Optimize queries |
| Task Queue Depth | < 1000 | Scale workers |

### Custom Metrics

```python
from nucleus.Z_Microkernel.facades.metrics_facade import MetricsFacade

metrics = MetricsFacade()

# Record custom metric
await metrics.record(
    name="my_operation_duration",
    value=duration_ms,
    tags={"operation": "process_data"}
)

# Create histogram
await metrics.histogram(
    name="request_size_bytes",
    value=len(data)
)
```

## Caching Strategies

### 1. Multi-Level Caching

```
L1: In-memory (fastest, smallest)
L2: Redis (fast, distributed)
L3: Database (persistent)
```

```python
async def get_with_cache(key: str):
    # Try L1
    if key in local_cache:
        return local_cache[key]
    
    # Try L2
    value = await redis.get(key)
    if value:
        local_cache[key] = value
        return value
    
    # Fetch from L3
    value = await db.fetch(key)
    
    # Populate caches
    await redis.set(key, value, ttl=3600)
    local_cache[key] = value
    
    return value
```

### 2. Cache Invalidation

```python
# Time-based invalidation
await cache.set(key, value, ttl=300)  # 5 minutes

# Event-based invalidation
async def on_data_update(event):
    await cache.delete(f"user:{event.user_id}")
    await cache.delete(f"user:{event.user_id}:profile")
```

## Load Testing

### Using locust

```python
# locustfile.py
from locust import HttpUser, task, between

class BOSUser(HttpUser):
    wait_time = between(1, 5)
    
    @task(3)
    def get_status(self):
        self.client.get("/api/v1/status")
    
    @task(1)
    def submit_task(self):
        self.client.post("/api/v1/tasks", json={
            "type": "analysis",
            "payload": {}
        })
```

Run:
```bash
locust -f locustfile.py --host http://localhost:7420
```

## Benchmarking

### Built-in Benchmarks

```bash
# Run all benchmarks
./bin/bos benchmark run

# Specific component
./bin/bos benchmark --target memory
./bin/bos benchmark --target api

# Custom benchmark
./bin/bos benchmark --script my_benchmark.py
```

### Interpreting Results

```
Benchmark Results:
┌─────────────────┬─────────┬─────────┬─────────┐
│ Operation       │ P50     │ P95     │ P99     │
├─────────────────┼─────────┼─────────┼─────────┤
│ Memory Store    │ 2.1ms   │ 5.3ms   │ 12ms    │
│ Memory Retrieve │ 1.8ms   │ 4.2ms   │ 8ms     │
│ Task Submit     │ 15ms    │ 45ms    │ 120ms   │
└─────────────────┴─────────┴─────────┴─────────┘
```

## Common Bottlenecks

### 1. Database Connection Pool Exhaustion

**Symptoms:** High latency, connection errors

**Solution:**
```yaml
database:
  pool:
    max_size: 50        # Increase
    max_overflow: 20    # Add overflow
```

### 2. Memory Leaks

**Symptoms:** Memory grows over time

**Solution:**
- Use context managers
- Clear caches periodically
- Profile with `tracemalloc`

### 3. Synchronous Blocking

**Symptoms:** Async operations hanging

**Solution:**
```python
# Bad - blocks event loop
result = blocking_operation()

# Good - run in thread pool
result = await asyncio.to_thread(blocking_operation)
```

## Optimization Checklist

Before production:

- [ ] Database connection pool sized correctly
- [ ] Cache TTL configured appropriately
- [ ] Worker pool sized for workload
- [ ] Monitoring enabled
- [ ] Alerts configured
- [ ] Load tested
- [ ] Profiled for hotspots
- [ ] Memory limits set

---

*For more details, see [Monitoring Guide](../03-operations/monitoring.md)*
