---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# CLI Command Reference

> **Binary**: `bin/bos` or `python3 -m bin.bos_cli.main`
> **Offline commands available**: Yes — `status`, `health`, `init`, `task list`, `memory query` work without the daemon
> **Daemon-backed workflows**: start with `PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420`
> **Daemon URL**: `http://127.0.0.1:7420` (override with `BOS_DAEMON_URL`)

Only daemon-backed commands communicate with the running B-OS Daemon via HTTP. If the daemon is
not running, those commands fail with a structured connection error and a startup hint.

---

## Global Usage

```
bin/bos <command> [subcommand] [options]
bin/bos --help
```

---

## Command Overview

| Command | Description |
|---|---|
| `status` | Display holistic system health (offline) |
| `health` | Verify local CLI readiness and optional daemon reachability (offline-first) |
| `dashboard` | Launch interactive live TUI dashboard |
| `possess` | Load an agent soul and attach a role |
| `call` | Make a direct BOS-URI call to any subsystem |
| `task submit` | Submit a new intent to the swarm |
| `task list` | List all active and recent tasks |
| `task status` | Get status of a specific task |
| `memory query` | Query the FactGraph knowledge graph |
| `swarm radar` | Show active workers and EU usage (local) |
| `swarm nodes` | List discovered P2P nodes (global) |

## Command Availability Matrix

| Command | Offline | Daemon Required |
|---|---|---|
| `status` | Yes | No |
| `health` | Yes | No |
| `init` | Yes | No |
| `task list` | Yes | No |
| `memory query` | Yes | No |
| `call` | No | Yes |
| `task submit` | No | Yes |
| `task status` | No | Yes |
| `swarm radar` | No | Yes |
| `swarm nodes` | No | Yes |

---

## bos status

**Description**: Shows the global B-OS health dashboard. This command is offline-capable and
does not require the RPC daemon.

**Usage**:
```
bin/bos status
```

**Options**: None.

**Example**:
```bash
bin/bos status
```

**Output**:
```
────────────────────────────── B-OS System Status ──────────────────────────────
══════════════════════════════════════
Health:      ⚠️ DEGRADED
Domains:     10/10 active
Uptime:      running
Tests:       unverified (448 files discovered)
```

## bos health

**Description**: Verifies local CLI dependencies and configuration without requiring the daemon.
With `--verbose`, also reports whether daemon-backed workflows are currently reachable.

**Usage**:
```
bin/bos health [--verbose]
```

**Examples**:
```bash
bin/bos health
bin/bos health --verbose
```

---

## bos dashboard

**Description**: Launches a full-screen live TUI (terminal UI) dashboard that auto-refreshes
every second, showing system status on the left and the swarm worker radar on the right.

**Usage**:
```
bin/bos dashboard
```

**Options**: None. Press `Ctrl+C` to exit.

**Example**:
```bash
bin/bos dashboard
```

**Output** (full-screen, refreshes at 1 Hz):
```
┌─ SharedBrain B-OS Holographic Dashboard ─ System: ACTIVE ─ 14:32:07 ─┐
│ Subsystems          │ Swarm Radar                                      │
│ ● D-Execution: ACTIVE│ 🤖 @Sisyphus [ACTIVE]                          │
│ ● D-Economy: ACTIVE │    EU: ████████░░░░░░░░ 8.2/20.0                │
│ ● D-Memory: ACTIVE  │ 🤖 @Kiro [ACTIVE]                               │
│ ● D-Immunity: ACTIVE│    EU: ████░░░░░░░░░░░░ 4.1/20.0                │
└─────────────────────┴──────────────────────────────────────────────────┘
```

---

## bos possess

**Description**: Loads a soul YAML file and creates an agent session in the running daemon,
assigning a named role to the current session. The session ID is saved to `.bos_session` in
the current directory for subsequent calls.

**Usage**:
```
bin/bos possess <soul_path>
```

**Arguments**:

| Argument | Required | Description |
|---|---|---|
| `soul_path` | Yes | Path to the soul YAML file (e.g., from `nucleus/Z-Spore/archetypes/workers/`) |

**Example**:
```bash
# Possess the built-in Architect worker role
bin/bos possess nucleus/Z-Spore/archetypes/workers/cli_agents.yaml

# Possess a custom soul definition
bin/bos possess ~/.config/bos/my_soul.yaml
```

**Output on success**:
```
✅ [Possession] 成功附身角色: @Architect
🔑 会话 ID: sess_a3f7e2b1
```

**Soul file format** (minimal example):
```yaml
identity:
  role_id: "@MyWorker"
  persona: "A helpful coding assistant"
capabilities:
  - code_review
  - documentation
eu_budget: 50.0
```

---

## bos call

**Description**: Makes a direct call to any BOS-URI endpoint in the system. This is the
low-level escape hatch — use it to invoke any registered route in the microkernel without
going through a higher-level subcommand.

**Usage**:
```
bin/bos call <uri> [--payload <json_string>]
```

**Arguments**:

