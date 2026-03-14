---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: Cross-layer API reference for core SharedBrain B-OS interfaces and public classes.
Tags:
- reference
- api
- interfaces
- contracts
---

## 0. 形式化摘要 ≝

```logic
Document(CrossLayerAPIReference) :
    Define(Goal)    : 汇总跨层公共接口与核心类型的参考信息
    Define(Scope)   : nucleus interfaces、mesh、domain organ public classes
□ (API_Reference_Useful ↔ Developers_can_find_core_contracts_without_source_diving)
Constraint: "[!!] Reference docs must describe contracts, not unstable implementation trivia"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户需要查接口定义或核心类型时，可先使用本页，再跳到更细的 60-api 文档。
>
> **使用时机**:
> 1. 查跨层公共 API 时
> 2. 解释系统核心接口之间的关系时
>
> **禁止行为**:
> - 不要把过期实现细节当成稳定 API 合同

# SharedBrain B-OS API Reference

> Version 5.4 | Layers: Z-Microkernel → Domain Organs

This reference documents all public APIs across the B-OS platform — from the low-level nucleus
interfaces that define the message-passing contract, through the Synapse mesh infrastructure
that routes work between workers, to the Domain Organs that provide memory, security, execution,
and economic services. All classes follow the Seven-Chakra architecture; each section notes
which layer a class belongs to.
## Core Interfaces

**Module path:** `nucleus/interfaces/`

These interfaces define the foundational contracts for every component in B-OS. All workers,
organs, and routing infrastructure communicate exclusively through `MessageEnvelope` objects
and are identified by `AgentCard` descriptors.
### `AgentCard`

**File:** `nucleus/interfaces/synapse.py`

An identity descriptor that every `ISynapseWorker` returns from its `describe()` method.
Routers and registries use `AgentCard` to match workers to tasks.

#### Constructor

```python
AgentCard(
    capabilities: list[str],
    cost_class: str,
    mode: str,
    max_eu_budget: float = 100.0,
)
```

#### Attributes

| Attribute       | Type         | Description                                                |
|----------------|--------------|------------------------------------------------------------|
| `capabilities`  | `list[str]`  | Capability tags (e.g. `["summarize", "classify"]`)         |
| `cost_class`    | `str`        | Cost tier label (e.g. `"cheap"`, `"standard"`, `"premium"`) |
| `mode`          | `str`        | Execution mode (`"sync"` or `"async"`)                     |
| `max_eu_budget` | `float`      | Maximum EU this worker will accept per envelope            |

#### Example

```python
from nucleus.interfaces.synapse import AgentCard

card = AgentCard(
    capabilities=["summarize", "translate"],
    cost_class="standard",
    mode="async",
    max_eu_budget=50.0,
)
print(card.capabilities)   # ['summarize', 'translate']
print(card.max_eu_budget)  # 50.0
```
### `ISynapseWorker`

**File:** `nucleus/interfaces/synapse.py`

Abstract base class that every Synapse worker must implement. Routers call `describe()` and
`accept()` synchronously; `execute()` is the async workhorse that processes the envelope and
returns a result envelope.

#### Abstract Methods

| Method                    | Signature                              | Returns           | Description                                                         |
|--------------------------|----------------------------------------|-------------------|---------------------------------------------------------------------|
| `describe()`              | `() → AgentCard`                       | `AgentCard`       | Returns the worker's identity and capabilities                      |
| `accept(envelope)`        | `(MessageEnvelope) → Receipt`          | `Receipt`         | Decide synchronously whether to handle this envelope                |
| `heartbeat()`             | `() → dict`                            | `dict`            | Return health/load metrics for the registry                         |
| `execute(envelope)`       | `async (MessageEnvelope) → MessageEnvelope` | `MessageEnvelope` | Asynchronously process and return a result envelope        |

#### Minimal Implementation

```python
import time
import uuid
from abc import ABC
from nucleus.interfaces.synapse import (
    ISynapseWorker, AgentCard, Receipt, MessageEnvelope
)

class EchoWorker(ISynapseWorker):
    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=["echo"],
            cost_class="cheap",
            mode="sync",
            max_eu_budget=10.0,
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        can_handle = "echo" in envelope.payload.get("task", "")
        return Receipt(
            envelope_id=envelope.id,
            status="ACCEPTED" if can_handle else "REJECTED",
            timestamp=time.time(),
            reason="" if can_handle else "Not an echo task",
        )

    def heartbeat(self) -> dict:
        return {"status": "healthy", "load": 0.1}

    async def execute(self, envelope: MessageEnvelope) -> MessageEnvelope:
        return MessageEnvelope(
            id=str(uuid.uuid4()),
            source="bos://workers/echo/run",
            target=envelope.source,
            type="RESULT",
            payload={"echo": envelope.payload},
            context_hash=envelope.context_hash,
            eu_budget=0.0,
        )
