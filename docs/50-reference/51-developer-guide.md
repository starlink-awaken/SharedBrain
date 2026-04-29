---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: Developer reference guide for extending, deploying, and maintaining SharedBrain B-OS.
Tags:
- reference
- developer
- setup
- workflows
---

## 0. 形式化摘要 ≝

```logic
Document(DeveloperGuide) :
    Define(Goal)    : 为工程师提供稳定的开发、扩展与维护参考
    Define(Scope)   : 安装、开发工作流、架构规则与常见工程入口
□ (Developer_Guide_Useful ↔ Engineers_can_start_work_with_verified_expectations)
Constraint: "[!!] Developer guide must stay aligned with canonical repo commands and structure"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当开发者需要较稳定的工程实践说明时，优先使用本页而不是临时计划文档。
>
> **使用时机**:
> 1. 新开发者准备开始编码时
> 2. 需要查标准开发工作流时
>
> **禁止行为**:
> - 不要把历史脚本或弃用路径写成开发标准

# SharedBrain B-OS Developer Guide

> For engineers extending, deploying, or maintaining the B-OS platform.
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
## Troubleshooting

### `ValueError: Invalid envelope type 'xyz'`

**Cause:** You passed a message type not in `VALID_TYPES`.

**Fix:** Use one of `COMMAND`, `EVENT`, `RECEIPT`, `RESULT`, `ERROR`, `task`, `query`,
`response`, `broadcast`, `heartbeat`.

```python
from nucleus.interfaces.synapse import VALID_TYPES
print(VALID_TYPES)  # see all valid values
```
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
### Organ stuck in `INITIALIZING` state

**Cause:** The organ's `__init__` raised an exception that was swallowed by the incubator.

**Fix:** Check `incubator.health_check(organ_id)` for error details:

```python
report = incubator.health_check("my_organ")
print(report.get("error"))
print(report.get("state"))
```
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
""""""
```

### See also

- [`CONTRIBUTING.md`](CONTRIBUTING.md) — full contributor guidelines, PR checklist, and governance rules
- [`docs/20-architecture/`](20-architecture/) — architectural decision records
- [`docs/archive/root_cleanup_20260428/SOUL.md`](../docs/archive/root_cleanup_20260428/SOUL.md) — guiding principles and vision
