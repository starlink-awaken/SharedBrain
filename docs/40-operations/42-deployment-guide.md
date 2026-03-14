---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L3
Summary: Recommended deployment path for SharedBrain B-OS operators and maintainers.
Tags:
- operations
- deployment
- daemon
- production
---

## 0. 形式化摘要 ≝

```logic
Document(DeploymentGuide) :
    Define(Goal)    : 提供当前推荐的 SharedBrain B-OS 部署路径
    Define(Scope)   : 环境变量、端口、配置文件、健康检查和监控入口
□ (Deployment_Runnable ↔ Operators_can_boot_and_verify_a_daemonized_system)
Constraint: "[!!] Deployment docs must point to current file names and supported entrypoints"
```

## 🤖 AI Semantic Context

> **AI 指引**: 需要解释如何部署、配置 daemon 或接入监控时优先使用本页。
>
> **使用时机**:
> 1. 开发者或运维人员准备部署系统时
> 2. 需要了解部署后健康验证与配置入口时
>
> **禁止行为**:
> - 不要引用历史归档文件作为推荐部署入口
# Deployment Guide

> **Version**: 5.4.1  
> **Audience**: Developers and operators deploying SharedBrain B-OS  
> **Prerequisites**: Complete [GETTING_STARTED.md](../00-overview/05-getting-started.md) first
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
