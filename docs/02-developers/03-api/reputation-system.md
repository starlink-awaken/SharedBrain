# Reputation System API

**Component**: D-Economy | **Track**: TRK-014 | **Version**: 1.0.0

The ReputationLedger provides node reputation tracking and circuit breaker functionality for intelligent agent selection and fault isolation.

---

## Overview

The Reputation System maintains reputation scores for all nodes in the SharedBrain B-OS network. It enables:

- **Reputation-weighted agent selection**: High-reputation nodes are prioritized for task assignment
- **Automatic circuit breaking**: Underperforming nodes are automatically isolated
- **Anomaly detection**: Identifies nodes with unusual reputation patterns
- **Time-based decay**: Recent performance is weighted more heavily

---

## Class: ReputationLedger

### Location
```
organs/D-Economy/organs/reputation_ledger.py
```

### Initialization

```python
from organs.D_Economy.organs.reputation_ledger import ReputationLedger

ledger = ReputationLedger()
```

**Parameters**: None

**Raises**:
- `RuntimeError`: If database initialization fails

---

## Methods

### `get_reputation(node_id: str) -> float`

Get the current reputation score for a specific node.

**Parameters**:
| Name | Type | Description |
|------|------|-------------|
| `node_id` | `str` | Unique identifier for the node |

**Returns**: `float` - Reputation score between 0.0 and 1.0

**Raises**:
- `KeyError`: If `node_id` does not exist in the ledger

**Example**:
```python
try:
    score = ledger.get_reputation("node-42")
    print(f"Reputation: {score:.2f}")
except KeyError:
    print("Node not found")
```

---

### `record_task_result(node_id: str, success: bool, quality: float = 1.0) -> None`

Record the outcome of a task execution for a node.

**Parameters**:
| Name | Type | Description |
|------|------|-------------|
| `node_id` | `str` | Unique identifier for the node |
| `success` | `bool` | Whether the task completed successfully |
| `quality` | `float` | Optional quality score (0.0-1.0). Default: 1.0 |

**Returns**: `None`

**Side Effects**:
- Increments `tasks_attempted` counter
- If `success=True`: increments `tasks_completed`, adds `quality` to `total_quality`
- Recalculates reputation score
- May trigger circuit breaker if reputation drops below threshold

**Example**:
```python
# Successful task with high quality
ledger.record_task_result("node-42", success=True, quality=0.95)

# Failed task
ledger.record_task_result("node-42", success=False)
```

---

### `is_node_circuit_open(node_id: str) -> bool`

Check if a node's circuit breaker is currently open (excluded from matching).

**Parameters**:
| Name | Type | Description |
|------|------|-------------|
| `node_id` | `str` | Unique identifier for the node |

**Returns**: `bool` - `True` if circuit is open, `False` otherwise

**Example**:
```python
if ledger.is_node_circuit_open("node-42"):
    print("Node is excluded from task assignment")
else:
    print("Node is available")
```

---

### `reset_circuit(node_id: str) -> bool`

Manually reset a node's circuit breaker state.

**Parameters**:
| Name | Type | Description |
|------|------|-------------|
| `node_id` | `str` | Unique identifier for the node |

**Returns**: `bool` - `True` if reset successful, `False` if minimum cooldown not met

**Note**: Circuit breakers have a minimum duration (3600s) before manual reset. Use `_update_circuit_state()` to force reset.

**Example**:
```python
if ledger.reset_circuit("node-42"):
    print("Circuit reset successful")
else:
    print("Cooldown period not met")
```

---

### `list_all_nodes(sort_by: str = 'node_id') -> List[Dict]`

Get information about all nodes in the reputation ledger.

**Parameters**:
| Name | Type | Description |
|------|------|-------------|
| `sort_by` | `str` | Sort field: `'node_id'`, `'reputation'`, `'tasks_completed'`. Default: `'node_id'` |

**Returns**: `List[Dict]` - List of node information dictionaries

**Dictionary Structure**:
```python
{
    "node_id": str,
    "tasks_attempted": int,
    "tasks_completed": int,
    "total_quality": float,
    "reputation": float,
    "last_updated": float,  # Unix timestamp
    "circuit_open": bool,
    "circuit_opened_at": float | None
}
```

**Example**:
```python
# Get all nodes sorted by reputation
nodes = ledger.list_all_nodes(sort_by='reputation')
for node in nodes[:5]:
    print(f"{node['node_id']}: {node['reputation']:.2f}")
```

