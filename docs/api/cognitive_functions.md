# Cognitive Functions API

**SharedBrain B-OS** | **Tracks**: TRK-013 through TRK-017 | **Version**: 1.0.0

Complete API reference for the cognitive functions that enable SharedBrain B-OS to evolve from reactive automation to proactive intelligence.

---

## Overview

The cognitive functions form an interconnected intelligence system across five domains:

| Track | Domain | Capability | Integration Point |
|-------|--------|------------|-------------------|
| **TRK-013** | D-Execution | Reputation-weighted agent selection | AgentMatcher ↔ ReputationLedger |
| **TRK-014** | D-Economy | Circuit breaker protection | ReputationLedger self-governance |
| **TRK-015** | D-Memory | Edge caching optimization | FactGraph query layer |
| **TRK-016** | D-Genesis | Boredom-triggered exploration | EgoEngine autonomous mode |
| **TRK-017** | D-Genesis | Dopamine motivation reinforcement | EgoEngine adaptive thresholds |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Cognitive Functions Layer                 │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    │
│  │ D-Execution │◄───┤ D-Economy   │    │ D-Memory    │    │
│  │ AgentMatcher│    │ Reputation  │    │ FactGraph   │    │
│  │ (TRK-013)   │    │ Ledger      │    │ Cache       │    │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘    │
│         │                  │                   │            │
│         │ reputation       │ circuit           │ cached     │
│         │ query           │ state             │ results    │
│         ▼                  ▼                   ▼            │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              D-Genesis (EgoEngine)                   │  │
│  │    TRK-016: Boredom Threshold    TRK-017: Dopamine   │  │
│  │    TRK-016: Exploration Tasks    TRK-017: Motivation │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## API Quick Reference

### TRK-013: Reputation-Weighted Matching

**Module**: `organs.D-Execution.organs.symphony.agent_matcher.py`

```python
from organs.D_Execution.organs.symphony.agent_matcher import AgentMatcher

matcher = AgentMatcher()
matcher.set_reputation_source(reputation_ledger)

# Reputation contributes 15% to final score
candidates = matcher.match_candidates(requirements)
```

**Key Parameters**:
- `reputation_weight`: `0.15` (15% influence in scoring)
- Scoring breakdown: capability (45%), performance (20%), load (15%), specialization (10%), reputation (15%)

---

### TRK-014: Circuit Breaker

**Module**: `organs.D-Economy.organs.reputation_ledger.py`

```python
from organs.D_Economy.organs.reputation_ledger import ReputationLedger

ledger = ReputationLedger()

# Check if node is excluded
if ledger.is_node_circuit_open(node_id):
    print("Node is isolated")

# Manual reset
ledger.reset_circuit(node_id)

# Anomaly detection
anomalies = ledger.detect_anomalies()
```

**Key Thresholds**:
- `REPUTATION_CIRCUIT_THRESHOLD`: `0.3` (auto-isolation below this score)
- `CIRCUIT_BREAK_DURATION`: `3600` seconds (1 hour cooldown)

---

### TRK-015: Edge Caching

**Module**: `organs.D-Memory.organs.fact_graph.py`

```python
from organs.D_Memory.organs.fact_graph import FactGraph

fg = FactGraph()

# Query with automatic caching
results = fg.query(sub="entity:1", pred="name", obj=None)

# Cache statistics
hit_rate = fg._cache_hits / (fg._cache_hits + fg._cache_misses)
print(f"Cache hit rate: {hit_rate:.2%}")
```

**Cache Configuration**:
- TTL: `300` seconds (5 minutes)
- Capacity: `500` entries
- Invalidations: Pattern-based on writes, vector clock updates

---

### TRK-016: Boredom Threshold

**Module**: `organs.D-Genesis.organs.ego_engine.py`

```python
from organs.D_Genesis.organs.ego_engine import EgoEngine

ego = EgoEngine()

# Check boredom state
state = ego._sense_state()
if state.get("is_bored", False):
    print("Triggering autonomous exploration")

# Adjust threshold
ego._boredom_threshold = 7200.0  # 2 hours instead of 1

# View exploration history
for exploration in ego.exploration_history[-10:]:
    print(f"{exploration['direction']}: {exploration.get('result')}")
```

**Boredom Configuration**:
- `BOREDOM_THRESHOLD_SECONDS`: `3600.0` (1 hour default)
- History limit: `20` entries
- Avoid repeats: Last 3 directions excluded