| Argument | Required | Description |
|---|---|---|
| `uri` | Yes | The BOS-URI to call (see URI patterns below) |
| `--payload` | No | JSON string to send as the request body |

**BOS-URI patterns**:

| Pattern | Description |
|---|---|
| `bos://execution/status` | Get D-Execution subsystem status |
| `bos://execution/swarm/radar` | Get active worker list |
| `bos://execution/intent/digest` | Submit an intent to orchestrator |
| `bos://execution/task/list` | List tasks |
| `bos://execution/task/status` | Get single task status |
| `bos://economy/ledger/balance` | Check EU balance |
| `bos://memory/fact_graph/query` | Query FactGraph |
| `bos://agent/{agent_id}/start` | Start a specific agent |
| `bos://tool/{tool_id}/run` | Run a registered tool |
| `bos://{node_id}/{domain}/{action}` | Cross-node call |

**Examples**:
```bash
# Check economy ledger balance (no payload needed)
bin/bos call bos://economy/ledger/balance

# Query the FactGraph with a JSON payload
bin/bos call bos://memory/fact_graph/query \
  --payload '{"entity": "D-Execution", "depth": 2}'

# Submit an intent directly via URI
bin/bos call bos://execution/intent/digest \
  --payload '{"goal": "Write unit tests for the URI router"}'

# Start a specific agent
bin/bos call bos://agent/@Sisyphus/start
```

**Output**: Raw JSON response from the subsystem, pretty-printed:
```json
{
  "status": "success",
  "data": {
    "balance": 1240.5,
    "currency": "EU",
    "last_updated": "2026-03-07T14:32:01Z"
  }
}
```

---

## bos task

Task management commands for submitting and tracking work given to the swarm.

---

### bos task submit

**Description**: Submits a new intent to the Z-Microkernel for orchestration by the swarm.
You can provide the intent as inline text or as a structured YAML/JSON file. The command
prompts for confirmation before sending.

**Usage**:
```
bin/bos task submit [--intent <text>] [--file <path>]
```

**Options**:

| Option | Short | Description |
|---|---|---|
| `--intent` | `-i` | Natural language intent string |
| `--file` | `-f` | Path to YAML or JSON intent file |

*Exactly one of `--intent` or `--file` must be provided.*

**Examples**:
```bash
# Inline text intent
bin/bos task submit --intent "Refactor the URI router for better error handling"

# From a YAML intent file
bin/bos task submit --file examples/intent_refactor.yaml

# Short form
bin/bos task submit -i "Add docstrings to all public functions in organs/"
```

**Intent YAML file format**:
```yaml
goal: "Refactor the URI router"
context:
  target_file: nucleus/Z_Microkernel/organs/uri_router.py
  requirements:
    - Add structured error types
    - Maintain backward compatibility
priority: high
max_workers: 2
```

**Output on success**:
```
📄 Intent Payload:
goal: Refactor the URI router for better error handling

? Do you want to submit this intent to the Swarm? [y/N]: y
✅ Intent accepted! Task ID: task_b8e3a1f2
```

---

### bos task list

**Description**: Lists all currently active and recently completed tasks tracked by the
D-Execution domain. This command is offline-capable and falls back to local task state.

**Usage**:
```
bin/bos task list
```

**Options**: None.

**Example**:
```bash
bin/bos task list
```

**Output**:
```
┌──────────────────────┬───────────┬──────────────────┬──────────┐
│ Task ID              │ Status    │ Phase            │ Progress │
├──────────────────────┼───────────┼──────────────────┼──────────┤
│ task_b8e3a1f2        │ RUNNING   │ Implementation   │ 45%      │
│ task_a4c2d9e1        │ COMPLETED │ Polishing        │ 100%     │
│ task_f7g3h2i1        │ PENDING   │ Anchoring        │ 0%       │
└──────────────────────┴───────────┴──────────────────┴──────────┘
```

---

### bos task status

**Description**: Shows the detailed status of a specific task, including its assigned worker,
current phase, progress bar, and any error messages.

**Usage**:
```
bin/bos task status <task_id>
```

**Arguments**:

| Argument | Required | Description |
|---|---|---|
| `task_id` | Yes | The task ID (from `task list` or `task submit` output) |

**Example**:
```bash
bin/bos task status task_b8e3a1f2
```

**Output**:
```
──────────────── Task Status: task_b8e3a1f2 ────────────────
Intent:   Refactor the URI router for better error handling
Phase:    Implementation
Worker:   @Sisyphus
Progress: [████████████████░░░░░░░░░░░░░░░░░░░░░░░░] 45%
```

**Symphony Protocol phases**:

| Phase | Description |
|---|---|
| `Anchoring` | Goal locked; context and constraints established |
| `Scaffolding` | Architecture and interface contracts defined |
| `Implementation` | Workers executing — writing code/data |
| `Polishing` | Self-review, tests, final convergence |
| `COMPLETED` | Deliverable committed to D-Memory |

---

## bos memory

Commands for querying the D-Memory FactGraph — the system's semantic knowledge store.

---

### bos memory query

