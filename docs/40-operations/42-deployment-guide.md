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



# Deployment Guide

> **Version**: 5.4.1  
> **Audience**: Developers and operators deploying SharedBrain B-OS  
> **Prerequisites**: Complete [GETTING_STARTED.md](../00-overview/05-getting-started.md) first

---

## Development (Local)

The fastest way to run B-OS locally for development or experimentation.

### 1. Install dependencies

```bash
cd /path/to/SharedBrain
pip install -r requirements/core.txt
pip install -r requirements/dev.txt       # linting and testing
pip install -r requirements/memory.txt   # vector search (optional)
```

### 2. Set up environment

Create a `.env` file from the provided template:

```bash
cp .env.example .env
# Then edit .env and fill in your values (API keys, paths, cluster config)
```

> **Reference**: `.env.example` at the project root documents every supported
> environment variable with its default value and a short description. Always
> start from this template — it is kept in sync with the codebase.

The minimal dev overrides look like:

```bash
# .env — development settings
export BOS_ROOT="$(pwd)"
export BOS_AGENT_ID="dev-local-$(hostname)"
export BOS_CLUSTER_KEY="dev-insecure-key-change-in-prod"
export BOS_LOG_LEVEL="DEBUG"
export BOS_DEBUG="1"
```

Load it:

```bash
source .env
# or: set -a; source .env; set +a
```

### 3. Start the daemon

```bash
PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" \
uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420
# Listens on http://127.0.0.1:7420
```

Leave this running. Open a second terminal for CLI commands.

### 4. Verify the system

```bash
bin/bos status
```

All components should show `ACTIVE`. If any show a non-active state, check daemon logs.

### 5. Run the test suite

```bash
pytest tests/ -q
# Skip tests requiring a live daemon:
pytest tests/ -q -m "not requires_daemon"
# Skip tests requiring Ollama:
pytest tests/ -q -m "not ollama"
```

---

## Configuration

### Key Environment Variables

These variables control daemon and CLI behaviour. Set them before starting the daemon.

| Variable | Required | Default | Description |
|---|---|---|---|
| `BOS_ROOT` | Recommended | `os.getcwd()` | Absolute path to the SharedBrain repository root. Used by all organs to resolve relative paths. |
| `BOS_AGENT_ID` | Recommended | `UNKNOWN` | Unique identifier for this node in the swarm. Appears in logs and swarm radar. |
| `BOS_CLUSTER_KEY` | **Yes in prod** | *(none)* | Shared secret for inter-node authentication. Nodes with mismatched keys cannot exchange verified calls. |
| `BOS_DAEMON_URL` | No | `http://127.0.0.1:7420` | URL the CLI uses to reach the daemon. Change if running daemon on a different port or host. |
| `BOS_GATEWAY_URL` | No | `http://127.0.0.1:8080` | URL for the D-Gateway P2P API (`bos swarm nodes`). |
| `BOS_LOG_LEVEL` | No | `INFO` | Log verbosity: `DEBUG`, `INFO`, `WARNING`, `ERROR`. |
| `BOS_DEBUG` | No | *(unset)* | Set to `1` to enable full Python stack traces in CLI error output. |
| `BOS_STRICT_CONFIG` | No | `false` | If `true`, daemon refuses to start when a required config file is missing. |
| `BOS_MEMORY_URI` | No | local SQLite | URI for the D-Memory storage backend. |
| `BOS_MEMORY_TOKEN` | No | *(none)* | Auth token for remote memory backends. |
| `BOS_WORKSPACE_URI` | No | `.runtime/workspaces/` | Directory for task sandbox workspaces. |
| `BOS_SECURITY_GATEWAY` | No | internal | Override for D-Immunity security gateway endpoint. |
| `BOS_REGISTRY_DB` | No | `.runtime/registry.db` | SQLite path for the agent/tool registry. |
| `BOS_ROUTER_DB` | No | `.runtime/router.db` | SQLite path for the URI route cache. |
| `BOS_AGENT_QUOTA_BYTES` | No | `104857600` (100 MB) | Per-agent disk quota enforced by BaseMembrane. |
| `BOS_ROLE_NAME` | No | *(none)* | Default role name for sessions without explicit soul files. |

