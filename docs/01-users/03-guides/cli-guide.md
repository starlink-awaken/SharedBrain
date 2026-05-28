---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/01-users/03-guides
Summary: Canonical CLI command reference for SharedBrain B-OS.
Tags:
- cli
- commands
- bos
- operator
---

## 0. 形式化摘要 ≝

```logic
Document(CLIReference) :
    Define(Goal)    : 提供可执行、可验证的 `bos` CLI 命令参考
    Define(Scope)   : 命令能力、离线/daemon 边界、示例用法与行为说明
□ (CLI_Truthful ↔ Documented_commands_match_current_runtime_behavior)
Constraint: "[!!] Availability claims must match tested CLI behavior"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户问具体 `bos` 命令怎么用时优先参考本页，并与 README / 测试行为保持一致。
>
> **使用时机**:
> 1. 解释 CLI 子命令、参数和可用性矩阵时
> 2. 判断某个命令是否需要 daemon 时
>
> **禁止行为**:
> - 不要把未验证的子命令描述成稳定能力
# CLI Command Reference

> **Binary**: `bin/bos` or `python3 -m bin.bos_cli.main`
> **Offline commands available**: Yes — `status`, `health`, `init`, `task list`, `memory query` work without the daemon
> **Daemon-backed workflows**: start with `bos daemon start` (or `python3 bin/bos_daemon.py` for manual control)
> **Daemon URL**: `http://127.0.0.1:7420` (override with `BOS_DAEMON_URL`)

Only daemon-backed commands communicate with the running B-OS Daemon via HTTP. If the daemon is
not running, those commands fail with a structured connection error and a startup hint.
## Command Overview

| Command | Description |
|---|---|
| `status` | Display holistic system health (offline) |
| `health` | Verify local CLI readiness and optional daemon reachability (offline-first) |
| `pulse` | Primary live observability stream |
| `monitor` | Compatibility alias for `bos pulse --follow` |
| `dashboard` | Full-screen interactive operations dashboard |
| `approval` | Preferred approval journey surface (`guide`, `doctor`, `pending`, `show`, `submit`) |
| `federation guide` | Explain the safe federation entry path before topology promotion |
| `federation doctor` | Check federation readiness and get the next safe command |
| `knowledge guide` | Route users to the right memory/knowledge first hop |
| `knowledge doctor` | Check knowledge readiness before the first query or health check |
| `ext` | Extension lifecycle across market, Git, and federation |
| `plugin` | Local SynapsePlugin packaging and installation |
| `possess` | Load an agent soul and attach a role |
| `call` | Make a direct BOS-URI call to any subsystem |
| `task submit` | Submit a new intent to the swarm |
| `task list` | List all active and recent tasks |
| `task status` | Get status of a specific task |
| `memory query` | Query the FactGraph knowledge graph |
| `vision` | Submit a high-level goal to the swarm |
| `help` | Show detailed help for a command |
| `swarm radar` | Show active workers and EU usage (local) |
| `swarm nodes` | List discovered P2P nodes (global) |
| **`economy`** | **Manage EU economy and Nectar market** |
| **`immunity`** | **B-OS immunity system - agent security and quarantine** |
| **`genesis`** | **Genesis system management (archetype, ego, spore)** |
| **`logos`** | **Logos system management (fault tolerance, documentation)** |
| **`monitoring`** | **Monitoring system management (topology, metrics)** |
| **`gateway`** | **Gateway system management (P2P, federation, swarm, healing)** |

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
| `approval pending/show/submit` | No | Yes |
| `swarm radar` | No | Yes |
| `swarm nodes` | No | Yes |

## Command Surface Taxonomy

