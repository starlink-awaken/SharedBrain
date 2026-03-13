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



# CLI Command Reference

> **Binary**: `bin/bos` or `python3 -m bin.bos_cli.main`
> **Offline commands available**: Yes — `status`, `health`, `init`, `task list`, `memory query` work without the daemon
> **Daemon-backed workflows**: start with `bos daemon start` (or `python3 bin/bos_daemon.py` for manual control)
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
- [Deployment Guide](../40-operations/42-deployment-guide.md) — production configuration
- [20-architecture/30-bos-uri-contract-protocol.md](./20-architecture/30-bos-uri-contract-protocol.md) — full BOS-URI specification

---

## bos doctor

Run automated self-diagnosis to verify system health before deploying or debugging.

```bash
bos doctor                   # full diagnostics, formatted output
bos doctor --json            # machine-readable JSON report
bos doctor --fail-fast       # exit 1 on any failure (CI/CD use)
```

Checks Python version, required imports, key directories, daemon port configuration,
disk writability, and all registered organ interfaces. Each check reports
✅ PASS, ⚠️ WARN, or ❌ FAIL with an actionable fix hint.

| Flag | Description |
|------|-------------|
| `--json` | Output results as structured JSON |
| `--fail-fast` | Exit with code 1 if any check fails |

---

## bos harness

Inspect B-OS maturity levels and readiness radar scores.

```bash
bos harness status           # show maturity radar across all dimensions
bos harness level            # show current harness level with evidence
```

| Subcommand | Description |
|------------|-------------|
| `status` | Display maturity radar scores |
| `level` | Show current level with supporting evidence |

---

## bos ask

Natural language interface to B-OS — ask questions about system state, memory, or tasks.

```bash
bos ask "What is my EU balance?"
bos ask "List recent agent activity" --json
```

| Argument | Description |
|----------|-------------|
| `query` | Natural-language question |
| `--json` | Output raw JSON instead of formatted display |

**Requires daemon** to be running (`bos daemon start`).

---

## bos committee

Governance deliberations — create committees, inspect domain roles, run deliberations, and manage ADRs.

```bash
bos committee list-domains             # list available domain presets
bos committee create --domain arch     # create architecture committee
bos committee info --domain arch       # show roles and responsibilities
bos committee deliberate --template rfc-review  # run a deliberation template
bos committee adr list                 # list Architecture Decision Records
bos committee adr create --title "..."  # create a new ADR
```

| Subcommand | Description |
|------------|-------------|
| `list-domains` | List available domain presets |
| `create` | Create a committee for a domain |
| `info` | Show roles and responsibilities |
| `deliberate` | Run a deliberation template |
| `adr` | Manage Architecture Decision Records |

---

## bos conductor

Orchestrate B-OS execution cycles, phase plans, and gate reviews.

```bash
bos conductor phase-plan               # show current phase plan
bos conductor phase-plan --create      # create a new phase plan
bos conductor cycle-run                # trigger a cycle iteration
bos conductor cycle-run --dry-run      # preview without executing
bos conductor gate-review --phase 3    # run automated gate review
```

| Subcommand | Description |
|------------|-------------|
| `phase-plan` | Show current or create new phase plan |
| `cycle-run` | Trigger a cycle iteration |
| `gate-review` | Run automated gate review for a phase |

---

## bos workflow

Browse execution strategies, cognitive thinking paths, and workflow recommendations.

```bash
bos workflow list                      # list all execution strategies
bos workflow thinking                  # list cognitive thinking paths
bos workflow recommend --risk low      # recommend strategy by constraint
bos workflow report                    # show current workflow summary
```

| Subcommand | Description |
|------------|-------------|
| `list` | All registered strategies with risk ratings |
| `thinking` | Available thinking/cognitive paths |
| `recommend` | Strategy recommendation for a constraint |
| `report` | Current workflow summary |

---

## bos tenant