### Daemon ports

| Port | Service | Configurable via |
|---|---|---|
| `7420` | B-OS Daemon (FastAPI) | `BOS_DAEMON_URL` (change host/port in daemon startup) |
| `8080` | D-Gateway P2P API | `BOS_GATEWAY_URL` |

### Config file locations

The daemon also reads YAML config files found relative to `BOS_ROOT`:

| File | Purpose |
|---|---|
| `nucleus/Z_Microkernel/config/*.yaml` | Microkernel tuning (timeouts, concurrency) |
| `nucleus/Z-Spore/archetypes/workers/*.yaml` | Worker role definitions |
| `nucleus/Z-Spore/archetypes/synapses/*.yaml` | Tool definitions |

Environment variables always take precedence over values in YAML config files.

---

## Multi-Node / Distributed Deployment

For a swarm with multiple machines, each node runs its own daemon. They discover each other
via D-Gateway's P2P protocol.

### Requirements per node

- Same `BOS_CLUSTER_KEY` (shared secret for trust verification)
- Unique `BOS_AGENT_ID` per node
- Network reachability between nodes on port 7420 and 8080

### Startup sequence

```bash
# Node 1 (primary)
export BOS_ROOT=/opt/sharedbrain
export BOS_AGENT_ID=node-primary
export BOS_CLUSTER_KEY=your-production-secret
PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" \
uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420

# Node 2 (secondary)
export BOS_ROOT=/opt/sharedbrain
export BOS_AGENT_ID=node-secondary
export BOS_CLUSTER_KEY=your-production-secret   # same key
PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" \
uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420

# Verify from any node
bin/bos swarm nodes
```

After a few seconds, D-Gateway's heartbeat loop will register both nodes and they will
appear in `bos swarm nodes` output.

### Cross-node BOS-URI calls

Once nodes are discovered, you can route to them explicitly:

```bash
bin/bos call bos://node-secondary/execution/status
bin/bos call bos://node-primary/memory/fact_graph/query \
  --payload '{"entity": "SharedBrain"}'
```

---

## Health Monitoring

### CLI health check

```bash
# Quick status (exit code 0 = healthy, 1 = degraded/offline)
bin/bos status

# Live dashboard — shows all subsystems + worker radar
bin/bos dashboard
```

### HTTP health endpoints

The daemon exposes REST endpoints you can poll from monitoring tools:

| Endpoint | Method | Description |
|---|---|---|
| `GET /status` | GET | Overall system status + component health |
| `GET /bos/session/{id}` | GET | Check if a specific session is alive |
| `POST /bos/rpc` | POST | Make any BOS-URI call programmatically |

```bash
# Raw HTTP health check
curl -s http://127.0.0.1:7420/status | python3 -m json.tool

# Parse just the kernel status
curl -s http://127.0.0.1:7420/status | \
  python3 -c "import sys,json; d=json.load(sys.stdin); print(d['microkernel']['status'])"
```

### Automated monitoring (cron / systemd)

```bash
# Simple health-check script
#!/bin/bash
STATUS=$(curl -sf http://127.0.0.1:7420/status | \
  python3 -c "import sys,json; print(json.load(sys.stdin)['microkernel']['status'])" 2>/dev/null)

if [ "$STATUS" != "ACTIVE" ]; then
  echo "B-OS daemon unhealthy: $STATUS" | mail -s "B-OS Alert" ops@example.com
fi
```

### systemd service (Linux production)