| Surface | Role | When to use |
|---|---|---|
| `pulse` | Primary live observability stream | Follow BOS-URI activity, trace flow, metabolic cost, and live system pulse data. |
| `monitor` | Compatibility alias for `bos pulse --follow` | Keep older operator habits and scripts working; prefer `pulse` for new workflows. |
| `dashboard` | Full-screen interactive operations dashboard | Open the multi-view control center when you want a richer TUI. |
| `ext` | Extension lifecycle across market, Git, and federation | Install, discover, activate, and sign distributed extensions. |
| `plugin` | Local SynapsePlugin packaging and installation | Manage local `.bosplug` packages, demos, and packaging flows. |
| `approval` | Neutral approval journey surface | Review pending proposals or submit approval decisions; start with `bos approval guide` for the non-expert path, then `bos approval doctor` when you need readiness and next-step output. |
| `federation guide` | Federation onboarding entry | Learn the `single-node` default route, promotion boundary, and trust checks before you touch peer topology changes. |
| `federation doctor` | Federation readiness check | Confirm whether federation baseline prerequisites are satisfied and which command to run next. |
| `knowledge guide` | Knowledge route chooser | Decide whether to start with `bos memory query`, `bos knowledge health`, `bos knowledge stats`, or `bos knowledge history`. |
| `knowledge doctor` | Knowledge readiness check | Confirm the current first-hop path and the next command to run for fact lookup. |

## Discover capability

Before you route work, **discover capability** first: use the shared discovery surface model in
`docs/99-internal/05-wip/active/20260524-ecosystem-discovery-surface.yaml` to identify the right
first-hop surface, command, and trust boundary.

Recommended first hops:

- `bos help` — discover capability entrypoints and the canonical next surfaces
- `bos ecosystem list` — compare plugin / MCP / federation onboarding paths
- `bos mcp status` — inspect whether the MCP bridge is available before using it as an ecosystem growth surface

### Guided entry helpers

- `bos federation guide` -> `bos federation doctor` -> `bos federation status`
- `bos approval guide` -> `bos approval doctor` -> `bos approval pending --limit 10`
- `bos knowledge guide --goal find-facts` -> `bos knowledge doctor --goal find-facts` -> `bos memory query "D-Execution"`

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
## bos call

**Description**: Makes a direct call to any BOS-URI endpoint in the system. This is the
low-level escape hatch — use it to invoke any registered route in the microkernel without
going through a higher-level subcommand.

**Usage**:
```
bin/bos call <uri> [--payload <json_string>] [--control-plane <json_string>]
```

**Arguments**:

| Argument | Required | Description |
|---|---|---|
| `uri` | Yes | The BOS-URI to call (see URI patterns below) |
| `--payload` | No | JSON string to send as the request body |
| `--control-plane` | No | Explicit JSON `_control_plane` envelope forwarded for execution RPCs |

**Wave 1 execution contract**:

- `bos://execution/*` calls auto-attach the active possession session as `_control_plane`.
- other BOS URIs only forward an explicit `--control-plane` envelope unchanged.
- Only `bos://execution/swarm/governance_action` is allowlisted for unresolved execution fallback.
- See `docs/60-api/68-bos-execution-contract-matrix.md` for the frozen matrix.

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

# Override the execution envelope explicitly
bin/bos call bos://execution/status \
  --control-plane '{"role_state":{"role_id":"operator"},"policies":[]}'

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
### bos task submit

**Description**: Submits a new intent to the Z-Microkernel for orchestration by the swarm.
You can provide the intent as inline text or as a structured YAML/JSON file. The command
prompts for confirmation before sending.

**Usage**:
```
bin/bos task submit [--intent <text> | --file <path>] [--yes] [--json] [--headless] [--param KEY=VALUE]
```

**Options**:

| Option | Short | Description |
|---|---|---|
| `--intent` | `-i` | Natural language intent string |
| `--file` | `-f` | Path to YAML or JSON intent file |
| `--yes` | `-y` | Skip the confirmation prompt |
| `--json` |  | Output machine-readable JSON |
| `--headless` |  | Execute without the daemon (fast path for simple tasks) |
| `--param` |  | Add extra key/value parameters |

*Exactly one of `--intent` or `--file` must be provided.*

> **Daemon boundary**: the canonical onboarding path uses a running daemon. `--headless` is an
> explicit alternative when you want task execution without `bos daemon start`.

