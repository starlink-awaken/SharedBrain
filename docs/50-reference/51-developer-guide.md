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



# SharedBrain B-OS Developer Guide

> For engineers extending, deploying, or maintaining the B-OS platform.

---

## Table of Contents

0. [Installation & Setup](#installation--setup)
1. [Architecture Overview](#architecture-overview)
2. [Creating a New Organ](#creating-a-new-organ)
3. [Implementing ISynapseWorker](#implementing-isynapseworker)
4. [Registering with SynapseRegistry](#registering-with-synapseregistry)
5. [Using BOS-URI Routing](#using-bos-uri-routing)
6. [Testing Organs and Workers](#testing-organs-and-workers)
7. [Using the bos-dev Toolchain](#using-the-bos-dev-toolchain)
8. [Configuration](#configuration)
9. [Common Patterns](#common-patterns)
10. [Troubleshooting](#troubleshooting)
11. [Contributing](#contributing)

---

## Installation & Setup

### Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.11 or higher |
| pip | 23+ |
| Git | any recent version |

### Step 1 — Clone the repository

```bash
git clone <repo-url> SharedBrain
cd SharedBrain
```

### Step 2 — Install dependencies

```bash
# Create a virtualenv
python3.13 -m venv .venv
source .venv/bin/activate

# Install runtime + dev dependencies
pip install -r requirements/core.txt
pip install -r requirements/dev.txt
```

### Step 3 — Verify the install

```bash
# Run the offline health check — no daemon needed
python3 -m bin.bos_cli.main health

# Should print: ✅ SUCCESS: All CLI dependencies satisfied
```

### Step 4 — Run the test suite

```bash
# Unit + integration tests
python3 -m pytest tests/unit/ tests/integration/ -v --override-ini="addopts="

# Full suite including organ tests
python3 -m pytest tests/ organs/*/tests/ -v --override-ini="addopts="
```

### Environment Variables

| Variable | Default | Purpose |
|---|---|---|
| `BOS_ROOT` | current directory | Root of the SharedBrain checkout |
| `BOS_DAEMON_URL` | `http://127.0.0.1:7420` | B-OS daemon address |
| `BOS_GATEWAY_URL` | `http://127.0.0.1:8080` | D-Gateway address |
| `BOS_DEBUG` | unset | Print full tracebacks on CLI errors |

---

## Architecture Overview

B-OS follows a **Seven-Chakra** layered architecture — each layer has a single well-defined
responsibility and communicates only through the contracts defined in `nucleus/interfaces/`.

```
┌─────────────────────────────────────────────────────────────┐
│  User / External Agents                                      │
├─────────────────────────────────────────────────────────────┤
│  D-Gateway  — federation, cross-node routing (FederationRouter)│
├─────────────────────────────────────────────────────────────┤
│  Domain Organs (D-*) — functional subsystems                 │
│  D-Memory  D-Immunity  D-Execution  D-Economy  D-Excretion   │
├─────────────────────────────────────────────────────────────┤
│  Z-Microkernel — Synapse mesh (Registry + Router)            │
├─────────────────────────────────────────────────────────────┤
│  nucleus/interfaces — MessageEnvelope, AgentCard, BOSUri     │
├─────────────────────────────────────────────────────────────┤
│  nucleus/config — platform configuration                     │
└─────────────────────────────────────────────────────────────┘
```

### Key Concepts

**MessageEnvelope** is the single universal message format. Every interaction in the
system — tasks, events, queries, results — is wrapped in a `MessageEnvelope`. Workers never
exchange raw data; they always exchange envelopes.

**BOS-URI** is the addressing scheme: `bos://domain/resource/action?params`. Every
addressable entity (worker, organ, memory key) has a BOS-URI. Trace IDs propagate
automatically when using `spawn_child()`, giving you distributed tracing for free.

**EU Budget** (Energy Units) is the economic control plane. Every envelope carries an
`eu_budget`. Workers may reject envelopes whose budget is too low. The `NectarEngine`
converts completed work into Nectar rewards.

**Synapse Mesh** is the routing layer that sits between senders and workers. The
`SynapseRegistry` tracks live workers; the `SynapseRouter` selects the best one based on
strategy (cost-optimized, round-robin, least-loaded, capability-first) and routes the
envelope to it, with automatic retry and circuit-breaking.

### Domain Organs at a Glance

| Organ        | Class                | Primary Responsibility                        |
|-------------|----------------------|-----------------------------------------------|
| D-Memory     | `HoloMemory`         | Two-tier WM+LTM memory with semantic search   |
| D-Memory     | `MemoryGateway`      | Token-gated access to HoloMemory              |
| D-Immunity   | `ImmunityGuard`      | ACL, threat detection, safe mode, audit log   |
| D-Execution  | `ExecutionScheduler` | Priority task queue + sandboxed execution     |
| D-Economy    | `NectarEngine`       | Five-factor reward calculation and ledger     |
| D-Gateway    | `FederationRouter`   | HTTP cross-node federation routing            |
| D-Genesis    | `OrganIncubator`     | Organ lifecycle (register, incubate, dispose) |
| D-Excretion  | `ArchiveManager`     | TTL-backed archival store                     |

---

## Creating a New Organ

An *organ* is a specialised subsystem that provides a domain capability. Organs are
instantiated and managed by `OrganIncubator` (D-Genesis). They communicate with the
rest of the system through the Synapse mesh.

### Step 1 — Choose a domain prefix

Pick an unused `D-Name` under `organs/`. For a logging organ you might use `D-Logging`.

```
organs/
└── D-Logging/
    ├── __init__.py
    ├── organs/
    │   ├── __init__.py
    │   └── log_collector.py   ← your organ class
    └── tests/
        └── test_log_collector.py
```

### Step 2 — Write the tests FIRST (TDD Red phase)

```python
# organs/D-Logging/tests/test_log_collector.py
import pytest
from organs.D-Logging.organs.log_collector import LogCollector

@pytest.fixture
def collector(tmp_path):
    return LogCollector(db_path=str(tmp_path / "logs.db"))

def test_ingest_creates_record(collector):
    log_id = collector.ingest(source="agent:planner-01", message="Plan created")
    assert log_id is not None

def test_query_by_source(collector):
    collector.ingest(source="agent:planner-01", message="Plan created")
    records = collector.query(source="agent:planner-01")
    assert len(records) == 1
    assert records[0]["message"] == "Plan created"

def test_query_returns_empty_for_unknown_source(collector):
    records = collector.query(source="agent:nonexistent")
    assert records == []
```

Run the tests — they should **fail** (Red phase):

```bash
cd /Volumes/Model/Workspace/SharedBrain
python3 -m pytest organs/D-Logging/tests/test_log_collector.py -v
# FAILED — expected, tests written before implementation
```

### Step 3 — Implement the organ class (Green phase)

```python
# organs/D-Logging/organs/log_collector.py
import sqlite3
import uuid
import time
from pathlib import Path


class LogCollector:
    """
    Domain organ that collects and queries structured log records.
    Persists to SQLite for durability across restarts.
    """

    def __init__(self, db_path: str | None = None):
        path = db_path or str(Path.home() / ".bos" / "logs.db")
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._init_schema()

    def _init_schema(self) -> None:
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS log_records (
                id        TEXT PRIMARY KEY,
                source    TEXT NOT NULL,
                message   TEXT NOT NULL,
                timestamp REAL NOT NULL
            )
        """)
        self._conn.commit()

    def ingest(self, source: str, message: str) -> str:
        """Store a log record; returns the generated record ID."""
        log_id = str(uuid.uuid4())
        self._conn.execute(
            "INSERT INTO log_records (id, source, message, timestamp) VALUES (?,?,?,?)",
            (log_id, source, message, time.time()),
        )
        self._conn.commit()
        return log_id

    def query(self, source: str | None = None, limit: int = 100) -> list[dict]:
        """Return log records, optionally filtered by source."""
        if source:
            rows = self._conn.execute(
                "SELECT id, source, message, timestamp FROM log_records "
                "WHERE source = ? ORDER BY timestamp DESC LIMIT ?",
                (source, limit),
            ).fetchall()
        else:
            rows = self._conn.execute(
                "SELECT id, source, message, timestamp FROM log_records "
                "ORDER BY timestamp DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            {"id": r[0], "source": r[1], "message": r[2], "timestamp": r[3]}
            for r in rows
        ]
```

Run tests again — they should **pass** (Green phase):

```bash
python3 -m pytest organs/D-Logging/tests/test_log_collector.py -v
# PASSED
```

### Step 4 — Register with OrganIncubator

```python
from organs.D-Genesis.organs.organ_incubator import OrganIncubator
from organs.D-Logging.organs.log_collector import LogCollector

incubator = OrganIncubator()
incubator.register(
    organ_id="log_collector",
    organ_class=LogCollector,
    metadata={"description": "Structured log ingestion and query"},
)
collector = incubator.incubate("log_collector", db_path="/data/logs.db")
```

### Step 5 — Expose via a Synapse Worker (optional)

If other agents need to call your organ over the mesh, wrap it in an `ISynapseWorker`
(see the next section) and register with `SynapseRegistry`.

---

## Implementing ISynapseWorker

Any class can become a routable mesh worker by implementing `ISynapseWorker`. The four
methods must all be present; `execute()` is the only `async` one.

### Complete Implementation Template

```python
# workers/log_query_worker.py
import time
import uuid
from nucleus.interfaces.synapse import (
    ISynapseWorker, AgentCard, Receipt, MessageEnvelope, VALID_TYPES
)
from organs.D-Logging.organs.log_collector import LogCollector


class LogQueryWorker(ISynapseWorker):
    """
    Synapse worker that exposes LogCollector queries over the mesh.
    """

    def __init__(self, collector: LogCollector):
        self._collector = collector

    # ------------------------------------------------------------------ #
    # Identity                                                             #
    # ------------------------------------------------------------------ #
    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=["log_query", "log_ingest"],
            cost_class="cheap",
            mode="async",
            max_eu_budget=20.0,
        )

    # ------------------------------------------------------------------ #
    # Pre-flight check                                                     #
    # ------------------------------------------------------------------ #
    def accept(self, envelope: MessageEnvelope) -> Receipt:
        """
        Reject envelopes that don't target our capabilities
        or exceed our EU budget ceiling.
        """
        supported = {"log_query", "log_ingest"}
        task = envelope.payload.get("task", "")
        capable = any(cap in task for cap in supported)
        affordable = envelope.eu_budget <= self.describe().max_eu_budget

        accepted = capable and affordable
        return Receipt(
            envelope_id=envelope.id,
            status="ACCEPTED" if accepted else "REJECTED",
            timestamp=time.time(),
            reason=(
                ""
                if accepted
                else f"Not capable ({task}) or over budget ({envelope.eu_budget})"
            ),
            estimated_eu=2.0 if accepted else 0.0,
        )

    # ------------------------------------------------------------------ #
    # Health reporting                                                     #
    # ------------------------------------------------------------------ #
    def heartbeat(self) -> dict:
        return {
            "status": "healthy",
            "load": 0.05,
            "capabilities": self.describe().capabilities,
        }

    # ------------------------------------------------------------------ #
    # Main execution                                                       #
    # ------------------------------------------------------------------ #
    async def execute(self, envelope: MessageEnvelope) -> MessageEnvelope:
        task = envelope.payload.get("task", "")
        result_payload: dict

        if "log_ingest" in task:
            log_id = self._collector.ingest(
                source=envelope.source,
                message=envelope.payload.get("message", ""),
            )
            result_payload = {"log_id": log_id, "status": "ingested"}
        elif "log_query" in task:
            records = self._collector.query(
                source=envelope.payload.get("source"),
                limit=envelope.payload.get("limit", 50),
            )
            result_payload = {"records": records, "count": len(records)}
        else:
            result_payload = {"error": f"Unknown task: {task}"}

        return MessageEnvelope(
            id=str(uuid.uuid4()),
            source=envelope.target,
            target=envelope.source,
            type="RESULT",
            payload=result_payload,
            context_hash=envelope.context_hash,
            eu_budget=0.0,
        )
```

### Key Rules

- `describe()` must return a fresh `AgentCard` every call (it may be polled frequently).
- `accept()` must be **fast and synchronous** — no I/O here.
- `heartbeat()` should reflect real load when possible; the registry uses it to rank workers.
- `execute()` should return a `RESULT` envelope on success and an `ERROR` envelope on failure.

---

## Registering with SynapseRegistry

Once you have an `ISynapseWorker` implementation, register it so the router can find it.

```python
from nucleus.Z-Microkernel.mesh.synapse.registry import get_synapse_registry
from workers.log_query_worker import LogQueryWorker
from organs.D-Logging.organs.log_collector import LogCollector

registry = get_synapse_registry()

collector = LogCollector()
worker = LogQueryWorker(collector)

# Register and get back a stable synapse_id
synapse_id = registry.register(
    worker,
    endpoint="http://localhost:9010",   # optional: for remote workers
    worker_id="log-query-worker-01",    # optional: deterministic ID
)
print(f"Worker registered: {synapse_id}")

# Keep the registration alive with periodic heartbeats
import asyncio

async def heartbeat_loop(synapse_id: str, interval: float = 30.0):
    while True:
        await asyncio.sleep(interval)
        alive = registry.update_heartbeat(synapse_id)
        if not alive:
            print(f"Warning: heartbeat failed for {synapse_id}")
```

### Deregistration

Always deregister on clean shutdown to avoid stale entries:

```python
import atexit

def on_shutdown():
    registry.unregister(synapse_id)

atexit.register(on_shutdown)
```

---

## Using BOS-URI Routing

`BOSUri` is the addressing system. Parse incoming URIs, build outgoing ones, and let trace
IDs propagate automatically across calls.

### Parsing

```python
from nucleus.interfaces.bos_uri import BOSUri

# Parse an incoming request URI
uri = BOSUri.parse("bos://organs/D-Memory/holo_memory/read?key=project_plan&limit=5")

print(uri.domain)        # "organs/D-Memory"
print(uri.resource)      # "holo_memory"
print(uri.action)        # "read"
print(uri.query)         # {"key": "project_plan", "limit": "5"}
print(uri.to_canonical()) # "bos://organs/D-Memory/holo_memory/read"
```

### Spawning Child Spans

When your worker makes a downstream call, use `spawn_child()` so the trace ID propagates:

```python
async def execute(self, envelope: MessageEnvelope) -> MessageEnvelope:
    incoming_uri = BOSUri.parse(envelope.target)

    # Create a child span for the downstream memory call
    mem_uri = incoming_uri.spawn_child(
        new_domain="organs/D-Memory",
        new_resource="holo_memory",
        new_action="read",
    )

    # mem_uri.trace_id == incoming_uri.trace_id  ← trace propagated
    # Build the downstream envelope using the child URI
    downstream = MessageEnvelope(
        id=str(uuid.uuid4()),
        source=str(incoming_uri),
        target=str(mem_uri),
        type="query",
        payload={"key": "some_key"},
        context_hash=envelope.context_hash,
        eu_budget=5.0,
    )
    # ... route downstream ...
```

### Building URIs Programmatically

```python
from nucleus.interfaces.bos_uri import BOSUri

# You can also construct a BOSUri directly if needed
uri = BOSUri(
    scheme="bos",
    domain="workers",
    resource="log-query-worker",
    action="run",
    query={"task": "log_query"},
    trace_id="trace-abc123",
    span_id="span-001",
)
print(str(uri))
# bos://workers/log-query-worker/run?task=log_query&trace_id=trace-abc123&span_id=span-001
```

---

## Testing Organs and Workers

B-OS uses **pytest** with the Test-First (TDD) methodology. All test files live alongside
the component under test in a `tests/` sibling directory.

### Test Structure

```
organs/D-Logging/
├── organs/
│   └── log_collector.py
└── tests/
    ├── __init__.py
    ├── test_log_collector.py      ← unit tests for the organ
    └── test_log_query_worker.py   ← integration tests for the worker
```

### Organ Unit Test Pattern

```python
# organs/D-Logging/tests/test_log_collector.py
import pytest
from organs.D-Logging.organs.log_collector import LogCollector


@pytest.fixture
def collector(tmp_path):
    """Fresh in-memory-equivalent DB for each test."""
    return LogCollector(db_path=str(tmp_path / "test_logs.db"))


class TestIngest:
    def test_returns_log_id(self, collector):
        log_id = collector.ingest("agent:a", "hello")
        assert isinstance(log_id, str)
        assert len(log_id) == 36  # UUID

    def test_multiple_ingests(self, collector):
        ids = [collector.ingest("agent:a", f"msg {i}") for i in range(5)]
        assert len(set(ids)) == 5  # all unique


class TestQuery:
    def test_filter_by_source(self, collector):
        collector.ingest("agent:a", "from A")
        collector.ingest("agent:b", "from B")
        results = collector.query(source="agent:a")
        assert all(r["source"] == "agent:a" for r in results)

    def test_limit_respected(self, collector):
        for i in range(20):
            collector.ingest("agent:a", f"msg {i}")
        results = collector.query(limit=5)
        assert len(results) <= 5
```

### Worker Integration Test Pattern

```python
# organs/D-Logging/tests/test_log_query_worker.py
import asyncio
import uuid
import pytest
from nucleus.interfaces.synapse import MessageEnvelope
from organs.D-Logging.organs.log_collector import LogCollector
from workers.log_query_worker import LogQueryWorker


@pytest.fixture
def worker(tmp_path):
    collector = LogCollector(db_path=str(tmp_path / "test.db"))
    return LogQueryWorker(collector)


def make_envelope(task: str, payload_extra: dict | None = None) -> MessageEnvelope:
    payload = {"task": task}
    if payload_extra:
        payload.update(payload_extra)
    return MessageEnvelope(
        id=str(uuid.uuid4()),
        source="bos://test/sender/run",
        target="bos://workers/log-query/run",
        type="task",
        payload=payload,
        context_hash="sha256:test",
        eu_budget=10.0,
        ttl=60,
    )


class TestDescribe:
    def test_has_capabilities(self, worker):
        card = worker.describe()
        assert "log_query" in card.capabilities
        assert "log_ingest" in card.capabilities


class TestAccept:
    def test_accepts_log_ingest(self, worker):
        receipt = worker.accept(make_envelope("log_ingest"))
        assert receipt.status == "ACCEPTED"

    def test_rejects_unknown_task(self, worker):
        receipt = worker.accept(make_envelope("unknown_task"))
        assert receipt.status == "REJECTED"

    def test_rejects_over_budget(self, worker):
        env = make_envelope("log_query")
        env.eu_budget = 9999.0
        receipt = worker.accept(env)
        assert receipt.status == "REJECTED"


class TestExecute:
    def test_ingest_returns_log_id(self, worker):
        env = make_envelope("log_ingest", {"message": "test log"})
        result = asyncio.run(worker.execute(env))
        assert result.type == "RESULT"
        assert "log_id" in result.payload

    def test_query_returns_records(self, worker):
        # First ingest something
        asyncio.run(worker.execute(make_envelope("log_ingest", {"message": "x"})))
        # Then query
        result = asyncio.run(worker.execute(make_envelope("log_query")))
        assert result.payload["count"] >= 1
```

### Running Tests

```bash
# Run all tests
cd /Volumes/Model/Workspace/SharedBrain
python3 -m pytest tests/ organs/*/tests/ -v --override-ini="addopts="

# Run with coverage
python3 -m pytest tests/ organs/*/tests/ --cov=organs --cov=nucleus -v --override-ini="addopts="

# Run a single organ's tests
python3 -m pytest organs/D-Logging/tests/ -v --override-ini="addopts="

# Run only unit tests (fast, no daemon)
python3 -m pytest tests/unit/ -v --override-ini="addopts="

# Run only integration tests
python3 -m pytest tests/integration/ -v --override-ini="addopts="
```

---

## Using the bos-dev Toolchain

The `bin/` directory contains helper scripts for common development tasks.

### Available Commands

```bash
# Check system status (organs, registry, router)
./bin/bos status

# Start the B-OS daemon (background)
./bin/bos start

# Stop the daemon
./bin/bos stop

# List registered synapse workers
./bin/bos synapse list

# Inspect a specific worker
./bin/bos synapse inspect <synapse_id>

# Send a test envelope through the mesh
./bin/bos synapse send --type task --target "bos://workers/echo/run" \
    --payload '{"task":"echo","message":"hello"}' \
    --eu-budget 5.0

# Memory operations
./bin/bos memory read   "project:alpha:status"
./bin/bos memory write  "project:alpha:status" "In review"
./bin/bos memory search "project status"

# Audit log (D-Immunity)
./bin/bos immunity audit --limit 50

# Execution queue
./bin/bos exec queue     # list pending tasks
./bin/bos exec stats     # queue statistics
```

### CLI Help

```bash
./bin/bos --help
./bin/bos synapse --help
./bin/bos memory --help
```

---

## Configuration

### Configuration Files

B-OS looks for configuration in the following order (later overrides earlier):

1. `/etc/bos/config.toml` — system-wide defaults
2. `~/.bos/config.toml` — user-level overrides
3. Environment variables prefixed with `BOS_`

### Sample `config.toml`

```toml
[nucleus]
db_path = "~/.bos/nucleus.db"
log_level = "INFO"

[synapse]
heartbeat_interval_s = 30
health_check_interval_s = 60
circuit_breaker_threshold = 5
circuit_breaker_timeout_s = 30

[memory]
db_path = "~/.bos/memory.db"
wm_default_ttl_s = 3600
embedding_model = "text-embedding-3-small"

[execution]
db_path = "~/.bos/execution.db"
sandbox_root = "~/.bos/sandboxes"
queue_max_size = 1000

[economy]
session_eu_ceiling = 1000.0

[gateway]
timeout_s = 10.0
federation_nodes = []

[immunity]
db_path = "~/.bos/immunity.db"
safe_mode_auto_enter_threat_level = 5
```

### Environment Variables

| Variable | Overrides | Example |
|----------|-----------|---------|
| `BOS_DB_PATH` | All `db_path` defaults | `/data/bos.db` |
| `BOS_LOG_LEVEL` | `nucleus.log_level` | `DEBUG` |
| `BOS_HEARTBEAT_INTERVAL` | `synapse.heartbeat_interval_s` | `15` |
| `BOS_SANDBOX_ROOT` | `execution.sandbox_root` | `/tmp/bos-sandboxes` |
| `BOS_EU_CEILING` | `economy.session_eu_ceiling` | `500.0` |
| `BOS_FEDERATION_NODES` | `gateway.federation_nodes` (JSON) | `'["https://node2.example.com"]'` |

---

## Common Patterns

### Pattern 1 — EU Budget Guard

Always check EU budget before doing expensive work. Return a `REJECTED` receipt or an
`ERROR` result envelope when budget is insufficient.

```python
def accept(self, envelope: MessageEnvelope) -> Receipt:
    min_required = 5.0
    if envelope.eu_budget < min_required:
        return Receipt(
            envelope_id=envelope.id,
            status="REJECTED",
            timestamp=time.time(),
            reason=f"Insufficient EU budget: {envelope.eu_budget} < {min_required}",
        )
    return Receipt(
        envelope_id=envelope.id,
        status="ACCEPTED",
        timestamp=time.time(),
        estimated_eu=min_required,
    )
```

### Pattern 2 — Heartbeat Loop

Keep workers alive in long-running processes with a background heartbeat coroutine:

```python
import asyncio
from nucleus.Z-Microkernel.mesh.synapse.registry import get_synapse_registry

async def run_worker_with_heartbeat(worker, interval: float = 30.0):
    registry = get_synapse_registry()
    synapse_id = registry.register(worker)

    async def _heartbeat():
        while True:
            await asyncio.sleep(interval)
            registry.update_heartbeat(synapse_id)

    heartbeat_task = asyncio.create_task(_heartbeat())
    try:
        # ... your main worker loop ...
        await asyncio.Event().wait()   # block until cancelled
    finally:
        heartbeat_task.cancel()
        registry.unregister(synapse_id)
```

### Pattern 3 — Structured Error Envelopes

Return a well-formed `ERROR` envelope rather than raising exceptions from `execute()`:

```python
async def execute(self, envelope: MessageEnvelope) -> MessageEnvelope:
    try:
        result = await self._do_work(envelope)
        return MessageEnvelope(
            id=str(uuid.uuid4()),
            source=envelope.target,
            target=envelope.source,
            type="RESULT",
            payload=result,
            context_hash=envelope.context_hash,
            eu_budget=0.0,
        )
    except Exception as exc:
        return MessageEnvelope(
            id=str(uuid.uuid4()),
            source=envelope.target,
            target=envelope.source,
            type="ERROR",
            payload={"error": str(exc), "envelope_id": envelope.id},
            context_hash=envelope.context_hash,
            eu_budget=0.0,
        )
```

### Pattern 4 — Memory Read-Through Cache

Use WM as a fast read-through cache in front of LTM:

```python
from organs.D-Memory.organs.holo_memory import HoloMemory

mem = HoloMemory()

def get_cached(key: str, loader_fn, ttl: float = 300.0) -> str:
    """Read from WM; on miss call loader_fn and cache result."""
    value = mem.read(key)
    if value is None:
        value = loader_fn()
        mem.write(key, value, importance=0.6, ttl=ttl)
    return value
```

### Pattern 5 — Permission Check Before State Mutation

Always gate state-mutating operations through `ImmunityGuard`:

```python
from organs.D-Immunity.organs.immunity_guard import ImmunityGuard

guard = ImmunityGuard()

def safe_write(agent_id: str, key: str, value: str) -> bool:
    resource = f"bos://organs/D-Memory/holo_memory/write?key={key}"
    if not guard.check_permission(
        subject=f"agent:{agent_id}",
        action="write",
        resource=resource,
    ):
        guard.log_threat(
            source=f"agent:{agent_id}",
            action="unauthorized_write",
            severity=2,
        )
        return False
    mem.write(key, value)
    return True
```

### Pattern 6 — Tracing Across Organ Calls

When your worker calls another organ, always spawn a child BOS-URI to propagate the trace:

```python
from nucleus.interfaces.bos_uri import BOSUri

async def execute(self, envelope: MessageEnvelope) -> MessageEnvelope:
    uri = BOSUri.parse(envelope.target)

    # Child span for memory read
    mem_uri = uri.spawn_child(
        new_domain="organs/D-Memory",
        new_resource="holo_memory",
        new_action="read",
    )
    # ... use mem_uri.trace_id in downstream calls ...
```

---

## Troubleshooting

### `ValueError: Invalid envelope type 'xyz'`

**Cause:** You passed a message type not in `VALID_TYPES`.

**Fix:** Use one of `COMMAND`, `EVENT`, `RECEIPT`, `RESULT`, `ERROR`, `task`, `query`,
`response`, `broadcast`, `heartbeat`.

```python
from nucleus.interfaces.synapse import VALID_TYPES
print(VALID_TYPES)  # see all valid values
```

---

### Worker never receives tasks after registration

**Cause 1:** Heartbeat not sent — registry marks worker `OFFLINE`.

**Fix:** Call `registry.update_heartbeat(synapse_id)` at least once every
`synapse.health_check_interval_s` seconds (default 60 s).

**Cause 2:** Worker's `accept()` always returns `REJECTED`.

**Fix:** Add logging to `accept()` and inspect the rejection reason:

```python
def accept(self, envelope):
    receipt = self._compute_receipt(envelope)
    if receipt.status == "REJECTED":
        print(f"REJECTED: {receipt.reason}")
    return receipt
```

---

### Circuit breaker tripped — router skips my worker

**Cause:** 5 consecutive `execute()` calls returned `ERROR` envelopes or raised exceptions.

**Fix:**
1. Check `router.get_routing_stats()` for circuit breaker states.
2. Fix the root cause in `execute()`.
3. Wait 30 s for the breaker to enter HALF-OPEN, or restart the worker to reset.

```python
stats = router.get_routing_stats()
for sid, cb in stats["circuit_breakers"].items():
    print(sid, cb["state"])  # OPEN / CLOSED / HALF_OPEN
```

---

### `EntityNotFoundError` from the registry

**Cause:** A `synapse_id` or `worker_id` doesn't exist (wrong ID, unregistered, or DB wiped).

**Fix:** Check the registered ID:

```python
workers = registry.list_synapses()
for w in workers:
    print(w["synapse_id"], w["worker_id"])
```

---

### `QueueFullError` when submitting tasks

**Cause:** `ExecutionScheduler` queue is at capacity and the task priority is `LOW` or `IDLE`.

**Fix:** Either raise task priority or wait for the queue to drain:

```python
from organs.D-Execution.organs.execution_scheduler import TaskPriority

# Use NORMAL or higher for important tasks
task_id = scheduler.submit_task(
    agent_id="agent:me",
    command="python3 analyse.py",
    context={},
    priority=TaskPriority.HIGH,
)
```

---

### Memory `read()` returns `None` for a key I just wrote

**Cause 1:** WM TTL has expired (default 3600 s).

**Fix:** Use a longer TTL or `consolidate()` to promote to LTM.

**Cause 2:** Different `HoloMemory` instance with different `db_path`.

**Fix:** Use the singleton pattern or ensure all callers share the same `db_path`.

---

### Organ stuck in `INITIALIZING` state

**Cause:** The organ's `__init__` raised an exception that was swallowed by the incubator.

**Fix:** Check `incubator.health_check(organ_id)` for error details:

```python
report = incubator.health_check("my_organ")
print(report.get("error"))
print(report.get("state"))
```

---

*For architectural questions, consult `docs/20-architecture/` and `SOUL.md`.*

---

## Contributing

We welcome contributions of all kinds — new organs, bug fixes, test coverage improvements,
and documentation updates.

### Workflow

1. **Fork & branch** — branch name should follow `feat/<ticket>-short-description`
2. **TDD first** — write failing tests before implementing
3. **Governance frontmatter** — every new `.py` file must include YAML frontmatter (Type,
   Status, Version, Owner, Summary)
4. **Run the full suite** before opening a PR:
   ```bash
   python3 -m pytest tests/ organs/*/tests/ -v --override-ini="addopts="
   ```
5. **Open a PR** — title format: `feat(MODULE): description` or `fix(MODULE): description`

### Code Style

- PEP 8 with 4-space indentation
- Type hints on all public functions
- Docstrings on all public classes and methods
- No `print()` in library code — use structured logging or the `ui` helpers

### Governance Frontmatter Template

Every `.py` file in this repo must begin with:

```python
"""
---
Type: Tool | Infrastructure | Organ | Interface | Test
Status: ACTIVE | DRAFT | DEPRECATED
Version: 1.0.0
Owner: "@YourHandle"
Layer: L0-L7
Summary: One sentence describing this module.
---
"""
```

### See also

- [`CONTRIBUTING.md`](CONTRIBUTING.md) — full contributor guidelines, PR checklist, and governance rules
- [`docs/20-architecture/`](20-architecture/) — architectural decision records
- [`SOUL.md`](../SOUL.md) — guiding principles and vision