```ini
# /etc/systemd/system/bos-daemon.service
[Unit]
Description=SharedBrain B-OS Daemon
After=network.target

[Service]
Type=simple
User=sharedbrain
WorkingDirectory=/opt/sharedbrain
Environment=BOS_ROOT=/opt/sharedbrain
Environment=BOS_AGENT_ID=prod-node-01
EnvironmentFile=/etc/sharedbrain/env
Environment=PYTHONPATH=/opt/sharedbrain/nucleus/Z-Microkernel/infrastructure:/opt/sharedbrain
ExecStart=/opt/sharedbrain/.venv/bin/uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable bos-daemon
sudo systemctl start bos-daemon
sudo systemctl status bos-daemon
```

---

## Troubleshooting

### Common Issues

#### 1. `Could not connect to B-OS Daemon`

```
DaemonConnectionError: Could not connect to B-OS Daemon at http://127.0.0.1:7420
```

**Cause**: The daemon is not running, or is listening on a different address.

**Fix**:
```bash
# Start the daemon in another terminal
PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" \
uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420

# Or check if something else is on port 7420
lsof -i :7420

# Or set a custom daemon URL
export BOS_DAEMON_URL=http://127.0.0.1:7420
```

---

#### 2. `ModuleNotFoundError` on startup

```
ModuleNotFoundError: No module named 'fastapi'
```

**Cause**: Core dependencies not installed, or the wrong Python environment is active.

**Fix**:
```bash
# Confirm which Python is being used
which python3
python3 -m pip list | grep fastapi

# Re-install deps
pip install -r requirements/core.txt
```

---

#### 3. `BOS_CLUSTER_KEY must be set in production`

```
ConfigValidationError: BOS_CLUSTER_KEY must be set in production
```

**Cause**: `BOS_STRICT_CONFIG=true` and `BOS_CLUSTER_KEY` is empty.

**Fix**:
```bash
export BOS_CLUSTER_KEY="your-strong-secret-key-here"
# For dev only, you can disable strict mode:
export BOS_STRICT_CONFIG=false
```

---

#### 4. Port 7420 already in use

```
OSError: [Errno 48] Address already in use
```

**Cause**: A previous daemon instance is still running, or another process has the port.

**Fix**:
```bash
# Find the process
lsof -i :7420
# Kill it by PID
kill <PID>
# Then restart the daemon
PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" \
uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420
```

---

#### 5. Worker stuck in `PENDING` state

A task submitted via `bos task submit` remains in `PENDING` indefinitely.

**Cause**: No worker is registered or all workers have exhausted their EU budget.

**Fix**:
```bash
# Check worker states
bin/bos swarm radar

# If all workers show 0 EU budget remaining, they need to be recharged
bin/bos call bos://economy/ledger/balance

# Check D-Execution logs in daemon terminal for orchestration errors
# Increase verbosity:
export BOS_LOG_LEVEL=DEBUG
PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" \
uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420
```

---

### Diagnostic Commands

```bash
# Full system status
bin/bos status

# Check all known BOS-URI routes
bin/bos call bos://microkernel/routes/list

# Check economy health
bin/bos call bos://economy/ledger/balance

# Verify D-Memory index
bin/bos call bos://memory/nks/status

# View P2P network topology
bin/bos swarm nodes

# Enable debug logging on next daemon start
export BOS_DEBUG=1 BOS_LOG_LEVEL=DEBUG
PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" \
uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420 2>&1 | tee /tmp/bos-debug.log
```

---

## See Also

- [GETTING_STARTED.md](../00-overview/05-getting-started.md) — first-time setup
- [CLI_GUIDE.md](../30-user-guides/33-cli-guide.md) — full command reference
- [ARCHITECTURE_SIMPLIFIED.md](../50-reference/53-architecture-simplified.md) — system internals
- [40-operations/deployment/45-detailed-deployment.md](./archive/45-detailed-deployment.md) — advanced deployment
- [40-operations/troubleshooting/60-troubleshooting-guide.md](./60-troubleshooting-guide.md) — extended troubleshooting