```
### Exception Hierarchy

**File:** `nucleus/interfaces/exceptions.py`

B-OS uses a typed exception tree so callers can catch at the right level of specificity.

#### `BosError`

Base exception for all B-OS errors.

```python
BosError(
    message: str,
    code: str | None = None,
    context: dict | None = None,
)
```

#### `EntityNotFoundError`

Raised when a lookup finds no matching record.

```python
EntityNotFoundError(
    entity_type: str,
    entity_id: str,
    code: str = "NOT_FOUND",
    context: dict | None = None,
)
```

#### `TransactionFailedError`

Raised when a database or atomic operation fails.

```python
TransactionFailedError(
    message: str,
    operation: str | None = None,
    code: str = "TRANSACTION_FAILED",
    context: dict | None = None,
)
```

#### Example

```python
from nucleus.interfaces.exceptions import (
    BosError, EntityNotFoundError, TransactionFailedError
)

try:
    raise EntityNotFoundError(
        entity_type="SynapseRecord",
        entity_id="worker-42",
        context={"registry": "default"},
    )
except EntityNotFoundError as e:
    print(e.code)        # "NOT_FOUND"
    print(e.entity_type) # "SynapseRecord"
except BosError as e:
    print("Generic BOS error:", e)
```
### `SynapseRegistry`

**File:** `nucleus/Z-Microkernel/mesh/synapse/registry.py`

SQLite-backed worker registry. Handles registration, discovery, health monitoring, task
performance recording, and quarantine. The global singleton is obtained via
`get_synapse_registry()`.

#### Constructor

```python
SynapseRegistry(db_path: str | None = None)
```

| Parameter | Description                                                          |
|-----------|----------------------------------------------------------------------|
| `db_path` | Path to SQLite DB. `None` uses the platform default data directory.  |

#### Public Methods

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `register` | `(synapse, endpoint=None, worker_id=None) → str` | `str` | Register worker; returns `synapse_id` |
| `unregister` | `(synapse_id: str) → bool` | `bool` | Remove worker; `False` if not found |
| `discover` | `(required_capabilities=None, cost_class=None, mode=None, min_eu_budget=None, only_healthy=True) → list[SynapseRecord]` | `list` | Query workers matching criteria |
| `select_for_task` | `(task_type, eu_budget, required_capabilities=None, strategy='cost_optimized') → SynapseRecord \| None` | `SynapseRecord` or `None` | Pick best worker for a task |
| `get_synapse` | `(synapse_id: str) → SynapseRecord \| None` | `SynapseRecord` or `None` | Fetch record by ID |
| `get_instance` | `(synapse_id: str) → ISynapseWorker \| None` | `ISynapseWorker` or `None` | Fetch live Python instance |
| `update_heartbeat` | `(synapse_id: str) → bool` | `bool` | Mark worker as alive |
| `check_health` | `(synapse_id: str) → bool` | `bool` | Check single worker health |
| `check_all_health` | `() → dict[str, bool]` | `dict` | Health map for all workers |
| `record_task_result` | `(...) → None` | `None` | Record success/failure metrics |
| `list_synapses` | `(status=None) → list[dict]` | `list` | List all workers, optionally filtered by status |
| `quarantine_synapse` | `(synapse_id: str) → bool` | `bool` | Move worker to quarantine |
| `reregister` | `(worker_id, new_instance) → bool` | `bool` | Replace instance for existing worker ID |

#### `SynapseStatus` Values

| Value         | Meaning                                       |
|--------------|-----------------------------------------------|
| `HEALTHY`     | Worker is responsive and accepting tasks      |
| `DEGRADED`    | Worker is slow or partially failing           |
| `QUARANTINED` | Worker has been isolated from routing         |
| `OFFLINE`     | Worker has missed heartbeats                  |

#### Example

```python
from nucleus.Z-Microkernel.mesh.synapse.registry import SynapseRegistry
# or use the factory:
from nucleus.Z-Microkernel.mesh.synapse.registry import get_synapse_registry

registry = get_synapse_registry()

worker = EchoWorker()  # implements ISynapseWorker
synapse_id = registry.register(worker, endpoint="http://localhost:9001")
print(f"Registered: {synapse_id}")

