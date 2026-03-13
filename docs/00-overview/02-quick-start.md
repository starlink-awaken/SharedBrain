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



# B-OS Quickstart

> Get up and running with SharedBrain B-OS in 5 minutes.

**Prerequisites:** Python 3.13+, the repo cloned and core dependencies installed.

```bash
cd "$(git rev-parse --show-toplevel)"  # or: cd /path/to/SharedBrain
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements/core.txt
```

---

## Fast Path: First Successful Run

If your goal is "prove the product is alive" rather than "learn the internals", start here.

### Step 1: Run the onboarding wizard

```bash
bin/bos init
```

Expected outcome:
- B-OS prints a welcome banner
- detects domains / roles / plugins in the repo
- runs an inline health check
- writes an initialization marker under `config/.bos_initialized`

### Step 2: Inspect the system without a daemon

```bash
bin/bos status
bin/bos health --verbose
```

Expected outcome:
- `bin/bos status` shows the offline system dashboard
- `bin/bos health --verbose` confirms local CLI dependencies and whether daemon-backed paths are reachable

### Step 3: Start daemon-backed workflows

**Recommended: One-click daemon start**

```bash
bin/bos daemon start
```

Expected outcome:
- The daemon automatically configures PYTHONPATH
- Starts on `http://127.0.0.1:7420`
- Prints startup confirmation with port info

**Alternative: Manual daemon start**

If you need more control, you can start the daemon manually:

```bash
PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" \
uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420
```

Then verify the RPC path:

```bash
bin/bos task list
```

Expected outcome:
- the daemon binds to `http://127.0.0.1:7420`
- `bin/bos task list` returns a valid task view

### What this proves

- the repo is installed correctly
- the local CLI works
- the RPC daemon can be started with `bos daemon start`

---

## Advanced Build-From-Scratch Examples

The rest of this guide is for developers who want to understand the internal building blocks.

## What You'll Build

