---
Type: API Reference
Layer: L1
Domain: Z-Microkernel
Feature: StateMgmt
Status: STABLE
Version: 1.0.0
---

# StateMgmt API Reference

Centralized state management for Z-Microkernel with atomic transitions and persistence.

## Overview

StateMgmt provides:
- Atomic state transitions with SQLite persistence
- State history tracking
- Transition hooks for reactive behavior
- Query capabilities for current and historical state

## Base URL

```
http://localhost:7420/api/v1/state
```

## Python SDK

### StateMgmt Class

```python
from nucleus.Z_Microkernel.organs.state_mgmt import StateMgmt, StateType

# Initialize with default path (~/.bos/state_mgmt.db)
mgmt = StateMgmt()

# Or with custom path
mgmt = StateMgmt(db_path="/custom/path/state.db")
```

### State Types

| Type | Description |
|------|-------------|
| `ORGAN` | Organ lifecycle state |
| `SYSTEM` | System-wide state |
| `DOMAIN` | Domain-specific state |
| `SESSION` | User session state |

### Basic Operations

#### Execute State Transition

```python
# Execute a state transition
result = await mgmt.transition(
    entity_id="D-Harvest",
    to_state="running",
    state_type=StateType.ORGAN,
    metadata={"started_by": "admin", "reason": "scheduled"}
)

print(result.entity_id)      # "D-Harvest"
print(result.from_state)     # "stopped"
print(result.to_state)       # "running"
print(result.status)         # TransitionStatus.SUCCESS
```

#### Get Current State

```python
# Get current state of an entity
current = mgmt.get_state("D-Harvest")
print(current)  # "running"
```

#### Get State History

```python
# Get transition history
history = mgmt.get_history("D-Harvest", limit=100)

for transition in history:
    print(f"{transition.timestamp}: {transition.from_state} -> {transition.to_state}")
```

### Hooks

#### Register Transition Hook

```python
def on_organ_transition(transition):
    """Called when an ORGAN state changes."""
    print(f"Organ {transition.entity_id} changed to {transition.to_state}")

mgmt.register_hook(StateType.ORGAN, on_organ_transition)
```

## HTTP Endpoints

### Execute Transition

```http
POST /api/v1/state/transition
```

**Request Body**:
```json
{
  "entity_id": "D-Harvest",
  "to_state": "running",
  "state_type": "ORGAN",
  "metadata": {
    "started_by": "admin"
  }
}
```

**Response**:
```json
{
  "entity_id": "D-Harvest",
  "from_state": "stopped",
  "to_state": "running",
  "state_type": "ORGAN",
  "timestamp": "2026-03-28T10:00:00Z",
  "status": "SUCCESS",
  "metadata": {
    "started_by": "admin"
  }
}
```

### Get Current State

```http
GET /api/v1/state/{entity_id}
```

**Response**:
```json
{
  "entity_id": "D-Harvest",
  "state": "running",
  "state_type": "ORGAN",
  "updated_at": "2026-03-28T10:00:00Z"
}
```

### Get State History

```http
GET /api/v1/state/{entity_id}/history?limit=100
```

**Response**:
```json
{
  "entity_id": "D-Harvest",
  "transitions": [
    {
      "from_state": "stopped",
      "to_state": "running",
      "timestamp": "2026-03-28T10:00:00Z",
      "status": "SUCCESS"
    },
    {
      "from_state": "initializing",
      "to_state": "stopped",
      "timestamp": "2026-03-28T09:55:00Z",
      "status": "SUCCESS"
    }
  ]
}
```

## Configuration

### Database Path

Environment variable:
```bash
export BOS_STATEMGMT_DB="/var/lib/bos/state_mgmt.db"
```

Or in code:
```python
mgmt = StateMgmt(db_path=os.environ.get("BOS_STATEMGMT_DB"))
```

## Performance

| Metric | Target | Typical |
|--------|--------|---------|
| Transition latency | < 10ms | ~5ms |
| Query latency | < 1ms | ~0.5ms |
| History query (1000 records) | < 50ms | ~30ms |
| Throughput | > 100 ops/sec | ~150 ops/sec |

## Error Handling

### Common Errors

| Error | Cause | Resolution |
|-------|-------|------------|
| `sqlite3.OperationalError` | Database locked | Retry with backoff |
| `sqlite3.DatabaseError` | Corruption | Restore from backup |
| `PermissionError` | File permissions | Check directory permissions |

### Example Error Handling

```python
import sqlite3

async def safe_transition(mgmt, entity_id, to_state):
    try:
        return await mgmt.transition(entity_id, to_state)
    except sqlite3.OperationalError as e:
        if "database is locked" in str(e):
            await asyncio.sleep(0.1)
            return await mgmt.transition(entity_id, to_state)
        raise
```

## Integration with OrganIncubator

```python
from organs.D_Genesis.organs.organ_incubator import OrganIncubator
from nucleus.Z_Microkernel.organs.state_mgmt import StateMgmt, StateType

incubator = OrganIncubator()
mgmt = StateMgmt()

# Register organ
incubator.register("harvester", HarvesterOrgan)
organ = incubator.incubate("harvester")

# Track state
await mgmt.transition(
    entity_id="harvester",
    to_state="RUNNING",
    state_type=StateType.ORGAN
)
```

## Monitoring

### Metrics

| Metric | Type | Description |
|--------|------|-------------|
| `statemgmt_transition_count` | Counter | Total transitions |
| `statemgmt_transition_latency` | Histogram | Transition latency |
| `statemgmt_history_query_latency` | Histogram | History query latency |
| `statemgmt_hook_execution_time` | Histogram | Hook execution time |

### Health Check

```python
def health_check():
    try:
        mgmt = StateMgmt()
        # Try a simple operation
        mgmt.get_state("health-check-test")
        return {"status": "healthy"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}
```

## See Also

- [StateMgmt Implementation](../../nucleus/Z_Microkernel/organs/state_mgmt.py)
- [Chaos Tests](../../tests/chaos/test_statemgmt_chaos.py)
- [Performance Benchmarks](../../tests/performance/test_statemgmt_performance.py)