Manage multi-tenant Energy Unit (EU) quota allocations.

```bash
bos tenant list                        # list all tenants with EU stats
bos tenant create --name acme          # register a new tenant
bos tenant info --name acme            # show tenant details
bos tenant set-quota --name acme --quota 5000  # update EU quota
bos tenant reset --name acme           # reset EU usage to 0
```

| Subcommand | Description |
|------------|-------------|
| `list` | List all tenants with usage stats |
| `create` | Register a new tenant |
| `info` | Show details for a single tenant |
| `reset` | Reset EU usage to 0 |
| `set-quota` | Update EU quota for a tenant |

---

## bos federation

Manage B-OS node federation — connect peers, check status, ping remote nodes.

```bash
bos federation status                  # show local identity and known peers
bos federation ping --node 10.0.0.1:7420  # ping a remote node
bos federation connect --host 10.0.0.1 --port 7420  # add a peer node
bos federation disconnect --node <node_id>  # remove a peer node
```

| Subcommand | Description |
|------------|-------------|
| `status` | Show local identity and all known peer nodes |
| `ping` | Ping a remote node by host:port or node_id |
| `connect` | Add a new peer node to the federation |
| `disconnect` | Remove a peer node |

---

## bos migrate

Manage SQLite schema migrations for B-OS databases.

```bash
bos migrate status                     # show pending/applied migrations
bos migrate up                         # apply all pending migrations
bos migrate up --steps 1               # apply next migration only
bos migrate down                       # roll back last migration
bos migrate create --name add_index    # create a new migration file
bos migrate --db path/to/custom.db up  # target a specific database
```

| Subcommand | Description |
|------------|-------------|
| `status` | Show migration history and pending changes |
| `up` | Apply pending migrations |
| `down` | Roll back last applied migration |
| `create` | Create a new migration file |

| Flag | Description |
|------|-------------|
| `--db PATH` | Target database path (default: system DB) |
| `--steps N` | Number of migrations to apply/roll back |

---

## bos results

View and inspect task execution results.

```bash
bos results list                       # list all execution results
bos results show <task_id>             # show full output for a task
```

| Subcommand | Description |
|------------|-------------|
| `list` | List all stored task results |
| `show` | Display full output for a specific task |


---

## bos init

Initialize a new B-OS workspace.

Runs an interactive onboarding wizard that detects existing configuration,
validates system health, and sets up the workspace for first use.

```bash
bos init
```

**Steps performed:**
1. Detects domains (`organs/D-*`), roles (`config/roles/`), and installed plugins
2. Runs `bos doctor` system health check inline
3. Writes `config/.bos_initialized` marker with detected context
4. Shows next steps for your first session in ≤ 60 seconds

Re-running on an already-initialized workspace is safe — it prints
current state and exits without overwriting existing configuration.

**Options:**

| Flag | Description |
|------|-------------|
| `--help` | Show help and exit |

**Example:**
```bash
bos init          # first-time setup wizard
bos doctor        # re-check health after init
bos possess       # activate an AI role (next step after init)
```

> **Offline**: Yes — `bos init` does not require the daemon to be running.

---

## bos mcp

Manage the B-OS Model Context Protocol (MCP) server.

The MCP server enables cross-process context sharing between agents and
external tools via a long-running background process on port 7421.

```bash
bos mcp {start,stop,status}
```

**Subcommands:**

| Subcommand | Description |
|------------|-------------|
| `start` | Launch the MCP server in the background |
| `stop` | Stop the running MCP server (graceful shutdown) |
| `status` | Show current port and uptime |

**Example:**
```bash
bos mcp start               # launch MCP server (port 7421)
bos mcp status              # check port and uptime
bos mcp stop                # graceful shutdown
```

> **Daemon Required**: Yes — `bos mcp start` launches the MCP background process.

---

## bos plugin

Manage B-OS plugins: install, remove, search, and publish `.bosplug` archives.

