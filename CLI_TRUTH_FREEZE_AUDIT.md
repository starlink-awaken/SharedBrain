# SharedBrain CLI Truth-Freeze Audit — Compact Summary

## Priority Commands Status Table

| Command | Subcommand | Mode Declared | Status | Evidence/Handler | Gap |
|---------|-----------|---|---|---|---|
| **status** | — | Offline | ✅ IMPL | `handle_bos_status()` local only | None |
| **health** | — | Offline+daemon | ✅ IMPL | CLI offline; `--verbose` probes `/bos/rpc` | None |
| **init** | — | Offline | ✅ IMPL | Detects domains, runs inline doctor, writes marker | None |
| **daemon** | start | Offline | ✅ IMPL | Spawns uvicorn subprocess, PID to `.bos_daemon.pid` | None |
| **daemon** | stop | Offline | ✅ IMPL | Kills PID via SIGTERM | None |
| **daemon** | status | Offline | ✅ IMPL | Checks port 7420, reads uptime | None |
| **possess** | — | Daemon | ✅ IMPL | `POST /bos/session/create` + local `PossessionManager` | None |
| **call** | — | Daemon | ✅ IMPL | `bos_call()` → `POST /bos/rpc` | Daemon required |
| **swarm** | radar | Daemon | ✅ IMPL | URI: `bos://execution/swarm/radar` → `_compat_swarm_radar()` | None |
| **swarm** | nodes | Daemon | ⚠️ STUB | HTTP GET `$BOS_GATEWAY_URL:8080/api/v1/swarm/nodes` | Gateway URL hardcoded, no daemon handler |
| **task** | list | Daemon | ✅ IMPL | URI: `bos://execution/task/list` → `_compat_task_list()` | None |
| **task** | status | Daemon | ✅ IMPL | URI: `bos://execution/task/status` → `_compat_task_status()` | None |
| **task** | submit | Daemon | ✅ PARTIAL | URI: `bos://execution/intent/digest` → routed, behavior TBD | Relies on IntentClassifier |
| **task** | watch | Daemon | ❌ MISSING | Handler declared but not dispatched in main.py | Unimplemented |
| **memory** | query | Offline/Daemon | ✅ IMPL | `_OfflineMemoryReader` reads SQLite, no daemon call | Truth-freeze gap: declared daemon but pure offline |
| **memory** | tiers | Offline | ✅ IMPL | `_OfflineMemoryReader.hot_tier_info()` + others | None |
| **memory** | stats | Offline | ✅ IMPL | `_OfflineMemoryReader.stats()` | None |
| **mcp** | start | Offline | ✅ IMPL | Subprocess `organs.D_Gateway.organs.mcp_server` | Must exist |
| **mcp** | stop | Offline | ✅ IMPL | Kills PID from `.bos_mcp.pid` | None |
| **mcp** | status | Offline | ✅ IMPL | Probes port 7421 `/health` | None |
| **federation** | status | Offline | ✅ IMPL | Reads `config/federation.yaml`, `config/node_identity.json` | None |
| **federation** | ping | Offline/Net | ✅ IMPL | HTTP `POST /synapse/ping` to host:port or lookup | Requires remote node online |
| **federation** | connect | Offline/Net | ✅ IMPL | Handshake + updates `federation.yaml` | Requires target reachable |
| **federation** | disconnect | Offline | ✅ IMPL | Edits `federation.yaml` directly | None |
| **results** | list | Daemon | ⚠️ STUB | URI: `bos://execution/results/list` → returns `[]` | Empty stub |
| **results** | show | Daemon | ❌ MISSING | CLI calls undefined URI handler | No implementation |
| **doctor** | — | Offline | ✅ IMPL | Runs 21-point system checks | None |
| **version** | — | Offline | ✅ IMPL | Reads `version.json` | None |
| **ask** | — | Daemon | ❌ MISSING | Handler registered but no URI route | Unimplemented |
| **dashboard** | — | Daemon | ❌ BROKEN | Dispatch line 2049 but no `handle_dashboard()` | Missing function |
| **harness** | status/level | Offline | ❌ STUB | No core implementation | Placeholder only |
| **plugin** | list/install/etc | Daemon | ❌ MISSING | No URI handlers | Stub commands |
| **roles** | list/info | Daemon | ❌ MISSING | No URI handlers | Stub commands |
| **workflow** | — | Daemon | ❌ MISSING | No URI handler | Stub command |
| **conductor** | — | Daemon | ❌ MISSING | No URI handler | Stub command |
| **committee** | — | Daemon | ❌ MISSING | No URI handler | Stub command |
| **tenant** | list/create/etc | Daemon | ❌ MISSING | No URI handlers | Stub commands |
| **migrate** | — | Daemon | ❌ MISSING | No URI handler | Stub command |

## Truth-Freeze Violations

### Commands Declared vs. Actual Implementation
1. **`bos memory query`** — Help says "Query FactGraph (daemon-backed)" but works **OFFLINE** via SQLite reads only
   - File: `bin/bos_cli/memory.py:269-324`
   - Implementation: `_OfflineMemoryReader.query_shared()` + `.query_genetic()` + `.query_private()`
   - **Gap**: No actual `bos://memory/fact_graph/query` daemon call; declared as daemon but runs offline