---

### TRK-017: Dopamine Mechanism

**Module**: `organs.D-Genesis.organs.ego_engine.py`

```python
from organs.D_Genesis.organs.ego_engine import EgoEngine

ego = EgoEngine()

# Check dopamine state
if ego._dopamine_active_until > time.time():
    print("Dopamine active - reduced cooldown")

# Consecutive success tracking
if ego._consecutive_successes >= 5:
    print("Maximum consecutive successes reached")

# Manually trigger dopamine
ego._trigger_dopamine(duration=300)
```

**Dopamine Configuration**:
- Duration: `300` seconds (5 minutes)
- Max consecutive: `5` successes
- Effect: `cooldown_s` reduced from 60s to 30s

---

## Cross-Domain Integration Examples

### Example 1: Intelligent Task Routing

Combine reputation weighting (TRK-013) with circuit breaker protection (TRK-014):

```python
from organs.D_Execution.organs.symphony.agent_matcher import AgentMatcher
from organs.D_Economy.organs.reputation_ledger import ReputationLedger

ledger = ReputationLedger()
matcher = AgentMatcher()
matcher.set_reputation_source(ledger)

def assign_task(task):
    # Get candidates (circuit breaker automatically excludes low-reputation nodes)
    candidates = matcher.match_candidates(task.requirements)

    if not candidates:
        raise Exception("No available nodes (all circuited or low reputation)")

    # Select best candidate
    selected = candidates[0]

    # Execute and record result
    result = execute_on_node(task, selected['node_id'])
    ledger.record_task_result(
        selected['node_id'],
        success=result.success,
        quality=result.quality
    )

    return result
```

### Example 2: Optimized Knowledge Retrieval

Leverage edge caching (TRK-015) for fast queries:

```python
from organs.D_Memory.organs.fact_graph import FactGraph

fg = FactGraph()

def get_entity_attributes(entity_id: str) -> Dict:
    # First query (cache miss) - slower
    facts = fg.query(sub=entity_id, pred="type")

    # Subsequent queries (cache hit) - ~30% faster
    for _ in range(10):
        facts = fg.query(sub=entity_id, pred="type")

    return {fact['obj']: fact['pred'] for fact in facts}

# Monitor cache effectiveness
hit_rate = fg._cache_hits / (fg._cache_hits + fg._cache_misses)
if hit_rate < 0.70:
    print("WARNING: Cache hit rate below 70%")
```

### Example 3: Autonomous Learning Loop

Combine boredom detection (TRK-016) with dopamine reinforcement (TRK-017):

```python
from organs.D_Genesis.organs.ego_engine import EgoEngine
import time

ego = EgoEngine()

def autonomous_learning_cycle():
    while True:
        # Check system state
        state = ego._sense_state()

        # Boredom-triggered exploration
        if state.get("is_bored", False):
            print("Boredom threshold reached - initiating exploration")
            direction = ego._select_exploration_direction()
            result = ego._execute_exploration(direction)

            # Dopamine reinforcement on success
            if result.success:
                ego._trigger_dopamine(duration=300)
                print(f"Exploration successful! Dopamine active for 5 minutes")

            # Record in history
            ego.exploration_history.append({
                'direction': direction,
                'result': result.status,
                'timestamp': time.time()
            })

        time.sleep(60)  # Check every minute
```

---

## Performance Benchmarks

### Target Metrics (TRK-015)

| Metric | Baseline | With Cache | Improvement |
|--------|----------|------------|-------------|
| Mean Query Latency | 1.24 ms | 0.87 ms | **30%** ✅ |
| P95 Query Latency | 1.27 ms | 0.92 ms | 28% |
| P99 Query Latency | 1.29 ms | 0.95 ms | 26% |
| Cache Hit Rate | N/A | 98.5% | — |

### Circuit Breaker Effectiveness (TRK-014)

| Metric | Value |
|--------|-------|
| Auto-isolation threshold | Reputation < 0.3 |
| Recovery duration | 3600 seconds |
| False positive rate | < 5% |
| MTTR (Mean Time To Recovery) | ~3600s (auto) or manual |

### Exploration Frequency (TRK-016/017)

| Metric | Value |
|--------|-------|
| Default boredom threshold | 3600 seconds |
| Post-dopamine cooldown | 30 seconds (vs 60s baseline) |
| Max consecutive successes | 5 |
| Exploration success rate target | ≥ 60% |