| Task | Time | What You Learn |
|------|------|----------------|
| [Task 1](#task-1--hello-world-through-the-synapse-mesh) | ~2 min | Envelopes, registry, router, receipts |
| [Task 2](#task-2--create-a-simple-organ) | ~2 min | Organ structure, HoloMemory, OrganIncubator |
| [Task 3](#task-3--query-d-memory-with-the-unified-api) | ~1 min | MemoryGateway, token-based access, semantic search |

---

## Task 1 — Hello World Through the Synapse Mesh

Send a `task` envelope through the routing mesh and receive a `RESULT` back.

### What happens under the hood

1. You implement `ISynapseWorker` — the mesh contract.
2. Register the worker with `SynapseRegistry`.
3. Build a `MessageEnvelope` addressed to the worker.
4. Let `SynapseRouter` select and dispatch to it.
5. The worker's `execute()` returns a result envelope.

### Complete code — run this as `quickstart_task1.py`

```python
#!/usr/bin/env python3
"""
Task 1: Hello World through the Synapse mesh.
Run with: python quickstart_task1.py
"""
import asyncio
import time
import uuid

from nucleus.interfaces.synapse import (
    ISynapseWorker, AgentCard, Receipt, MessageEnvelope, VALID_TYPES
)
from nucleus.Z_Microkernel.mesh.synapse.registry import get_synapse_registry
from nucleus.Z_Microkernel.mesh.synapse.router import SynapseRouter, RoutingStrategy


# ── 1. Implement a minimal worker ──────────────────────────────────────────

class HelloWorker(ISynapseWorker):
    """A worker that echoes a greeting back to the sender."""

    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=["greet"],
            cost_class="cheap",
            mode="async",
            max_eu_budget=10.0,
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        capable = "greet" in envelope.payload.get("task", "")
        return Receipt(
            envelope_id=envelope.id,
            status="ACCEPTED" if capable else "REJECTED",
            timestamp=time.time(),
            reason="" if capable else "Not a greet task",
            estimated_eu=1.0,
        )

    def heartbeat(self) -> dict:
        return {"status": "healthy", "load": 0.0}

    async def execute(self, envelope: MessageEnvelope) -> MessageEnvelope:
        name = envelope.payload.get("name", "World")
        return MessageEnvelope(
            id=str(uuid.uuid4()),
            source=envelope.target,
            target=envelope.source,
            type="RESULT",
            payload={"greeting": f"Hello, {name}! — from HelloWorker"},
            context_hash=envelope.context_hash,
            eu_budget=0.0,
        )


# ── 2. Register the worker ─────────────────────────────────────────────────

registry = get_synapse_registry()
worker = HelloWorker()
synapse_id = registry.register(worker, worker_id="hello-worker-01")
print(f"✅ Worker registered: {synapse_id}")


# ── 3. Build an envelope ───────────────────────────────────────────────────

envelope = MessageEnvelope(
    id=str(uuid.uuid4()),
    source="bos://quickstart/sender/run",
    target="bos://workers/hello-worker/run",
    type="task",
    payload={"task": "greet", "name": "B-OS Developer"},
    context_hash="sha256:quickstart",
    eu_budget=5.0,
    ttl=60,
)
print(f"📨 Envelope {envelope.id[:8]}… built")


# ── 4. Route the envelope ──────────────────────────────────────────────────

router = SynapseRouter(registry=registry)
success, result = router.route(
    envelope,
    task_type="greet",
    strategy=RoutingStrategy.COST_OPTIMIZED,
)

if success:
    print(f"🎉 Result: {result}")
else:
    print(f"❌ Routing failed: {result}")


# ── 5. Direct async dispatch (alternative) ────────────────────────────────

async def direct_dispatch():
    receipt = worker.accept(envelope)
    print(f"\n📋 Receipt status : {receipt.status}")
    print(f"   Estimated EU   : {receipt.estimated_eu}")

    if receipt.status == "ACCEPTED":
        result_env = await worker.execute(envelope)
        print(f"   Response type  : {result_env.type}")
        print(f"   Greeting       : {result_env.payload['greeting']}")

asyncio.run(direct_dispatch())


# ── 6. Clean up ────────────────────────────────────────────────────────────

registry.unregister(synapse_id)
print("\n🧹 Worker deregistered — done!")
```

### Expected output

```
✅ Worker registered: hello-worker-01
📨 Envelope a1b2c3d4… built
🎉 Result: {'greeting': 'Hello, B-OS Developer! — from HelloWorker', ...}

📋 Receipt status : ACCEPTED
   Estimated EU   : 1.0
   Response type  : RESULT
   Greeting       : Hello, B-OS Developer! — from HelloWorker

🧹 Worker deregistered — done!
```

---

## Task 2 — Create a Simple Organ

Build a tiny `NotepadOrgan` — an organ that stores and retrieves short text notes — and
wire it up through `OrganIncubator`.

### What happens under the hood

1. Write a class with `write_note()` and `read_note()` methods.
2. Register the class with `OrganIncubator`.
3. `incubate()` instantiates and starts it, tracking state as `RUNNING`.
4. Use the live instance just like any Python object.
5. Call `health_check()` and `dispose()` for lifecycle management.

### Complete code — run this as `quickstart_task2.py`

```python
#!/usr/bin/env python3
"""
Task 2: Create a simple organ and manage it with OrganIncubator.
Run with: python quickstart_task2.py
"""
import sqlite3
import uuid
from pathlib import Path

from organs.D_Genesis.organs.organ_incubator import OrganIncubator, OrganState


# ── 1. Define the organ class ──────────────────────────────────────────────

class NotepadOrgan:
    """
    A minimal organ that persists short text notes to SQLite.
    """

    def __init__(self, db_path: str | None = None):
        path = db_path or str(Path.home() / ".bos" / "notepad.db")
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id    TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                body  TEXT NOT NULL
            )
        """)
        self._conn.commit()
        print(f"   NotepadOrgan initialised at {path}")

    def write_note(self, title: str, body: str) -> str:
        """Store a note; returns its generated ID."""
        note_id = str(uuid.uuid4())[:8]
        self._conn.execute(
            "INSERT INTO notes (id, title, body) VALUES (?,?,?)",
            (note_id, title, body),
        )
        self._conn.commit()
        return note_id

    def read_note(self, note_id: str) -> dict | None:
        """Return a note by ID, or None if not found."""
        row = self._conn.execute(
            "SELECT id, title, body FROM notes WHERE id = ?",
            (note_id,),
        ).fetchone()
        return {"id": row[0], "title": row[1], "body": row[2]} if row else None

    def list_notes(self) -> list[dict]:
        """Return all notes."""
        rows = self._conn.execute(
            "SELECT id, title, body FROM notes ORDER BY rowid DESC"
        ).fetchall()
        return [{"id": r[0], "title": r[1], "body": r[2]} for r in rows]


# ── 2. Register and incubate ───────────────────────────────────────────────

incubator = OrganIncubator()

incubator.register(
    organ_id="notepad",
    organ_class=NotepadOrgan,
    metadata={
        "description": "Lightweight note storage organ",
        "version": "1.0.0",
    },
)
print("✅ NotepadOrgan class registered")

# Incubate (instantiates the class and marks it RUNNING)
notepad: NotepadOrgan = incubator.incubate("notepad")
state = incubator.get_status("notepad")
print(f"🏃 Organ state: {state}")   # OrganState.RUNNING


# ── 3. Use the live organ instance ─────────────────────────────────────────

note_id_1 = notepad.write_note(
    title="B-OS First Impressions",
    body="The Synapse mesh makes routing elegant. Love the EU budget concept.",
)
note_id_2 = notepad.write_note(
    title="D-Logging Organ",
    body="Implement the D-Logging organ next.",
)
print(f"\n📝 Wrote note 1: {note_id_1}")
print(f"📝 Wrote note 2: {note_id_2}")

# Read back
note = notepad.read_note(note_id_1)
print(f"\n📖 Read back note 1:")
print(f"   Title : {note['title']}")
print(f"   Body  : {note['body']}")

# List all
all_notes = notepad.list_notes()
print(f"\n📚 Total notes stored: {len(all_notes)}")
for n in all_notes:
    print(f"   [{n['id']}] {n['title']}")


# ── 4. Health check ────────────────────────────────────────────────────────

health = incubator.health_check("notepad")
print(f"\n🩺 Health check: {health}")

# List all organs managed by this incubator
for organ_info in incubator.list_organs():
    print(f"   Organ: {organ_info['organ_id']} — {organ_info.get('state', 'unknown')}")


# ── 5. Dispose ─────────────────────────────────────────────────────────────

incubator.dispose("notepad")
final_state = incubator.get_status("notepad")
print(f"\n🧹 Disposed. Final state: {final_state}")   # OrganState.DISPOSED
```

### Expected output

```
   NotepadOrgan initialised at ~/.bos/notepad.db
✅ NotepadOrgan class registered
🏃 Organ state: OrganState.RUNNING

📝 Wrote note 1: a1b2c3d4
📝 Wrote note 2: e5f6a7b8

📖 Read back note 1:
   Title : B-OS First Impressions
   Body  : The Synapse mesh makes routing elegant. Love the EU budget concept.

📚 Total notes stored: 2
   [e5f6a7b8] D-Logging Organ
   [a1b2c3d4] B-OS First Impressions

🩺 Health check: {'organ_id': 'notepad', 'state': 'RUNNING', ...}
   Organ: notepad — RUNNING

🧹 Disposed. Final state: OrganState.DISPOSED
```

---

## Task 3 — Query D-Memory with the Unified API

Use `HoloMemory` directly for low-latency reads/writes, then use `MemoryGateway` for
token-controlled access — the pattern external agents must follow.

### What happens under the hood

1. `HoloMemory.write()` stores to Working Memory (hot tier, TTL-based).
2. `HoloMemory.consolidate()` promotes an entry to Long-Term Memory (persistent).
3. `keyword_search()` and `semantic_search()` query across both tiers.
4. `MemoryGateway.issue_access_pass()` mints a bearer token.
5. External reads/writes flow through the gateway, not directly to HoloMemory.

### Complete code — run this as `quickstart_task3.py`

```python
#!/usr/bin/env python3
"""
Task 3: Query D-Memory with the unified API.
Run with: python quickstart_task3.py
"""
from organs.D_Memory.organs.holo_memory import HoloMemory
from organs.D_Memory.organs.memory_gateway import MemoryGateway


# ── 1. Direct HoloMemory access ────────────────────────────────────────────

mem = HoloMemory()

# Write some working-memory entries
mem.write(
    key="project:bos:status",
    value="Active development — microkernel mesh stable",
    importance=0.9,
    ttl=7200.0,
    tags=["project", "status"],
)
mem.write(
    key="project:bos:next_milestone",
    value="Complete D-Logging organ and integration tests",
    importance=0.8,
    ttl=3600.0,
    tags=["project", "milestone"],
)
mem.write(
    key="agent:planner:last_decision",
    value="Prioritise D-Immunity audit enhancements",
    importance=0.7,
    ttl=1800.0,
)
print("✅ Three WM entries written")

# Read back WM-first
status = mem.read("project:bos:status")
print(f"\n📖 project:bos:status  → {status}")

milestone = mem.read("project:bos:next_milestone")
print(f"📖 next_milestone      → {milestone}")

# Keyword search
print("\n🔍 Keyword search: 'project milestone'")
kw_results = mem.keyword_search("project milestone", limit=5)
for r in kw_results:
    print(f"   [{r.get('key')}] score={r.get('score', 'n/a')}")

# Semantic search (requires embedding model configured)
print("\n🧠 Semantic search: 'what is the current project status?'")
sem_results = mem.semantic_search("what is the current project status?", limit=3)
if sem_results:
    for r in sem_results:
        print(f"   [{r.get('key')}] similarity={r.get('score', 'n/a'):.3f}")
else:
    print("   (No embedding model configured — semantic search skipped)")

# Consolidate important entry to LTM
consolidated = mem.consolidate("project:bos:status")
print(f"\n💾 Consolidated to LTM: {consolidated}")

# Extract facts from raw text
fact_count = mem.extract_and_store_facts(
    source_text=(
        "The B-OS platform reached version 5.4 on 2025-01-15. "
        "The Synapse mesh supports ten message types and four routing strategies."
    ),
    source_uri="bos://docs/quickstart/facts",
)
print(f"🧩 Facts extracted and stored: {fact_count}")

# Memory statistics
stats = mem.get_stats()
print(f"\n📊 Memory stats: {stats}")


# ── 2. Token-gated access via MemoryGateway ────────────────────────────────

print("\n" + "─" * 60)
print("MemoryGateway — token-controlled access")
print("─" * 60)

gateway = MemoryGateway()

# Issue access token to an external agent
token_id, token = gateway.issue_access_pass(
    worker_id="agent:external-planner-01",
    role="read_write",
)
print(f"\n🎫 Token issued:  id={token_id[:8]}…  token={token[:16]}…")

# Write through gateway
written_key = gateway.write_memory(
    uri="bos://organs/D-Memory/holo_memory/write",
    token=token,
    content="External planner noted: increase EU budget ceiling for batch jobs.",
)
print(f"📝 Wrote via gateway: key={written_key}")

# Read through gateway
records = gateway.read_memory(
    uri="bos://organs/D-Memory/holo_memory/read",
    token=token,
    limit=3,
)
print(f"📚 Read via gateway: {len(records)} records returned")
for rec in records:
    print(f"   {rec.get('key', rec)}")

# Revoke token when done
revoked = gateway.revoke_token(token)
print(f"\n🔒 Token revoked: {revoked}")

# Attempt to use revoked token — should fail
try:
    gateway.read_memory(
        uri="bos://organs/D-Memory/holo_memory/read",
        token=token,
        limit=1,
    )
    print("⚠️  Read succeeded after revoke — check gateway implementation")
except Exception as e:
    print(f"✅ Revoked token correctly rejected: {type(e).__name__}")


# ── 3. Garbage collection ─────────────────────────────────────────────────

gc_stats = mem.run_gc()
print(f"\n🗑️  GC run: {gc_stats}")

print("\n🎉 Task 3 complete — D-Memory API mastered!")
```

### Expected output

```
✅ Three WM entries written

📖 project:bos:status  → Active development — microkernel mesh stable
📖 next_milestone      → Complete D-Logging organ and integration tests

🔍 Keyword search: 'project milestone'
   [project:bos:next_milestone] score=0.92
   [project:bos:status] score=0.87

🧠 Semantic search: 'what is the current project status?'
   [project:bos:status] similarity=0.941
   [project:bos:next_milestone] similarity=0.812

💾 Consolidated to LTM: True
🧩 Facts extracted and stored: 2

📊 Memory stats: {'wm_count': 3, 'ltm_count': 1, ...}

────────────────────────────────────────────────────────────
MemoryGateway — token-controlled access
────────────────────────────────────────────────────────────

🎫 Token issued:  id=a1b2c3d4…  token=eyJhbGciOiJIUz…
📝 Wrote via gateway: key=agent:external-planner-01:note
📚 Read via gateway: 3 records returned
   project:bos:status
   project:bos:next_milestone
   agent:external-planner-01:note

🔒 Token revoked: True
✅ Revoked token correctly rejected: PermissionError

🗑️  GC run: {'expired_removed': 0, 'tombstones_cleared': 0}

🎉 Task 3 complete — D-Memory API mastered!
```

---

## What's Next?

| Goal | Where to look |
|------|--------------|
| Full API reference | [`docs/API_REFERENCE.md`](API_REFERENCE.md) |
| In-depth developer guide | [`docs/DEVELOPER_GUIDE.md`](DEVELOPER_GUIDE.md) |
| Architecture diagrams | [`docs/20-architecture/`](20-architecture/) |
| CLI tool reference | [`docs/CLI_GUIDE.md`](CLI_GUIDE.md) |
| Contributing guidelines | [`CONTRIBUTING.md`](../CONTRIBUTING.md) |
| System soul / mission | [`SOUL.md`](../SOUL.md) |

### Suggested Exploration Order

1. **Read** `SOUL.md` — understand what B-OS is trying to become.
2. **Study** `docs/20-architecture/` — see how the Seven Chakras fit together.
3. **Implement** a real organ that solves a problem you have.
4. **Write tests first** — TDD is non-negotiable in B-OS.
5. **Submit a PR** — see `CONTRIBUTING.md` for standards.

---

## Troubleshooting

Run `bin/bos doctor` first — it checks 21 system conditions and prints a fix hint for each failure.
The sub-sections below cover the most common troubleshooting scenarios you will encounter after a
fresh clone or after making changes.

---

### Troubleshoot 1 — Daemon fails to start

**Symptom:** `bos daemon start` hangs, times out, or immediately exits with:

If daemon won't start, run `bin/bos doctor` first.

```
Connection refused
```
or
```
daemon already running
```

**Diagnosis:**
```bash
bin/bos doctor            # 21-point self-check with fix hints
tail -50 logs/bos.log     # inspect last daemon log entries
pgrep -a -f uvicorn       # check whether a stale daemon process is alive
```

**Fix:**
```bash
bin/bos daemon stop       # gracefully stop any running instance
bin/bos daemon start      # re-launch
bin/bos health            # confirm API responds on port 7420
```

If `bos daemon stop` itself times out, forcibly terminate the stale uvicorn process:
```bash
pkill -f 'uvicorn bos_daemon'
bin/bos daemon start
```

---

### Troubleshoot 2 — Port already in use (7420 / 8080 / 7421)

**Symptom:**

```
OSError: [Errno 48] Address already in use
```

**Diagnosis:**
```bash
lsof -i :7420    # identify what holds the API port
lsof -i :7421    # MCP SSE port
lsof -i :8080    # gateway / admin port (if applicable)
```

**Fix — stop the conflicting process** (use the PID shown by `lsof -i :7420`),
then restart the daemon:
```bash
bin/bos daemon stop
bin/bos daemon start
```

**Fix — use an alternate port via environment variable:**
```bash
export BOS_API_PORT=7430          # API daemon
export BOS_MCP_SSE_PORT=7431      # MCP server
bin/bos daemon start
```

Add those exports to `~/.bashrc` or `~/.zshenv` to make them permanent.

---

### Troubleshoot 3 — Import errors after fresh clone (`ModuleNotFoundError`)

**Symptom:**

```
ModuleNotFoundError: No module named 'organs'
ModuleNotFoundError: No module named 'fastapi'
```

**Diagnosis:** The package is not installed in development mode, or the Z-Spore symlinks are broken.
```bash
pip show bos-nucleus 2>&1 | head -5    # check editable install
ls -la nucleus/Z_*                     # verify Z-Spore symlinks exist
python3 -c "import organs; print(organs.__file__)"
```

**Fix:**
```bash
pip install -e .                        # installs package in editable mode
pip install -r requirements/core.txt   # ensure all dependencies present
source .venv/bin/activate              # activate venv if not already active
bin/bos doctor                         # re-run 21-point check
```

If symlinks under `nucleus/Z_*` are broken or missing, re-run init:
```bash
bin/bos init
```

---

### Troubleshoot 4 — `bos doctor` reports check failures

**Symptom:** One or more checks print `[FAIL]` or `[WARN]`:

```
[FAIL] daemon: not reachable on port 7420
[FAIL] config: missing required key 'nucleus.layer_enforcement'
```

**Diagnosis:**
```bash
bin/bos doctor --verbose      # full details + stack traces
bin/bos daemon status         # confirms whether daemon process is alive
tail -100 logs/bos.log        # look for startup crash reason
```

**Fix — daemon not reachable:**
```bash
bin/bos daemon stop && bin/bos daemon start
bin/bos doctor
```

**Fix — config key missing:**
```bash
ls config/                              # inspect available config files
cat config/bos_config.yaml             # find the offending section
bin/bos init                           # regenerates defaults if file is absent
```

After each fix, re-run `bin/bos doctor` until all checks pass.

---

### Troubleshoot 5 — Tests failing after code changes

**Symptom:** `pytest` exits non-zero with failures in `tests/unit/`:

```
FAILED tests/unit/nucleus/test_layer_enforcement.py::test_cross_layer_import
ImportError: nucleus layer violation — direct organ import not allowed
```

**Diagnosis:**
```bash
pytest tests/unit/nucleus/test_layer_enforcement.py -v   # isolate layer violations
pytest tests/ -x --tb=short                              # stop on first failure, compact trace
grep -rn 'sys.path.insert' nucleus/ organs/              # detect forbidden path mutations
```

**Fix:**
- Never add `sys.path.insert(...)` outside the `Z-Spore` bootstrap file.
- Use underscore-aliased imports where the layer enforcer requires them:
  ```python
  # correct — alias-gated import
  from nucleus.Z_Microkernel import _some_module as _some_module
  # wrong — direct cross-layer import
  from organs.D_Memory import core
  ```
- Re-install in editable mode if test collection itself fails:
  ```bash
  pip install -e .
  pytest tests/unit/ -v
  ```

---

### Troubleshoot 6 — MCP server unreachable (port 7421)

**Symptom:** External agents (Claude Desktop, Cursor, etc.) cannot connect to the MCP endpoint:

```
Connection refused: 127.0.0.1:7421
SSE stream not available
```

**Diagnosis:**
```bash
bin/bos doctor            # check mcp row in the health table
lsof -i :7421             # confirm whether anything is listening
echo $BOS_MCP_SSE_PORT    # verify env var (default: 7421)
```

**Fix:**
```bash
bin/bos mcp start                 # start the MCP SSE server explicitly
bin/bos doctor                    # confirm mcp check now passes
```

If the port is bound to a stale process, stop the daemon and restart MCP:
```bash
bin/bos daemon stop
bin/bos mcp start
```

To use a non-default port:
```bash
export BOS_MCP_SSE_PORT=7431
bin/bos mcp start
```

Update any client configuration (e.g. `~/.config/claude/claude_desktop_config.json`) to match the new port.

---

*Happy building. The mesh is waiting for your workers.*