# Discover all cheap workers with 'echo' capability
records = registry.discover(
    required_capabilities=["echo"],
    cost_class="cheap",
    only_healthy=True,
)
for rec in records:
    print(rec.worker_id, rec.status)

# Heartbeat update
registry.update_heartbeat(synapse_id)

# Clean deregister
registry.unregister(synapse_id)
```
## Domain Organs

Domain organs are specialised subsystems providing the body functions of B-OS. Each organ
lives under `organs/<D-Name>/organs/` and follows the `BaseMembrane` lifecycle protocol.
### D-Memory: `HoloMemory`

**File:** `organs/D-Memory/organs/holo_memory.py`

Two-tier memory organ with **Working Memory (WM)** for hot short-lived state and
**Long-Term Memory (LTM)** for persistent facts. Supports keyword and vector semantic search.

#### Constructor

```python
HoloMemory(db_path: str | None = None)
```

#### Memory Tiers

| Tier | Purpose | Default TTL | Persistence |
|------|---------|-------------|-------------|
| **WM** (Working Memory) | Hot, ephemeral session state | 3600 s | In-memory |
| **LTM** (Long-Term Memory) | Durable facts and history | None (permanent) | SQLite |

#### Public Methods

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `write` | `(key, value, importance=0.5, ttl=3600.0, sacred=False, tags=None)` | `None` | Write to WM |
| `read` | `(key) → str \| None` | `str` or `None` | Read WM-first then LTM |
| `consolidate` | `(key) → bool` | `bool` | Promote WM node to LTM |
| `forget` | `(key) → bool` | `bool` | Tombstone key in both tiers |
| `run_gc` | `() → dict` | `dict` | Garbage-collect expired WM nodes |
| `get_stats` | `() → dict` | `dict` | Memory statistics |
| `keyword_search` | `(query, limit=5) → list[dict]` | `list` | FTS keyword search across LTM |
| `semantic_search` | `(query, limit=5) → list[dict]` | `list` | Cosine-similarity vector search |
| `extract_and_store_facts` | `(source_text, source_uri) → int` | `int` | NLP fact extraction; returns count stored |
| `wm_store` | `(key, value, ...)` | `None` | Explicit WM write |
| `wm_retrieve` | `(key)` | `str` or `None` | Explicit WM read |
| `consolidate_to_ltm` | `()` | `None` | Flush entire WM to LTM |

#### Example

```python
from organs.D-Memory.organs.holo_memory import HoloMemory

mem = HoloMemory()

# Write a working-memory note
mem.write("project:alpha:status", "In review", importance=0.8, ttl=7200.0)

# Read it back (WM-first)
status = mem.read("project:alpha:status")
print(status)  # "In review"

# Semantic search
results = mem.semantic_search("project status review", limit=3)
for r in results:
    print(r["key"], r["score"])

# Promote important fact to LTM
mem.consolidate("project:alpha:status")

# Extract facts from raw text
n = mem.extract_and_store_facts(
    source_text="Alpha project completed review on 2025-01-15.",
    source_uri="bos://docs/alpha/review",
)
print(f"Stored {n} facts")

# GC stats
stats = mem.run_gc()
print(stats)
```
### D-Execution: `ExecutionScheduler`

**File:** `organs/D-Execution/organs/execution_scheduler.py`

Priority-queue task scheduler with isolated sandbox environments per task. Tasks are
persisted to SQLite so they survive process restarts.

#### Constructor

```python
ExecutionScheduler(
    db_path: str | None = None,
    sandbox_root: str | None = None,
)
```

#### `TaskPriority` Enum

| Value      | Int | Description                      |
|-----------|-----|----------------------------------|
| `CRITICAL` | 0   | Highest — pre-empts all others   |
| `HIGH`     | 1   | Urgent background work           |
| `NORMAL`   | 2   | Default priority                 |
| `LOW`      | 3   | Best-effort                      |
| `IDLE`     | 4   | Only runs when queue is empty    |

#### Public Methods

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `submit_task` | `(agent_id, command, context, priority=NORMAL, input_files=None) → str` | `task_id` | Enqueue a task |
| `get_task_status` | `(task_id) → str \| None` | `str` or `None` | Current status string |
| `get_task_info` | `(task_id) → dict \| None` | `dict` or `None` | Full task record |
| `cancel_task` | `(task_id) → bool` | `bool` | Cancel pending/running task |
| `suspend_task` | `(task_id) → bool` | `bool` | Pause a running task |
| `resume_task` | `(task_id) → bool` | `bool` | Resume a suspended task |
| `retry_task` | `(task_id) → bool` | `bool` | Re-enqueue a failed task |
| `create_sandbox` | `(task_id, input_files=None) → str` | `str` | Create sandboxed working dir |
| `cleanup_sandbox` | `(task_id, archive=False) → bool` | `bool` | Remove sandbox, optionally archive |
| `get_next_task` | `() → dict \| None` | `dict` or `None` | Dequeue highest-priority task |
| `get_tasks_by_status` | `(status) → list` | `list` | Filter tasks by status |
| `get_tasks_by_agent` | `(agent_id) → list` | `list` | All tasks for a given agent |
| `get_statistics` | `() → dict` | `dict` | Queue statistics snapshot |
| `get_queue_length` | `() → int` | `int` | Total pending tasks |
| `get_queue_stats` | `() → dict` | `dict` | Per-priority breakdown |

#### Errors

| Exception      | When raised                                           |
|---------------|-------------------------------------------------------|
| `QueueFullError` | Queue capacity exceeded AND task priority is LOW/IDLE |

#### Example

```python
from organs.D-Execution.organs.execution_scheduler import (
    ExecutionScheduler, TaskPriority
)