---

### `list_top_nodes(limit: int = 10) -> List[Dict]`

Get the top-performing nodes by reputation score.

**Parameters**:
| Name | Type | Description |
|------|------|-------------|
| `limit` | `int` | Maximum number of nodes to return. Default: 10 |

**Returns**: `List[Dict]` - List of top node information (same structure as `list_all_nodes()`)

**Example**:
```python
top_performers = ledger.list_top_nodes(limit=5)
for node in top_performers:
    print(f"🏆 {node['node_id']}: {node['reputation']:.2f}")
```

---

### `detect_anomalies() -> List[Dict]`

Identify nodes with reputation scores outside normal range using IQR method.

**Returns**: `List[Dict]` - List of anomalous nodes

**Dictionary Structure**:
```python
{
    "node_id": str,
    "score": float,
    "reason": str  # "below Q1 - 1.5×IQR" or "above Q3 + 1.5×IQR"
}
```

**Detection Method**:
- Calculates Q1 (25th percentile) and Q3 (75th percentile)
- Computes IQR = Q3 - Q1
- Flags nodes with score < Q1 - 1.5×IQR or > Q3 + 1.5×IQR

**Example**:
```python
anomalies = ledger.detect_anomalies()
for anomaly in anomalies:
    print(f"⚠️  {anomaly['node_id']}: {anomaly['reason']}")
```

---

## Constants

### `REPUTATION_CIRCUIT_THRESHOLD`

**Type**: `float`
**Value**: `0.3`
**Description**: Reputation score below which circuit breaker triggers

### `CIRCUIT_BREAK_DURATION`

**Type**: `int`
**Value**: `3600`
**Description**: Minimum seconds before circuit breaker can auto-recover

### `DECAY_LAMBDA`

**Type**: `float`
**Value**: `0.0001`
**Description**: Time decay factor for reputation scoring (recent performance weighted more)

---

## Usage Examples

### Example 1: Basic Reputation Tracking

```python
from organs.D_Economy.organs.reputation_ledger import ReputationLedger

ledger = ReputationLedger()

# Record task results
for task in tasks:
    success = task.completed_successfully()
    quality = task.quality_score() if success else 0.0
    ledger.record_task_result(task.node_id, success, quality)

# Check reputation
score = ledger.get_reputation("node-42")
print(f"Node reputation: {score:.2f}")
```

### Example 2: Circuit Breaker Integration

```python
# In AgentMatcher or task dispatcher
from organs.D_Economy.organs.reputation_ledger import ReputationLedger

ledger = ReputationLedger()

def assign_task(task):
    candidates = get_available_nodes()

    # Exclude circuited nodes
    available = [
        node for node in candidates
        if not ledger.is_node_circuit_open(node['node_id'])
    ]

    if not available:
        raise Exception("No available nodes")

    # Select and assign
    selected = select_best_candidate(available)
    return execute_task_on_node(task, selected['node_id'])
```

### Example 3: Anomaly Detection

```python
from organs.D_Economy.organs.reputation_ledger import ReputationLedger

ledger = ReputationLedger()

# Weekly anomaly scan
anomalies = ledger.detect_anomalies()

if anomalies:
    print(f"Found {len(anomalies)} anomalies:")
    for anomaly in anomalies:
        print(f"  - {anomaly['node_id']}: {anomaly['score']:.2f} ({anomaly['reason']})")
        # Investigate or flag for review
```

---

## Performance Characteristics

| Operation | Complexity | Notes |
|-----------|------------|-------|
| `get_reputation()` | O(1) | Hash table lookup |
| `record_task_result()` | O(1) | Database write |
| `list_all_nodes()` | O(n log n) | Sort operation |
| `list_top_nodes()` | O(n log n) | Partial sort |
| `detect_anomalies()` | O(n) | Single pass for IQR calculation |

---

## Error Handling

| Exception | Cause | Recovery |
|-----------|-------|----------|
| `KeyError` | Node ID not found | Verify node exists before querying |
| `RuntimeError` | Database initialization failed | Check database permissions and disk space |
| `ValueError` | Invalid quality score (outside 0.0-1.0) | Clamp score to valid range |

---

## See Also

- [Cognitive Functions API](cognitive_functions.md) - Overview of all cognitive function APIs
- [AgentMatcher API](../D-Execution/agent_matcher.md) - Reputation-weighted agent matching
- [Operations Manual](../40-operations/cognitive_functions_ops.md) - Circuit breaker management