**Examples**:
```bash
# Inline text intent
bin/bos task submit --intent "Refactor the URI router for better error handling" --yes

# From a YAML intent file
bin/bos task submit --file docs/archive/legacy_20260428/examples/intent_refactor.yaml

# Headless fast path (no daemon)
bin/bos task submit --intent "Summarise this repository" --headless --yes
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
Next: run bos task status <task_id>.
```

**Guided task journey**:

1. `bin/bos task submit --intent "Summarise the current repository status" --yes`
2. `bin/bos task status <task_id>`
3. `bin/bos results show <task_id>`

### bos task list

**Description**: Lists recent BOS tasks. This command is offline-capable, so it remains useful
even before the daemon is started.

**Usage**:
```
bin/bos task list [--all] [--json]
```

**Options**:

| Option | Description |
|---|---|
| `--all` | Include private tasks |
| `--json` | Output as machine-readable JSON |

**Examples**:
```bash
bin/bos task list
bin/bos task list --json
```

If the list is empty, the CLI points you back to:

```bash
bin/bos task submit --intent "..." --yes
```

### bos task status

**Description**: Shows the detailed status of a specific task, including its assigned worker,
current phase, progress bar, and any error messages.

**Usage**:
```
bin/bos task status <task_id> [--json]
```

**Arguments**:

| Argument | Required | Description |
|---|---|---|
| `task_id` | Yes | The task ID (from `task list` or `task submit` output) |

**Options**:

| Option | Description |
|---|---|
| `--json` | Output as machine-readable JSON |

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

When the task reaches a terminal state, the CLI points you to:

```bash
bin/bos results show <task_id>
```

**Symphony Protocol phases**:

| Phase | Description |
|---|---|
| `Anchoring` | Goal locked; context and constraints established |
| `Scaffolding` | Architecture and interface contracts defined |
| `Implementation` | Workers executing — writing code/data |
| `Polishing` | Self-review, tests, final convergence |
| `COMPLETED` | Deliverable committed to D-Memory |
### bos approval

**Description**: Preferred approval journey surface. Use this when a daemon-backed command
returns `approval required`, or when you want to review and complete pending proposals directly.

**Usage**:
```
bin/bos approval pending [--limit <n>] [--json]
bin/bos approval show <proposal_id> [--json]
bin/bos approval submit <proposal_id> --approver <name> --reason <text> [--decision approve|deny] [--json]
```

**Examples**:
```bash
bin/bos approval pending --limit 10
bin/bos approval show proposal_123
bin/bos approval submit proposal_123 --approver ops-oncall --reason "Reviewed and approved"
```

**Notes**:

- Prefer `bos approval ...` over the legacy `bos federation approval-*` compatibility aliases.
- Approval commands are daemon-backed.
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
## Environment Variables

| Variable | Default | Effect |
|---|---|---|
| `BOS_DAEMON_URL` | `http://127.0.0.1:7420` | Daemon address for all CLI commands |
| `BOS_GATEWAY_URL` | `http://127.0.0.1:8080` | Gateway address for `swarm nodes` |
| `BOS_DEBUG` | *(unset)* | Set to `1` to print full stack traces on errors |
## Builder first win: MCP bridge

Use MCP only after you **discover capability** and confirm that you really need the bounded bridge.
The canonical discovery projection lives in
`docs/99-internal/05-wip/active/20260524-ecosystem-discovery-surface.yaml`.

B-OS exposes MCP as the first builder growth path for IDE integrations and bounded ecosystem bridge
use.

```bash
# Start the MCP server
bos mcp start

# Confirm the bridge is live before attaching a client
bos mcp status

# Stop the MCP server when you are done
bos mcp stop
```

MCP remains an **ecosystem growth surface**, not the runtime core default path. If the bridge is
not healthy or not appropriate for the task, fall back to the CLI/API/core call path.

Configure your IDE or MCP client to point at the running server for bounded tool-call access once
`bos mcp status` confirms the bridge is available. Then continue with
`docs/02-developers/03-api/66-mcp-resources-and-prompts.md`.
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

## bos pulse