---

## Monitoring and Observability

### Prometheus Metrics

All cognitive functions emit metrics to `Prometheus`:

```python
# Reputation System (TRK-014)
reputation_node_score{node_id}          # Gauge: 0.0-1.0
circuit_breaker_state{node_id, state}    # Gauge: 0 or 1
reputation_anomaly_count                  # Gauge

# Edge Caching (TRK-015)
factgraph_cache_hit_rate                 # Gauge: 0.0-1.0
factgraph_cache_size                      # Gauge: entry count
factgraph_query_duration_seconds          # Histogram

# Ego Engine (TRK-016/017)
ego_boredom_state                         # Gauge: 0 or 1
ego_exploration_total{motivation_type}    # Counter
ego_dopamine_active                       # Gauge: 0 or 1
ego_consecutive_success_count             # Gauge

# Agent Matching (TRK-013)
agent_match_reputation_weight             # Gauge: 0.15
agent_matcher_excluded_total              # Counter
agent_match_duration_seconds              # Histogram
```

### Grafana Dashboard

Import `monitoring/grafana/dashboards/cognitive-functions.json` for visualization:

- Reputation Distribution (pie chart)
- Active Circuit Breakers (table)
- Cache Hit Rate (time series)
- Exploration Tasks by Type (bar gauge)
- Dopamine Events Timeline (time series)
- Task Success Rate (stat panel)

---

## Common Use Cases

### Use Case 1: Gradual Rollout with Circuit Breakers

```python
def rollout_with_circuit_breakers(new_feature, initial_percentage=0.1):
    ledger = ReputationLedger()

    # Start with 10% of nodes
    active_nodes = select_nodes_for_rollout(percentage=initial_percentage)

    for node in active_nodes:
        if ledger.is_node_circuit_open(node['node_id']):
            print(f"Skipping {node} - circuit breaker open")
            continue

        # Deploy and monitor
        deploy_to_node(node, new_feature)
        monitor_performance(node, new_feature)
```

### Use Case 2: Cache Warmup for Critical Queries

```python
def warmup_cache_for_critical_queries():
    fg = FactGraph()

    # Identify critical query patterns
    critical_patterns = [
        ("entity:*", "type", None),
        ("entity:*", "name", None),
        ("*", "connected_to", "*"),
    ]

    # Execute queries to populate cache
    for sub, pred, obj in critical_patterns:
        fg.query(sub=sub, pred=pred, obj=obj)

    print(f"Cache warmed: {fg._cache_misses} entries loaded")
```

### Use Case 3: Adaptive Exploration Strategy

```python
def adaptive_exploration():
    ego = EgoEngine()

    # Get recent performance
    recent_results = ego.exploration_history[-10:]
    success_rate = sum(1 for r in recent_results if r.get('success')) / len(recent_results)

    # Adjust strategy based on performance
    if success_rate < 0.5:
        # Lower risk tolerance on poor performance
        ego._risk_tolerance = 0.1
        print("Reducing risk tolerance due to low success rate")
    elif success_rate > 0.8:
        # Increase exploration on good performance
        ego._risk_tolerance = 0.5
        print("Increasing exploration scope")
```

---

## Error Handling Best Practices

### 1. Circuit Breaker Errors

```python
try:
    result = execute_on_node(task, node_id)
except NodeCircuitedError:
    # Node is excluded - skip and try next
    logger.warning(f"Node {node_id} circuit breaker open")
    try_next_candidate(task)
```

### 2. Cache Miss Handling

```python
result = fg.query(sub, pred, obj)
if not result and fg._cache_misses > fg._cache_hits * 10:
    # High miss rate - consider cache warming
    logger.warning("Cache miss rate elevated, consider warmup")
```

### 3. Exploration Failures

```python
exploration = ego._execute_exploration(direction)
if not exploration.success and ego._consecutive_failures > 3:
    # Multiple failures - reduce exploration frequency
    ego._boredom_threshold *= 2
    logger.info("Reducing exploration due to repeated failures")
```

---

## See Also

- [Reputation System API](reputation_system.md) - Detailed ReputationLedger reference
- [Operations Manual](../operations/cognitive_functions_ops.md) - Operational procedures
- [Architecture Documentation](../ARCHITECTURE.md) - System design overview
- [Prometheus Alert Rules](../monitoring/prometheus/alerts/cognitive-functions.yml) - Monitoring setup
