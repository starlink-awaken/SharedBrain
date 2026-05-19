---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# D-Execution Code Map

> Task execution and orchestration system

## Overview

D-Execution is responsible for:
- Task submission and scheduling
- Worker pool management
- Swarm orchestration
- Intent classification and routing

**Location:** `organs/D_Execution/`  
**Layer:** L2  
**Domain:** Execution

## Directory Structure

```
organs/D_Execution/
├── README.md
├── AGENTS.md
├── organs/
│   ├── __init__.py
│   ├── agent_orchestrator.py      # Main orchestrator
│   ├── execution_coordinator.py   # Coordination logic
│   ├── worker_pool.py             # Worker management
│   ├── task_scheduler.py          # Task scheduling
│   ├── intent_adapter.py          # Intent processing
│   └── engine/
│       ├── __init__.py
│       ├── a2a_protocol.py        # Agent-to-agent protocol
│       ├── rule_matrix_compiler.py # Rule compilation
│       └── agent_daemon_base.py   # Daemon base class
├── tests/
│   ├── __init__.py
│   ├── test_orchestrator.py
│   ├── test_worker_pool.py
│   └── test_scheduler.py
└── config/
    └── execution.yaml
```

## Key Classes

### AgentOrchestrator

Main entry point for task execution.

**File:** `organs/agent_orchestrator.py`

```python
class AgentOrchestrator(BaseMembrane):
    async def submit_task(self, task: Task) -> TaskId
    async def cancel_task(self, task_id: TaskId) -> bool
    async def get_task_status(self, task_id: TaskId) -> TaskStatus
    async def list_active_tasks(self) -> List[Task]
```

### WorkerPool

Manages worker processes.

**File:** `organs/worker_pool.py`

```python
class WorkerPool(BaseMembrane):
    async def scale(self, count: int)
    async def get_worker(self) -> Worker
    async def release_worker(self, worker: Worker)
    async def get_metrics(self) -> PoolMetrics
```

### TaskScheduler

Schedules tasks based on priority and resources.

**File:** `organs/task_scheduler.py`

```python
class TaskScheduler(BaseMembrane):
    async def schedule(self, task: Task) -> ScheduleResult
    async def prioritize(self, task_id: TaskId, priority: Priority)
    async def get_queue_status(self) -> QueueStatus
```

## BOS-URI Endpoints

| URI | Action | Description |
|-----|--------|-------------|
| `bos://D-Execution/task/submit` | POST | Submit new task |
| `bos://D-Execution/task/cancel` | POST | Cancel task |
| `bos://D-Execution/task/status` | GET | Get task status |
| `bos://D-Execution/worker/scale` | POST | Scale worker pool |
| `bos://D-Execution/schedule/list` | GET | List scheduled tasks |

## Dependencies

### Upstream (Uses)
- `nucleus.Z_Microkernel.facades.state_facade`
- `nucleus.Z_Microkernel.facades.economy_facade`
- `bos://D-Memory/*`
- `bos://D-Governance/policy/*`

### Downstream (Used By)
- `D-Gateway` - External task submission
- `D-Monitoring` - Metrics collection
- `D-Logos` - Intent logging

## Configuration

**File:** `config/execution.yaml`

```yaml
execution:
  worker_pool:
    min_workers: 2
    max_workers: 32
    scaling_threshold: 0.8
  
  scheduler:
    default_priority: normal
    queue_size: 1000
    
  a2a_protocol:
    timeout: 30
    retry_count: 3
```

## Testing

```bash
# Run all D-Execution tests
python3 -m pytest organs/D_Execution/tests/ -v

# Run specific test
python3 -m pytest organs/D_Execution/tests/test_orchestrator.py -v

# With coverage
python3 -m pytest organs/D_Execution/tests/ --cov=organs.D_Execution
```

## Common Tasks

### Add New Task Type

1. Define task schema in `schemas/tasks.py`
2. Add handler in `organs/handlers/`
3. Register in `AgentOrchestrator`
4. Add tests

### Debug Task Execution

```python
# Enable debug logging
import logging
logging.getLogger("D-Execution").setLevel(logging.DEBUG)

# Check task status
task = await orchestrator.get_task_status(task_id)
print(f"Status: {task.status}, Worker: {task.worker_id}")
```

## API Documentation

- [Worker Pool API](../02-developers/03-api/62-worker-pool-scaling-guide.md)
- A2A Protocol

## Related Architecture

- [Intent Metabolism](../20-architecture/22-intent-metabolism-system.md)
- [Rule Matrix](../20-architecture/28-rule-matrix-architecture.md)

---

*Last updated: 2026-03-29*