scheduler = ExecutionScheduler()

task_id = scheduler.submit_task(
    agent_id="agent:code-runner-01",
    command="python3 analyse.py --input data.csv",
    context={"project": "alpha", "run": 42},
    priority=TaskPriority.HIGH,
    input_files=["data.csv"],
)
print(f"Queued task: {task_id}")

# Create sandbox and check status
sandbox_path = scheduler.create_sandbox(task_id, input_files=["data.csv"])
print(f"Sandbox at: {sandbox_path}")

status = scheduler.get_task_status(task_id)
print(f"Status: {status}")

# After completion
scheduler.cleanup_sandbox(task_id, archive=True)
```
### D-Gateway: `FederationRouter`

**File:** `organs/D-Gateway/organs/federation_router.py`

HTTP-based cross-node router enabling B-OS instances to communicate across the federation.
Wraps all outbound calls with a circuit breaker identical to the Synapse circuit breaker
(5-fail → 30 s OPEN).

#### Constructor

```python
FederationRouter(
    http_client=None,
    timeout_s: float = 10.0,
)
```

#### Public Methods

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `register_node` | `(...) → None` | `None` | Add a remote node to the federation |
| `unregister_node` | `(node_id: str) → bool` | `bool` | Remove a node from the federation |
| `list_nodes` | `() → list[NodeRecord]` | `list` | All registered nodes |
| `route_to_node_sync` | `(node_id, envelope) → dict` | `dict` | Synchronous HTTP routing with circuit breaker |

#### Example

```python
from organs.D-Gateway.organs.federation_router import FederationRouter
from nucleus.interfaces.synapse import MessageEnvelope
import uuid

router = FederationRouter(timeout_s=5.0)

router.register_node(
    node_id="node-eu-west-1",
    base_url="https://bos-eu-west-1.example.com",
    capabilities=["summarize", "classify"],
)

envelope = MessageEnvelope(
    id=str(uuid.uuid4()),
    source="bos://local/orchestrator/dispatch",
    target="bos://node-eu-west-1/workers/summarizer/run",
    type="task",
    payload={"text": "Summarise this document."},
    context_hash="sha256:cafebabe",
    eu_budget=30.0,
)

result = router.route_to_node_sync("node-eu-west-1", envelope)
print(result)
```
### D-Excretion: `ArchiveManager`

**File:** `organs/D-Excretion/organs/archive_manager.py`

SQLite-backed archival store for expired or low-priority data. Supports optional TTL-based
expiry, manual deletion, and a bulk purge operation.

#### Constructor

```python
ArchiveManager(db_path: str | None = None)
```

#### Public Methods

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `archive` | `(key, data, ttl=None)` | `None` | Store with optional TTL in seconds |
| `retrieve` | `(key) → Any \| None` | `Any` or `None` | Fetch record; `None` if expired or missing |
| `purge_expired` | `() → int` | `int` | Remove expired records; returns count deleted |
| `list_archives` | `() → list[dict]` | `list` | All records with metadata (key, stored_at, ttl) |
| `delete` | `(key) → bool` | `bool` | Explicit delete by key |

#### Example

```python
from organs.D-Excretion.organs.archive_manager import ArchiveManager

mgr = ArchiveManager()