```bash
bos plugin {list,install,remove,info,search,publish,demo}
```

**Subcommands:**

| Subcommand | Description |
|------------|-------------|
| `list` | List all currently installed plugins |
| `install <source>` | Install a plugin from a local directory path |
| `remove <name>` | Remove an installed plugin by name (kebab-case) |
| `info <name>` | Show detailed metadata for an installed plugin |
| `search [query]` | Search the plugin registry by name, description, or tag |
| `publish <dir>` | Package a plugin directory into a `.bosplug` ZIP archive |
| `demo <name>` | Dry-run preview of what a plugin does (no execution) |

**Options for `search`:**

| Flag | Description |
|------|-------------|
| `--tag TAG` | Filter results to plugins with a specific tag |

**Example:**
```bash
bos plugin list                          # show installed plugins
bos plugin install ./my-plugin/          # install from local path
bos plugin remove my-plugin              # uninstall by name
bos plugin info my-plugin                # show metadata
bos plugin search "memory"               # search by keyword
bos plugin search --tag llm              # filter by tag
bos plugin publish ./my-plugin/          # create .bosplug archive
bos plugin demo my-plugin                # dry-run preview
```

---

## bos roles

List and inspect available B-OS agent roles.

Roles define the soul, capability budget (EU), and behavioural constraints
for an agent activated via `bos possess`. Role definitions live in
`config/roles/`.

```bash
bos roles {list,info}
```

**Subcommands:**

| Subcommand | Description |
|------------|-------------|
| `list` | List all available roles with their ID and description |
| `info <role_id>` | Show full details for a specific role (soul, EU budget, constraints) |

**Example:**
```bash
bos roles list               # show all available roles
bos roles info engineer      # show engineer role details
bos roles info analyst       # show analyst role details
```

> **Offline**: Yes — `bos roles` reads from `config/roles/` without the daemon.

---

## bos unpossess

Exit the active possession session and clear the local role context.

Removes the `.bos_session` file and, if the daemon is reachable, notifies it
to release the session. Safe to run even if the daemon is not running — the
local session is always cleared.

```bash
bos unpossess
```

**Options:**

| Flag | Description |
|------|-------------|
| `--help` | Show help and exit |

**Example:**
```bash
bos unpossess               # exit current role session
bos possess --list          # start a new session after unpossess
```

> **Offline**: Yes — local session file is cleared regardless of daemon state.

---

## bos daemon

Manage the B-OS background daemon process. The daemon exposes the FastAPI RPC
endpoint on port 7420 and is required for most non-offline commands.

```bash
bos daemon {start,stop,status,restart,logs}
```

**Subcommands:**

| Subcommand | Description |
|------------|-------------|
| `start` | Start the B-OS daemon in the background |
| `stop` | Gracefully stop the running daemon |
| `status` | Show daemon process status, PID, and uptime |
| `restart` | Stop then start the daemon |
| `logs` | Tail the daemon log file |

**Example:**
```bash
bos daemon start             # start daemon (binds to 127.0.0.1:7420)
bos daemon status            # check if daemon is running
bos daemon logs              # stream live daemon log output
bos daemon stop              # graceful shutdown
```

**Environment Variables:**

| Variable | Default | Description |
|----------|---------|-------------|
| `BOS_API_PORT` | `7420` | FastAPI RPC port |
| `BOS_LOG_FILE` | `logs/bos_daemon.log` | Log file path |

> **Offline**: `status` and `logs` work without a running daemon.

---

## bos version

Print B-OS version, release phase, and status information from `version.json`.

```bash
bos version
```

**Output:**
```
B-OS v5.4.1 (Beta)
Phase:  Immune & Dreaming
Status: ACTIVE
```

**Example:**
```bash
bos version                  # print version info
bos version --help           # show help
```

> **Offline**: Yes — reads `version.json` without the daemon.