Primary live observability stream for BOS-URI activity, trace IDs, and metabolic costs.

```bash
bos pulse [--follow] [--limit N] [--interval SECONDS]
```

**Examples:**
```bash
bos pulse --limit 20                  # recent pulse events
bos pulse --follow                    # canonical live monitoring flow
bos pulse --follow --metrics --slo    # live monitoring plus metrics context
```

## bos monitor

Compatibility alias for `bos pulse --follow`.

Use this only when preserving older operator workflows or scripts. For new documentation,
operator habits, and automation, prefer `bos pulse`.

```bash
bos monitor [--interval SECONDS] [--cluster]
```

## bos ext

Extension lifecycle across market, Git, and federation.

Use `bos ext` for distributed install, update, discovery, activation, and signing workflows.
Use `bos plugin` instead for local SynapsePlugin packaging and installation.

```bash
bos ext {list,info,install,update,remove,search,discover,activate,deactivate,git,publish,sign}
```

**Examples:**
```bash
bos ext search memory
bos ext install federation://node-1/my-extension
bos ext git clone https://github.com/example/extension.git --ref main
```

## bos plugin

Local SynapsePlugin packaging and installation surface for `.bosplug` archives.

Use `bos plugin` for local install, remove, search, publish, and demo workflows.
Use `bos ext` for market, Git, and federation extension lifecycle operations.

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
## bos version

Print B-OS version, release phase, and status information from `version.json`.

```bash
bos version
```

**Output:**
```
B-OS v5.5.0 (Omega)
Phase:  Immune & Dreaming
Status: ACTIVE
```

**Example:**
```bash
bos version                  # print version info
bos version --help           # show help
```

> **Offline**: Yes — reads `version.json` without the daemon.

---

## Domain System Commands (100% Coverage)

### `bos economy`

Manage the EU (Energy Unit) economy system and Nectar market.

```bash
bos economy <command>
```

**Commands**:

| Command | Description |
|---------|-------------|
| `balance` | Query EU account balance |
| `ledger` | View EU ledger and transaction records |
| `monitor` | EU usage monitoring - real-time display |
| `stats` | Economic statistics summary |
| `market` | Nectar market status |
| `reputation` | Reputation system query |
| `amm` | AMM trading management |

**Examples**:
```bash
bos economy balance                     # Check balance
bos economy market --json               # Market status (JSON)
bos economy reputation --limit 10       # Top 10 reputation
bos economy amm --pool nectar-eu        # AMM pool status
```

---

### `bos immunity`

B-OS Immunity system - agent security and quarantine management.

```bash
bos immunity <command>
```

**Commands**:

| Command | Description |
|---------|-------------|
| `status` | Check immunity system security status |
| `check-trace` | Check execution trace for security issues |
| `quarantine` | Quarantine an agent |
| `release` | Release a quarantined agent |

**Examples**:
```bash
bos immunity status --json                    # Security status
bos immunity check-trace agent_123            # Trace check
bos immunity quarantine agent_123 --reason "Suspicious"
bos immunity release agent_123                # Release
```

---

### `bos genesis`

Genesis system management (archetype, ego, spore).

```bash
bos genesis <command>
```

**Commands**:

| Command | Description |
|---------|-------------|
| `archetype list` | List available archetypes |
| `archetype distill` | Distill archetype from source |
| `ego spark` | Ignite Ego engine |
| `ego sense` | Sense current state |
| `spore distill` | Spore distillation |

**Examples**:
```bash
bos genesis archetype list                    # List archetypes
bos genesis archetype distill --source ./data --name "FastWorker"
bos genesis ego spark --context "optimize"   # Ignite Ego
bos genesis spore distill --source ./data    # Spore distillation
```

---

### `bos logos`

Logos system management (fault tolerance policy).

```bash
bos logos <command>
```

**Commands**:

| Command | Description |
|---------|-------------|
| `fault status` | Get fault tolerance policy status |
| `fault evaluate` | Evaluate fault tolerance |
| `fault configure` | Configure fault tolerance |
| `fault stats` | Fault tolerance statistics |