# Archive a completed task's output for 7 days
mgr.archive(
    key="task:run-42:output",
    data={"lines_processed": 10000, "errors": 0},
    ttl=7 * 24 * 3600,
)

# Retrieve
result = mgr.retrieve("task:run-42:output")
if result is None:
    print("Expired or not found")
else:
    print(result)

# Housekeeping
deleted = mgr.purge_expired()
print(f"Purged {deleted} expired records")

# Inventory
for record in mgr.list_archives():
    print(record["key"], record["stored_at"])
```
### `bos-cli` Commands

#### `status`

Fetch holistic system status from the running daemon.

```bash
bos status
```

Prints: Kernel status, uptime, and per-subsystem component table.

#### `health`

**Offline** health check — verifies Python dependencies and repo structure without
requiring the daemon.

```bash
bos health
```

Prints: dependency check results, `BOS_ROOT` validation, daemon reachability (non-fatal),
and CLI version.

#### `possess <soul_path>`

Load a soul YAML file and create a session in the daemon.

```bash
bos possess roles/my_soul.yaml
```

**Validation:**
- File must exist (exit 2 if missing)
- File must be valid YAML (exit 1 if malformed)
- Document must be a mapping with an `identity` key (exit 2 if absent)

**Soul file format:**

```yaml
identity:
  name: MyRole
  role_id: role_001
capabilities:
  - task_execution
  - memory_read
```

#### `call <uri> [--payload <json>]`

Make a direct BOS-URI call to any registered worker.

```bash
bos call bos://economy/ledger/balance
bos call bos://memory/fact_graph/query --payload '{"entity": "Alice", "depth": 2}'
```

`--payload` must be valid JSON (exit 2 if malformed).

#### `swarm radar`

Display active local workers and their EU budget usage.

```bash
bos swarm radar
```

#### `swarm nodes`

List all discovered P2P nodes via the D-Gateway federation API.

```bash
bos swarm nodes
```

#### `task submit [--intent <text>] [--file <yaml>]`

Submit a new intent to the Swarm for execution.

```bash
bos task submit --intent "Summarise all recent logs"
bos task submit --file intents/analyse_memory.yaml
```

#### `task list`

List all active and recent tasks.

```bash
bos task list
```

#### `task status <task_id>`

Get the execution status of a specific task.

```bash
bos task status abc-123-def
```

#### `memory query <entity> [--depth <n>]`

Query the FactGraph for an entity and its related nodes.

```bash
bos memory query Alice
bos memory query Alice --depth 3
```

#### `dashboard`

Launch the interactive live TUI dashboard (refreshes every second).

```bash
bos dashboard
```

Press `Ctrl+C` to exit.
### Environment Variables

| Variable | Default | Purpose |
|---|---|---|
| `BOS_DAEMON_URL` | `http://127.0.0.1:7420` | Daemon base URL |
| `BOS_GATEWAY_URL` | `http://127.0.0.1:8080` | D-Gateway base URL |
| `BOS_DEBUG` | unset | Print full tracebacks on CLI errors |
| `TERM` | terminal | Set to `dumb` to disable Rich colours (useful in CI) |
## Constants & Enumerations

### `VALID_TYPES`

```python
from nucleus.interfaces.synapse import VALID_TYPES

# frozenset — use for runtime validation
assert "task" in VALID_TYPES
assert "COMMAND" in VALID_TYPES
```

Full set: `COMMAND`, `EVENT`, `RECEIPT`, `RESULT`, `ERROR`, `task`, `query`, `response`,
`broadcast`, `heartbeat`.

### `TaskPriority` (D-Execution)

```python
from organs.D-Execution.organs.execution_scheduler import TaskPriority

# Ordered CRITICAL(0) < HIGH(1) < NORMAL(2) < LOW(3) < IDLE(4)
print(TaskPriority.CRITICAL.value)  # 0
print(TaskPriority.IDLE.value)      # 4
```

### `RoutingStrategy` (Synapse)

```python
from nucleus.Z-Microkernel.mesh.synapse.router import RoutingStrategy

# COST_OPTIMIZED | ROUND_ROBIN | LEAST_LOADED | CAPABILITY_FIRST
strategy = RoutingStrategy.LEAST_LOADED
```

### `OrganState` (D-Genesis)

```python
from organs.D-Genesis.organs.organ_incubator import OrganState

# REGISTERED | INITIALIZING | RUNNING | STOPPED | FAILED | DISPOSED
assert OrganState.RUNNING != OrganState.FAILED
```

---

*Auto-generated from source exploration. Last updated: 2025.*