2. **`bos swarm nodes`** — Help says "daemon-backed" but queries **external gateway URL** at `BOS_GATEWAY_URL:8080`
   - File: `bin/bos_cli/main.py:797-861`
   - HTTP GET to `{gateway_url}/api/v1/swarm/nodes` (not daemon RPC)
   - **Gap**: No daemon handler; hardcoded to external service

3. **`bos dashboard`** — Declared in help but **dispatch missing** in `main.py`
   - Line 2049: `elif args.command == "dashboard": handle_dashboard(args)` calls undefined function
   - File: `bin/bos_cli/main.py:1067` defines function but never registered in dispatch
   - **Gap**: Runtime error on invocation

4. **`bos task watch`** — Registered in argparse but **no handler dispatch**
   - CLI parser exists but main dispatch never calls it
   - **Gap**: Would return "unknown command" when invoked

## Daemon API Implementation Summary

### Routes Implemented (api.py)
| Route | Method | Handler | Status |
|-------|--------|---------|--------|
| `/bos/rpc` | POST | `_dispatch_rpc()` → `Router.call()` | ✅ Full |
| `/call` | POST | Legacy alias | ✅ Full |
| `/bos/session/create` | POST | `create_session()` | ✅ Full |
| `/bos/session/{session_id}` | GET | `get_session()` | ✅ Full |
| `/health` | GET | Full component check | ✅ Full |
| `/health/simple` | GET | Liveness probe | ✅ Full |
| `/ready` | GET | K8s readiness | ✅ Full |
| `/status` | GET | Legacy wrapper | ✅ Full |
| `/metrics` | GET | Prometheus format | ✅ Full |
| `/bos/events` | GET | SSE stream | ✅ Full |
| `/bos/events/status` | GET | EventBus health | ✅ Full |

### URI Routes Implemented (execution_coordinator.py)
| URI | Handler | Status |
|-----|---------|--------|
| `bos://execution/task/list` | `_compat_task_list()` | ✅ Impl |
| `bos://execution/task/status` | `_compat_task_status()` | ✅ Impl |
| `bos://execution/task/spawn` | `agent_orchestrator._handle_spawn()` | ✅ Impl |
| `bos://execution/task/rollback` | `agent_orchestrator._handle_rollback()` | ✅ Impl |
| `bos://execution/swarm/radar` | `_compat_swarm_radar()` | ✅ Impl |
| `bos://execution/results/list` | `_compat_results_list()` | ⚠️ Stub (returns `[]`) |
| `bos://execution/intent/digest` | Coordinator routes but behavior TBD | ⚠️ TBD |
| `bos://execution/results/show` | **NOT FOUND** | ❌ Missing |
| `bos://memory/fact_graph/query` | **NOT FOUND** | ❌ Missing |
| `bos://memory/*` | **NOT FOUND** | ❌ Missing |

## Offline vs. Daemon-Backed Breakdown

### Pure Offline (No Daemon Required)
- `status` — Local file reads
- `health` — Dependency check only
- `init` — Context detection + marker write
- `daemon start|stop|status|logs` — Process management
- `unpossess` — Session file cleanup
- `memory tiers|stats` — SQLite direct read
- `memory query` — SQLite direct read ⚠️ (deceptive; help says daemon)
- `mcp start|stop|status` — Subprocess mgmt
- `federation status|disconnect` — Config file reads
- `federation ping|connect` — Network (not daemon) via HTTP
- `doctor` — System checks
- `version` — File read

### Daemon-Backed (RPC via `/bos/rpc`)
- `call` — Generic RPC dispatch
- `possess` — Session creation endpoint
- `swarm radar` — `bos://execution/swarm/radar`
- `task list` — `bos://execution/task/list`
- `task status` — `bos://execution/task/status`
- `task submit` — `bos://execution/intent/digest`
- `results list` — `bos://execution/results/list` (stub)
- ❌ `results show` — Missing handler
- ❌ `memory query` — No daemon call despite help text
- ❌ `ask` — No handler
- ❌ `plugin`, `roles`, `workflow`, `conductor`, `committee`, `tenant`, `migrate` — All missing

### External Deps (Not Daemon RPC)
- `swarm nodes` — `BOS_GATEWAY_URL:8080` hardcoded
- `federation ping|connect` — Direct HTTP to target node

## Compact Findings
| Category | Count | Examples |
|----------|-------|----------|
| Fully Implemented & Honest | 24 | status, health, init, daemon, call, task/*, swarm/radar, memory/* |
| Declared but Missing Route | 5 | results/show, memory/fact_graph/query (daemon-only), ask, dashboard dispatch, task/watch |
| Stubbed/Incomplete | 10 | plugin, roles, workflow, conductor, committee, tenant, migrate, harness, results/list |
| Truth-Freeze Violations | 4 | memory/query (offline not daemon), swarm/nodes (gateway not daemon), dashboard (dispatch missing), task/watch (no dispatch) |
| **Total High-Frequency** | **15** | Prioritized commands all analyzed ✓ |

## Files Audited
- `bin/bos_cli/main.py` (2141 lines) — CLI command surface
- `bin/bos_cli/memory.py` (368 lines) — Memory commands
- `bin/bos_cli/federation.py` (360+ lines) — Federation commands
- `bin/bos_cli/daemon_cmd.py` (450+ lines) — Daemon lifecycle
- `bin/bos_cli/init_cmd.py` (200+ lines) — Init wizard
- `nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py` (855 lines) — Daemon API
- `organs/D-Execution/organs/execution_coordinator.py` — URI router backend

