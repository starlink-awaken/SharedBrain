# Cognitive Functions Operations Manual

## Overview

This manual provides operational guidance for the cognitive functions systems (TRK-013 through TRK-017) in SharedBrain B-OS. These systems enable the platform to evolve from reactive automation to proactive intelligence through:

- **TRK-013**: Reputation-weighted agent selection (Hive Reputation Integration)
- **TRK-014**: Circuit breaker protection with auto-isolation
- **TRK-015**: Edge caching for query optimization
- **TRK-016**: Boredom threshold for autonomous exploration
- **TRK-017**: Dopamine mechanism for motivation reinforcement

---

## Circuit Breaker Management

### Check Circuit Status

```python
from organs.D_Economy.organs.reputation_ledger import ReputationLedger

ledger = ReputationLedger()
# Check all nodes
nodes = ledger.list_all_nodes()
for node in nodes:
    if ledger.is_node_circuit_open(node['node_id']):
        print(f"CIRCUIT OPEN: {node['node_id']} (since {node['circuit_opened_at']})")
```

### Manual Circuit Reset

```python
# Reset a specific node's circuit
ledger.reset_circuit(node_id="problematic-node")
print(f"Circuit reset for {node_id}")

# Force reset (bypassing time check)
ledger._update_circuit_state(node_id, circuit_open=False)
```

### Troubleshooting Flow

1. **Identify tripped circuits**: Check logs for "[TRK-014] 熔断器排除" messages
2. **Review reputation history**: Query node's reputation trend
3. **Determine cause**: Network issue vs. genuine performance problem
4. **Decide action**:
   - Temporary network → Wait for auto-recovery (3600s)
   - Performance issue → Keep circuit open until fixed
5. **Document incident**: Log circuit trip reason and resolution

---

## Reputation System Operations

### Query Reputation Scores

```python
# Single node
rep = ledger.get_reputation("node-id")
print(f"Reputation: {rep}")

# Top performers
top_nodes = ledger.list_top_nodes(limit=10)
for node in top_nodes:
    print(f"{node['node_id']}: {node['reputation']}")

# All nodes sorted by reputation
all_nodes = ledger.list_all_nodes(sort_by='reputation')
```

### Anomaly Detection

Reputation scores outside Q1-1.5×IQR or Q3+1.5×IQR are flagged as anomalies:

```python
from organs.D_Economy.organs.reputation_ledger import ReputationLedger

ledger = ReputationLedger()
anomalies = ledger.detect_anomalies()
for anomaly in anomalies:
    print(f"ANOMALY: {anomaly['node_id']} (score: {anomaly['score']})")
    print(f"  Reason: {anomaly['reason']}")
```

---

## Cache Performance Monitoring

### Monitor Cache Hit Rate

```python
from organs.D_Memory.organs.fact_graph import FactGraph

fg = FactGraph()
hit_rate = fg._cache_hits / (fg._cache_hits + fg._cache_misses)
print(f"Cache Hit Rate: {hit_rate:.2%}")

# Alert threshold
if hit_rate < 0.70:
    print("WARNING: Cache hit rate below 70%")
```

### Cache Invalidation Strategies

**Pattern-based invalidation** (automatic on writes):
- `add_fact(sub, pred, obj)` → Invalidates `{sub}:{pred}:*`
- `add_facts([...])` → Invalidates each fact pattern
- Vector clock update → Invalidates `fact:*`

**Manual flush** (when needed):
```python
fg._edge_cache.invalidate_pattern("*")  # Flush all
```

---

## Exploration Task Tracking

### View Exploration History

```python
from organs.D_Genesis.organs.ego_engine import EgoEngine

ego = EgoEngine()
history = ego.exploration_history
for i, exploration in enumerate(history[-10:]):
    print(f"{i+1}. {exploration['direction']} (result: {exploration.get('result', 'N/A')})")
```

### Adjust Boredom Threshold

The default threshold is 3600 seconds (1 hour). To adjust:

```python
# In ego_engine.py
class EgoEngine:
    BOREDOM_THRESHOLD_SECONDS: float = 3600.0  # Modify this value

# Or at runtime
ego._boredom_threshold = 7200.0  # 2 hours
```

**Recommendation**:
- Production: 3600s (1 hour) - balances autonomy and resource usage
- Development: 7200s (2 hours) - reduces exploration during active coding
- Testing: 60s - for rapid exploration testing

---

## Prometheus Alerts

### Alert Rules

```yaml
# prometheus/alerts/cognitive-functions.yml
groups:
  - name: cognitive_functions
    rules:
      - alert: LowCacheHitRate
        expr: factgraph_cache_hit_rate < 0.7
        for: 5m
        annotations:
          summary: "Cache hit rate below 70%"
          description: "Current hit rate: {{ $value }}"

      - alert: CircuitBreakerTripped
        expr: circuit_breaker_state{state="open"} == 1
        annotations:
          summary: "Circuit breaker opened for {{ labels.node_id }}"
          description: "Reputation dropped below 0.3 threshold"

      - alert: ExplorationTaskFailed
        expr: rate(ego_exploration_failed_total[5m]) > 0.5
        annotations:
          summary: "High exploration task failure rate"
```

---

## Emergency Procedures

### All Nodes Circuited

If all nodes are circuited:
1. Check network connectivity
2. Verify ReputationLedger database accessibility
3. Manually reset critical nodes
4. Investigate common cause (e.g., database lock)

### Cache Stale Data

If stale data suspected:
1. Flush cache: `fg._edge_cache.invalidate_pattern("*")`
2. Run full re-sync: `fg.apply_sync()`
3. Verify vector clock consistency

### Runaway Exploration

If EgoEngine generates too many tasks:
1. Check `exploration_history` length (should be ≤20)
2. Verify boredom threshold not set too low
3. Review dopamine state: check `_dopamine_active_until`
4. If needed, temporarily deactivate: `ego.is_active = False`

---

## Maintenance Schedule

| Frequency | Task | Command |
|-----------|------|---------|
| Daily | Review circuit trips | Check logs for "[TRK-014]" |
| Daily | Monitor cache hit rate | Prometheus dashboard |
| Weekly | Review exploration history | `ego.exploration_history` |
| Weekly | Anomaly detection scan | `ledger.detect_anomalies()` |
| Monthly | Reputation trend analysis | Export and analyze reputation data |
| Monthly | Threshold tuning review | Adjust based on performance data |

---

**Version**: 1.0.0
**Updated**: 2026-03-18
**Maintainer**: SharedBrain Evolution Team