**Examples**:
```bash
bos logos fault status --json                # Fault status
bos logos fault evaluate                     # Evaluate
bos logos fault configure --max-failures 5   # Configure
bos logos fault stats                         # Statistics
```

---

### `bos monitoring`

Monitoring system management (topology graph).

```bash
bos monitoring <command>
```

**Commands**:

| Command | Description |
|---------|-------------|
| `topology snapshot` | Get topology graph snapshot |
| `topology pulse` | Get topology pulse status |
| `topology register` | Register a node in topology |

**Examples**:
```bash
bos monitoring topology snapshot --json     # Topology snapshot
bos monitoring topology pulse --json        # Topology pulse
bos monitoring topology register node_456   # Register node
```

---

### `bos gateway`

Gateway system management (P2P, federation, swarm, healing).

```bash
bos gateway <command>
```

**P2P Commands**:
```bash
bos gateway p2p status --json                # P2P status
bos gateway p2p broadcast "system:ready"    # Broadcast fact
bos gateway p2p query "status:active"       # Query facts
```

**Federation Commands**:
```bash
bos gateway federation route node_789 --envelope "msg"
```

**Swarm Commands**:
```bash
bos gateway swarm heal                       # Swarm healing
```

**Healing Commands**:
```bash
bos gateway healing propose --action "restart" --target node_123
bos gateway healing vote prop_abc --approve
bos gateway healing consensus
bos gateway healing pending --json
bos gateway healing history --limit 10
```

---

## CLI 100% Coverage Milestone

**Achievement**: 2026-03-21 - All core BOS URI endpoints now accessible via CLI

The B-OS CLI now provides complete coverage across all 13 domain organs:
- **Economy** (D-Economy): Market, reputation, AMM management
- **Immunity** (D-Immunity): Security, quarantine, trace analysis
- **Genesis** (D-Genesis): Archetype, ego, spore operations
- **Logos** (D-Logos): Fault tolerance, documentation
- **Monitoring** (D-Monitoring): Topology, metrics, alerts
- **Gateway** (D-Gateway): P2P, federation, swarm, healing

For complete reference, see: BOS_CLI_REFERENCE.md

## 🗺️ 位置与职责

本页是 canonical CLI command reference，负责解释 `bos` 命令面的真实行为与边界。  
它不承担 quickstart 叙事，first-success 旅程应回到 getting-started 文档。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `docs/01-users/03-guides/cli-guide.md` | CLI 真值参考 | 需要确认命令、参数、边界时 |
| `docs/01-users/01-getting-started/02-quick-start.md` | 最短路径 | 需要 first-success 时 |
| `docs/01-users/01-getting-started/03-first-task.md` | 首任务 tutorial | 需要更强 task journey 时 |
| `bin/bos_cli/help_cmd.py` | help surface | 需要同步 discoverability 时 |
| `bin/bos_cli/task_cmd.py` | task surface | 需要同步 task submit/list/status 文案时 |
| `bin/bos_cli/main.py` | results surface | 需要同步 results list/show 文案时 |

## ✍️ 操作规范

- 命令示例优先使用 `bin/bos`
- 只记录已验证的命令行为
- 当 CLI 文案改变时，task journey 示例必须同步更新

## 🔗 依赖关系

- 依赖于：`bin/bos_cli/help_cmd.py`、`bin/bos_cli/task_cmd.py`、`bin/bos_cli/main.py`
- 被依赖于：用户指南、公共 docs 质量门、帮助文案 discoverability

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/01-users/03-guides/cli-guide.md
python3 -m pytest tests/unit/test_public_docs_quality.py -q --override-ini="addopts=" --tb=no
```

## 📚 文档位置

- getting started：`../01-getting-started/02-quick-start.md`
- first task：`../01-getting-started/03-first-task.md`
- comprehensive guide：`comprehensive-user-guide.md`

## 🔄 如何更新本文件

- 新增或修改 CLI surface 时同步更新对应章节
- 修改 task journey 文案时同步更新 quickstart / first-task / help surface
- 修改后运行本页验证命令
