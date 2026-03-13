---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# SharedBrain B-OS API Reference

> Version 5.4 | Layers: Z-Microkernel → Domain Organs

This reference documents all public APIs across the B-OS platform — from the low-level nucleus
interfaces that define the message-passing contract, through the Synapse mesh infrastructure
that routes work between workers, to the Domain Organs that provide memory, security, execution,
and economic services. All classes follow the Seven-Chakra architecture; each section notes
which layer a class belongs to.

---

## Table of Contents

1. [Core Interfaces (`nucleus/interfaces/`)](#core-interfaces)
   - [MessageEnvelope](#messageenvelope)
   - [AgentCard](#agentcard)
   - [Receipt](#receipt)
   - [ISynapseWorker](#isynapseworker)
   - [BOSUri](#bosuri)
   - [Exception Hierarchy](#exception-hierarchy)
2. [Synapse Infrastructure (`nucleus/Z-Microkernel/mesh/synapse/`)](#synapse-infrastructure)
   - [SynapseRegistry](#synapseregistry)
   - [SynapseRouter](#synapserouter)
3. [Domain Organs](#domain-organs)
   - [D-Immunity: ImmunityGuard](#d-immunity-immunityguard)
   - [D-Memory: HoloMemory](#d-memory-holomemory)
   - [D-Memory: MemoryGateway](#d-memory-memorygateway)
   - [D-Execution: ExecutionScheduler](#d-execution-executionscheduler)
   - [D-Economy: NectarEngine](#d-economy-nectarengine)
   - [D-Gateway: FederationRouter](#d-gateway-federationrouter)
   - [D-Genesis: OrganIncubator](#d-genesis-organincubator)
   - [D-Excretion: ArchiveManager](#d-excretion-archivemanager)
4. [CLI Toolchain (`bin/bos_cli/`)](#cli-toolchain)
   - [bos-cli Commands](#bos-cli-commands)
   - [Exit Codes](#exit-codes)
   - [Environment Variables](#environment-variables)
5. [Factory Functions](#factory-functions)
6. [Constants & Enumerations](#constants--enumerations)

---

## Core Interfaces

**Module path:** `nucleus/interfaces/`

These interfaces define the foundational contracts for every component in B-OS. All workers,
organs, and routing infrastructure communicate exclusively through `MessageEnvelope` objects
and are identified by `AgentCard` descriptors.

---

### `MessageEnvelope`

**File:** `nucleus/interfaces/synapse.py`

The universal message type that flows through the Synapse mesh. Every task, event, command,
query, result, and heartbeat is wrapped in a `MessageEnvelope`. The `__post_init__` validator
rejects unknown `type` values against `VALID_TYPES`.

#### Constructor

```python
MessageEnvelope(
    id: str,
    source: str,
    target: str,
    type: str,
    payload: dict,
    context_hash: str,
    eu_budget: float = 0.0,
    ttl: int = 0,
)
```

#### Attributes

| Attribute      | Type    | Required | Description                                              |
|---------------|---------|----------|----------------------------------------------------------|
| `id`           | `str`   | Yes      | Unique envelope identifier (UUID recommended)            |
| `source`       | `str`   | Yes      | BOS-URI or worker-id of the sender                       |
| `target`       | `str`   | Yes      | BOS-URI or worker-id of the intended recipient           |
| `type`         | `str`   | Yes      | One of `VALID_TYPES` (see below)                         |
| `payload`      | `dict`  | Yes      | Arbitrary message body                                   |
| `context_hash` | `str`   | Yes      | SHA of the conversation/session context                  |
| `eu_budget`    | `float` | No       | Energy Unit budget allocated for handling this message   |
| `ttl`          | `int`   | No       | Time-to-live in seconds; 0 means no expiry               |

#### Valid Types

```python
VALID_TYPES = frozenset({
    "COMMAND", "EVENT", "RECEIPT", "RESULT", "ERROR",
    "task", "query", "response", "broadcast", "heartbeat",
})
```

#### Properties

| Property     | Returns | Description                                    |
|-------------|---------|------------------------------------------------|
| `is_expired` | `bool`  | `True` when `ttl > 0` and the TTL has elapsed  |

#### Example

```python
import uuid
from nucleus.interfaces.synapse import MessageEnvelope

envelope = MessageEnvelope(
    id=str(uuid.uuid4()),
    source="bos://orchestrator/planner/dispatch",
    target="bos://workers/summarizer/run",
    type="task",
    payload={"text": "Summarize the quarterly report.", "max_tokens": 256},
    context_hash="sha256:abc123",
    eu_budget=25.0,
    ttl=120,
)

if envelope.is_expired:
    print("Envelope expired — dropping.")
else:
    print(f"Envelope {envelope.id} routed {envelope.source} → {envelope.target}")
```

#### Errors

- `ValueError` — raised in `__post_init__` when `type` is not in `VALID_TYPES`.

---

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

---

### `Receipt`

**File:** `nucleus/interfaces/synapse.py`

An acknowledgement returned by `ISynapseWorker.accept()`. The router uses the `status` field
to decide whether to commit the dispatch or try another worker.

#### Constructor

```python
Receipt(
    envelope_id: str,
    status: str = "ACCEPTED",
    timestamp: float,
    reason: str = "",
    estimated_eu: float = 0.0,
)
```

#### Attributes

| Attribute      | Type    | Description                                              |
|---------------|---------|----------------------------------------------------------|
| `envelope_id`  | `str`   | Matches the `id` of the envelope being acknowledged      |
| `status`       | `str`   | `"ACCEPTED"` or `"REJECTED"`                             |
| `timestamp`    | `float` | Unix epoch time of the acceptance decision               |
| `reason`       | `str`   | Human-readable rejection reason (empty when accepted)    |
| `estimated_eu` | `float` | Worker's estimate of EU cost to execute                  |

#### Example

```python
import time
from nucleus.interfaces.synapse import Receipt

receipt = Receipt(
    envelope_id="env-001",
    status="ACCEPTED",
    timestamp=time.time(),
    estimated_eu=12.5,
)
```

---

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

---

### `BOSUri`

**File:** `nucleus/interfaces/bos_uri.py`

A Pydantic model representing a B-OS routing address. URIs take the form:

```
bos://domain/resource/action?param=value&trace_id=xxx&span_id=yyy
```

`BOSUri` is used everywhere a routing address is needed — message sources/targets,
memory URIs, organ identifiers.

#### Constructor

```python
BOSUri(
    scheme: str,        # always "bos"
    domain: str,        # e.g. "workers", "organs/D-Memory"
    resource: str,      # e.g. "holo_memory"
    action: str,        # e.g. "read"
    query: dict,        # arbitrary query params
    trace_id: str,      # distributed trace identifier
    span_id: str,       # current span identifier
)
```

#### Class Methods

| Method                                        | Returns  | Description                                              |
|----------------------------------------------|----------|----------------------------------------------------------|
| `BOSUri.parse(uri_str: str)`                  | `BOSUri` | Parse a URI string into a `BOSUri` instance              |

#### Instance Methods

| Method                                                               | Returns  | Description                                                   |
|--------------------------------------------------------------------|----------|---------------------------------------------------------------|
| `spawn_child(new_domain, new_resource, new_action)`                  | `BOSUri` | Create a child URI inheriting the current `trace_id`          |
| `to_canonical()`                                                     | `str`    | Return routing path without query string                      |
| `__str__()`                                                          | `str`    | Full URI string including trace params                        |

#### Example

```python
from nucleus.interfaces.bos_uri import BOSUri

# Parse an incoming URI
uri = BOSUri.parse("bos://organs/D-Memory/holo_memory/read?key=project_plan")
print(uri.domain)       # "organs/D-Memory"
print(uri.resource)     # "holo_memory"
print(uri.action)       # "read"
print(uri.to_canonical())  # "bos://organs/D-Memory/holo_memory/read"

# Spawn a child span for downstream calls
child = uri.spawn_child(
    new_domain="organs/D-Execution",
    new_resource="execution_scheduler",
    new_action="submit_task",
)
print(child.trace_id == uri.trace_id)  # True — trace propagated
print(str(child))
# bos://organs/D-Execution/execution_scheduler/submit_task?trace_id=...&span_id=...
```

---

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

---

## Synapse Infrastructure

**Module path:** `nucleus/Z-Microkernel/mesh/synapse/`

The Synapse mesh is the neural routing layer of B-OS. The registry tracks live workers;
the router selects and dispatches to them using pluggable strategies.

---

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

---

### `SynapseRouter`

**File:** `nucleus/Z-Microkernel/mesh/synapse/router.py`

Intelligent routing layer above the registry. Implements EU budget gating, circuit breakers,
per-worker retry logic, and pluggable routing strategies.

#### Constructor

```python
SynapseRouter(registry: SynapseRegistry | None = None)
```

| Parameter  | Description                                           |
|-----------|-------------------------------------------------------|
| `registry` | Registry to route against. `None` uses global singleton. |

#### `RoutingStrategy` Enum

| Value               | Description                                                  |
|--------------------|--------------------------------------------------------------|
| `COST_OPTIMIZED`    | Prefer lowest-cost workers (default)                         |
| `ROUND_ROBIN`       | Cycle through available workers evenly                       |
| `LEAST_LOADED`      | Route to the worker reporting lowest current load            |
| `CAPABILITY_FIRST`  | Rank by capability coverage before cost                      |

#### Public Methods

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `route` | `(envelope, task_type=None, strategy=None) → tuple[bool, dict]` | `(success, result)` | Route with EU gating + circuit breaker |
| `broadcast` | `(envelope, required_capabilities=None) → dict[str, result]` | `dict` | Fan-out to all matching workers |
| `register_rule` | `(rule: RoutingRule) → None` | `None` | Register a custom routing rule |
| `get_routing_stats` | `() → dict` | `dict` | Health, strategy stats, circuit breaker states |

#### `CircuitBreaker` Behaviour

Each worker has its own circuit breaker:
- **CLOSED** (normal): calls pass through.
- **OPEN** (tripped): after **5 consecutive failures**, the breaker opens for **30 seconds**.
- **HALF-OPEN**: after the cooldown, one probe call is allowed; success closes, failure re-opens.

#### Example

```python
import uuid
from nucleus.interfaces.synapse import MessageEnvelope
from nucleus.Z-Microkernel.mesh.synapse.router import SynapseRouter, RoutingStrategy

router = SynapseRouter()

envelope = MessageEnvelope(
    id=str(uuid.uuid4()),
    source="bos://orchestrator/core/dispatch",
    target="bos://workers/echo/run",
    type="task",
    payload={"task": "echo hello"},
    context_hash="sha256:deadbeef",
    eu_budget=10.0,
    ttl=60,
)

success, result = router.route(
    envelope,
    task_type="echo",
    strategy=RoutingStrategy.COST_OPTIMIZED,
)

if success:
    print("Routed OK:", result)
else:
    print("Routing failed:", result.get("error"))

# Stats snapshot
stats = router.get_routing_stats()
print(stats["circuit_breakers"])
```

#### Broadcast Example

```python
results = router.broadcast(
    envelope,
    required_capabilities=["echo"],
)
for synapse_id, res in results.items():
    print(f"{synapse_id}: {res}")
```

---

## Domain Organs

Domain organs are specialised subsystems providing the body functions of B-OS. Each organ
lives under `organs/<D-Name>/organs/` and follows the `BaseMembrane` lifecycle protocol.

---

### D-Immunity: `ImmunityGuard`

**File:** `organs/D-Immunity/organs/immunity_guard.py`

Security organ. Enforces permissions, logs threats, quarantines misbehaving organs, manages
safe mode, and tracks EU deductions for policy violations. Inherits `BaseMembrane` and
`ISecurity`.

#### Constructor

```python
ImmunityGuard(db_path: str | None = None)
```

#### Public Methods

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `check_permission` | `(subject, action, resource) → bool` | `bool` | ACL check |
| `log_threat` | `(...)` | `None` | Record a threat event to the audit log |
| `quarantine_organ` | `(organ_path, reason) → bool` | `bool` | Isolate a misbehaving organ |
| `attempt_self_heal` | `(...)` | `None` | Try automated recovery |
| `enter_safe_mode` | `(reason: str)` | `None` | Lock down the system |
| `exit_safe_mode` | `(authorized_agent: str) → bool` | `bool` | Restore normal operation |
| `assess_threat_level` | `(window_s: int) → int` | `int` | 0–5 threat score for recent window |
| `respond_to_threat` | `(...)` | `None` | Automated threat response |
| `generate_threat_report` | `() → str` | `str` | Human-readable threat summary |
| `get_audit_log` | `(limit=100) → list` | `list[dict]` | Recent audit events |
| `issue_repair_token` | `(agent_id, target_path, duration=3600) → str` | `str` | Temporary repair authorisation token |
| `revoke_repair_token` | `(token_id) → bool` | `bool` | Cancel a repair token |
| `get_violation_score` | `(agent_id) → float` | `float` | Cumulative violation weight |
| `deduct_eu` | `(agent_id, operation, amount)` | `None` | Charge EU for policy violation |
| `get_current_threat_level` | `() → int` | `int` | Current 0–5 threat level |

#### Properties

| Property       | Type   | Description                            |
|---------------|--------|----------------------------------------|
| `is_safe_mode` | `bool` | Whether the system is in safe mode     |

#### Example

```python
from organs.D-Immunity.organs.immunity_guard import ImmunityGuard

guard = ImmunityGuard()

# Check whether agent may write to memory
allowed = guard.check_permission(
    subject="agent:planner-01",
    action="write",
    resource="bos://organs/D-Memory/holo_memory/write",
)
if not allowed:
    guard.log_threat(
        source="agent:planner-01",
        action="unauthorized_write_attempt",
        severity=2,
    )

# Emergency lock-down
threat = guard.assess_threat_level(window_s=300)
if threat >= 4:
    guard.enter_safe_mode(reason="High threat density in last 5 minutes")

print(guard.generate_threat_report())
```

---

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

---

### D-Memory: `MemoryGateway`

**File:** `organs/D-Memory/organs/memory_gateway.py`

Token-based access control layer in front of `HoloMemory`. External agents must hold a
valid access token to read or write memory through this gateway.

#### Constructor

```python
MemoryGateway()
```

#### Public Methods

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `issue_access_pass` | `(worker_id, role) → tuple[str, str]` | `(token_id, token)` | Issue a bearer token for a worker |
| `read_memory` | `(uri, token, limit=10) → list[dict]` | `list` | Read memory records matching URI |
| `write_memory` | `(uri, token, content) → str` | `str` | Write content; returns written key |
| `revoke_token` | `(token) → bool` | `bool` | Invalidate a token |

#### Example

```python
from organs.D-Memory.organs.memory_gateway import MemoryGateway

gw = MemoryGateway()

# Issue token to a planner agent
token_id, token = gw.issue_access_pass(
    worker_id="agent:planner-01",
    role="read_write",
)

# Write via gateway
key = gw.write_memory(
    uri="bos://organs/D-Memory/holo_memory/write",
    token=token,
    content="Plan v2 approved by stakeholders.",
)

# Read back
records = gw.read_memory(
    uri="bos://organs/D-Memory/holo_memory/read",
    token=token,
    limit=5,
)

# Revoke when done
gw.revoke_token(token)
```

---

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

---

### D-Economy: `NectarEngine`

**File:** `organs/D-Economy/organs/nectar_engine.py`

Reward calculation engine that converts task outcomes into Nectar (the B-OS reward currency).
Uses a five-factor formula weighted by intent quality, coherence, utility, efficiency, and
innovation.

#### Constructor

```python
NectarEngine()
```

#### Constants

| Constant             | Description                                          |
|---------------------|------------------------------------------------------|
| `CONSERVATION_RATIO` | Ceiling constant for session-level Nectar accumulation |

#### Properties

| Property            | Type    | Description                                  |
|--------------------|---------|----------------------------------------------|
| `session_nectar`    | `float` | Total Nectar earned this session              |
| `session_eu`        | `float` | Total EU consumed this session                |
| `conservation_ratio`| `float` | `session_nectar / session_eu` efficiency ratio |

#### Public Methods

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `calculate_reward_factors` | `(intent_quality, experience_coherence, utility_delivered, efficiency_ratio, innovation_bonus=0.0) → float` | `float` | Compute raw five-factor reward |
| `calculate_reward` | `(result: TaskResult, task_budget: float) → float` | `float` | Full reward from a TaskResult |
| `distribute` | `(worker_id, nectar: float)` | `None` | Credit Nectar to worker ledger |
| `reset_session` | `()` | `None` | Reset session accumulators |

#### Five-Factor Formula

```
reward = (
    intent_quality       * w_intent
  + experience_coherence * w_coherence
  + utility_delivered    * w_utility
  + efficiency_ratio     * w_efficiency
  + innovation_bonus     * w_innovation
)
```

All factor values are in `[0.0, 1.0]`; `innovation_bonus` defaults to `0.0`.

#### Example

```python
from organs.D-Economy.organs.nectar_engine import NectarEngine

engine = NectarEngine()

nectar = engine.calculate_reward_factors(
    intent_quality=0.9,
    experience_coherence=0.85,
    utility_delivered=0.95,
    efficiency_ratio=0.7,
    innovation_bonus=0.1,
)
print(f"Raw nectar reward: {nectar:.4f}")

# Distribute to worker ledger
engine.distribute(worker_id="agent:summarizer-01", nectar=nectar)

print(f"Session total: {engine.session_nectar:.4f}")
print(f"Conservation ratio: {engine.conservation_ratio:.4f}")
```

---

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

---

### D-Genesis: `OrganIncubator`

**File:** `organs/D-Genesis/organs/organ_incubator.py`

Lifecycle manager for Domain Organs. Registers organ classes, instantiates them on demand,
tracks their state, and provides health monitoring.

#### Constructor

```python
OrganIncubator()
```

#### `OrganState` Enum

| Value          | Description                                 |
|---------------|---------------------------------------------|
| `REGISTERED`   | Class registered, not yet instantiated      |
| `INITIALIZING` | `__init__` / `start()` in progress          |
| `RUNNING`      | Healthy and serving requests                |
| `STOPPED`      | Cleanly shut down                           |
| `FAILED`       | Threw an unrecoverable exception            |
| `DISPOSED`     | Resources released; cannot be restarted     |

#### Public Methods

| Method | Signature | Returns | Description |
|--------|-----------|---------|-------------|
| `register` | `(organ_id, organ_class, metadata=None)` | `None` | Register an organ class |
| `incubate` | `(organ_id, **kwargs) → object \| None` | `object` or `None` | Instantiate and start organ |
| `get_status` | `(organ_id) → OrganState \| None` | `OrganState` or `None` | Current state |
| `list_organs` | `() → list[dict]` | `list` | All registered organs with metadata |
| `dispose` | `(organ_id) → bool` | `bool` | Cleanly dispose organ |
| `health_check` | `(organ_id) → dict` | `dict` | Health report for a single organ |

#### Example

```python
from organs.D-Genesis.organs.organ_incubator import OrganIncubator, OrganState
from organs.D-Memory.organs.holo_memory import HoloMemory

incubator = OrganIncubator()

# Register the HoloMemory organ class
incubator.register(
    organ_id="holo_memory",
    organ_class=HoloMemory,
    metadata={"description": "Two-tier memory organ"},
)

# Instantiate
mem = incubator.incubate("holo_memory", db_path="/data/memory.db")
assert incubator.get_status("holo_memory") == OrganState.RUNNING

# Health check
report = incubator.health_check("holo_memory")
print(report)

# List all organs
for organ in incubator.list_organs():
    print(organ["organ_id"], organ["state"])

# Dispose when done
incubator.dispose("holo_memory")
```

---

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

---

## CLI Toolchain

**Module path:** `bin/bos_cli/`  
**Entry point:** `python3 -m bin.bos_cli.main` (or `./bos` from repo root)

The `bos-cli` is the primary human-facing interface to the B-OS platform. It communicates
with the B-OS daemon over HTTP and renders output using Rich terminal UI.

---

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

---

### Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success |
| `1` | Runtime or daemon error |
| `2` | Usage / argument error (bad input) |
| `130` | Interrupted by `Ctrl+C` |

---

### Environment Variables

| Variable | Default | Purpose |
|---|---|---|
| `BOS_DAEMON_URL` | `http://127.0.0.1:7420` | Daemon base URL |
| `BOS_GATEWAY_URL` | `http://127.0.0.1:8080` | D-Gateway base URL |
| `BOS_DEBUG` | unset | Print full tracebacks on CLI errors |
| `TERM` | terminal | Set to `dumb` to disable Rich colours (useful in CI) |

---

## Factory Functions

B-OS provides module-level factory functions that return the global singleton instances.
Prefer these over constructing instances directly in application code.

| Function | Module | Returns |
|----------|--------|---------|
| `get_synapse_registry()` | `nucleus.Z-Microkernel.mesh.synapse.registry` | `SynapseRegistry` |
| `get_synapse_router()` | `nucleus.Z-Microkernel.mesh.synapse.router` | `SynapseRouter` |

```python
from nucleus.Z-Microkernel.mesh.synapse.registry import get_synapse_registry
from nucleus.Z-Microkernel.mesh.synapse.router import get_synapse_router

registry = get_synapse_registry()  # global singleton
router   = get_synapse_router()    # global singleton, references same registry
```

---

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