**Description**: Traverses the FactGraph starting from a named entity and returns related
nodes and edges up to the specified depth. Results are displayed as a tree. This command is
offline-capable.

**Usage**:
```
bin/bos memory query <entity> [--depth <n>]
```

**Arguments**:

| Argument | Required | Description |
|---|---|---|
| `entity` | Yes | Name of the central entity to start from |
| `--depth` | No | Graph traversal depth (default: `1`, max recommended: `3`) |

**Examples**:
```bash
# Find everything directly connected to "SharedBrain"
bin/bos memory query "SharedBrain"

# Deeper traversal — find connections 2 hops away from D-Execution
bin/bos memory query "D-Execution" --depth 2

# Query a specific worker
bin/bos memory query "@Sisyphus"
```

**Output**:
```
──────────── FactGraph Subgraph: D-Execution ────────────
🧠 D-Execution
├── owns -> @Sisyphus
├── owns -> @Kiro
├── implements -> Symphony_Protocol
├── routes_via -> Z-Microkernel
└── depends_on -> Z-Spore/archetypes/workers/
```

---

## bos swarm

Commands for inspecting the distributed swarm — both local workers and remote P2P nodes.

---

### bos swarm radar

**Description**: Shows all active workers currently registered in the local swarm, including
their state, EU budget, consumption, and capabilities. Requires the daemon.

**Usage**:
```
bin/bos swarm radar
```

**Options**: None.

**Example**:
```bash
bin/bos swarm radar
```

**Output**:
```
┌────────────────┬────────┬───────────┬───────────────┬──────────────────────┐
│ Worker ID      │ State  │ EU Budget │ Consumed      │ Caps                 │
├────────────────┼────────┼───────────┼───────────────┼──────────────────────┤
│ @Sisyphus      │ ACTIVE │ 20.0      │ 8.2 (41.0%)   │ code, review, docs   │
│ @Kiro          │ ACTIVE │ 20.0      │ 4.1 (20.5%)   │ architecture, design │
│ @builtin_arch  │ IDLE   │ 10.0      │ 0.0 (0.0%)    │ planning             │
└────────────────┴────────┴───────────┴───────────────┴──────────────────────┘
```

**EU (Energy Units)**: The internal resource currency. Workers consume EU as they execute
tasks. Budget exhaustion triggers a graceful pause until replenished.

---

### bos swarm nodes

**Description**: Lists all remote B-OS nodes discovered via the D-Gateway P2P discovery
protocol. Shows connection info, soul verification status, and declared capabilities.

**Usage**:
```
bin/bos swarm nodes
```

**Options**: None. Requires `BOS_GATEWAY_URL` if the gateway runs on a non-default port
(default: `http://127.0.0.1:8080`).

**Example**:
```bash
bin/bos swarm nodes
```

**Output**:
```
┌──────────────────────┬──────────────────┬───────┬──────────────┬─────────────────────┐
│ Node ID              │ IP:Port          │ Status│ Soul Verified│ Capabilities        │
├──────────────────────┼──────────────────┼───────┼──────────────┼─────────────────────┤
│ node_macbook_prime   │ 192.168.1.10:7420│ ALIVE │ Yes          │ llm, code, memory   │
│ node_homelab_01      │ 192.168.1.20:7420│ ALIVE │ No           │ storage             │
└──────────────────────┴──────────────────┴───────┴──────────────┴─────────────────────┘
```

**Soul Verified**: `Yes` means the remote node presented a valid `BOS_CLUSTER_KEY` matching
your cluster. Unverified nodes are visible but cannot receive sensitive RPC calls.

---

## Environment Variables

| Variable | Default | Effect |
|---|---|---|
| `BOS_DAEMON_URL` | `http://127.0.0.1:7420` | Daemon address for all CLI commands |
| `BOS_GATEWAY_URL` | `http://127.0.0.1:8080` | Gateway address for `swarm nodes` |
| `BOS_DEBUG` | *(unset)* | Set to `1` to print full stack traces on errors |

---

## Exit Codes

| Code | Meaning |
|---|---|
| `0` | Success |
| `1` | Daemon returned an error or bad request |
| `130` | User cancelled with `Ctrl+C` |

---

## MCP Server (Model Context Protocol)

B-OS also exposes an MCP server for IDE integrations (Cursor, Claude Desktop):

```bash
# Start the MCP server (configured in pyproject.toml as `bos-mcp`)
bos-mcp

# Or directly:
python3 -m nucleus.Z-Microkernel.organs.mcp_server.server
```

Configure your IDE's MCP settings to point at the running server for tool-call access to
all BOS-URI endpoints.

---

## See Also

- [GETTING_STARTED.md](./GETTING_STARTED.md) — installation and first steps
- [ARCHITECTURE_SIMPLIFIED.md](./ARCHITECTURE_SIMPLIFIED.md) — plain-English architecture
- [DEPLOYMENT.md](./DEPLOYMENT.md) — production configuration
- [20-architecture/30-bos-uri-contract-protocol.md](./20-architecture/30-bos-uri-contract-protocol.md) — full BOS-URI specification
