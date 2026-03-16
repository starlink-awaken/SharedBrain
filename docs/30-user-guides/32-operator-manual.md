---
Type: Documentation
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Layer: L4
Summary: SharedBrain B-OS Operator Manual - daily operations, incident response, and
  troubleshooting
Tags:
- operator-manual
- operations
- runbook
Authority: docs/AGENTS.md
---

# SharedBrain B-OS Operator Manual

Version 2.0.0 | Covers B-OS v5.4.x (Epoch Beta, Phase Immune and Dreaming)

*"你的意图，是它进化的唯一动力。"*
## 1. Core Philosophy

In SharedBrain B-OS you are **@Prime** — the intent-giver, not the code-writer.
The system's **Intent Metabolic System (IMS)** automatically decomposes, routes,
and executes tasks. Your role is to:

- Feed the system high-quality intent
- Monitor metabolic health and capacity
- Respond to daemon crashes and resource exhaustion
- Maintain data integrity via periodic backups

The system is alive. Treat it accordingly.
## 3. Daily Health Check Procedure

Run this procedure at the start of each working session before submitting new intent.

### Step 1 — Daemon liveness

```bash
./bin/bos status
```

Expected output confirms three healthy ports: 7420 (API), 7421 (MCP), 8080 (health).
If any port is not responding, proceed to section 8.

### Step 2 — Health endpoint deep check

```bash
curl -s http://127.0.0.1:7420/health | python3 -m json.tool
```

Expected response structure:

```json
{
  "status": "healthy",
  "daemon":  { "status": "healthy", "uptime_seconds": 3600 },
  "workers": { "status": "healthy", "active_count": 4 },
  "mcp":     { "status": "healthy", "port": 7421 }
}
```

Any sub-component reporting `"status": "unhealthy"` requires investigation
before submitting new work.

### Step 3 — Active particle count

```bash
./bin/bos tasks
```

Concern: more than 50 particles stuck in `EXECUTING` for over 30 minutes.
Action: check worker pool (section 6) and recent logs (section 5).

### Step 4 — EU balance check

```bash
./bin/bos call bos://economy/ledger/balance '{}'
```

If balance drops below 10 percent of maximum, investigate runaway tasks.

### Step 5 — Swarm radar

```bash
./bin/bos call bos://execution/swarm/radar '{}'
```

Verify `active_workers` is between 2 and 8. Zero workers with queued tasks
indicates a swarm startup failure.

### Step 6 — Recent execution log

```bash
./bin/bos call bos://execution/log '{"limit": 20}'
```

The same error appearing 3+ times indicates a systemic issue requiring action.
## 5. Log Monitoring and Alerting Thresholds

### Log locations

| Component | Log location |
|-----------|-------------|
| Daemon (API) | `logs/bos_daemon.log` or stdout of the `uvicorn` process |
| MCP server | `logs/mcp_server.log` |
| Worker pool | Structured JSON via D-Execution domain logging |
| Health server | stderr of the health subprocess |

### Watching logs live

```bash
# Tail daemon log
tail -f logs/bos_daemon.log

# Filter for errors only
tail -f logs/bos_daemon.log | grep -E "ERROR|CRITICAL|FAILED"
```

### Alerting thresholds

| Metric | Warning | Critical | Action |
|--------|---------|---------|--------|
| Failed tasks per hour | > 5 | > 20 | Check logs for error pattern |
| Tasks stuck in EXECUTING | > 10 for 30 min | > 30 for 30 min | Restart worker pool |
| EU balance drop rate | > 100 EU/min | > 500 EU/min | Cancel runaway task |
| API response time p99 | > 2 s | > 10 s | Check system load |
| Health endpoint unhealthy | — | Any occurrence | Immediate incident response |
| CRITICAL log entry | — | Any occurrence | Immediate investigation |
| Disk usage of `data/` | > 80% | > 95% | Archive old databases |
## 7. Backup and Restore for SQLite Databases

B-OS state lives in SQLite databases distributed across domain `data/`
directories. All databases use WAL (Write-Ahead Log) mode — they can be backed
up safely while the daemon is running using `sqlite3 .backup`.

### Key databases

| Path | Contents |
|------|----------|
| `organs/D-Execution/data/tasks.db` | All task history, stages, and results |
| `organs/D-Execution/data/execution.db` | Worker assignments and runs |
| `organs/D-Memory/data/fact_graph.db` | Persistent knowledge facts |
| `data/db/organs/memory/nks_graph.db` | Neuro-knowledge structure |
| `organs/D-Memory/data/traces.db` | Execution trace history |
| `data/sessions.db` | Session history |
| `data/discovery.db` | Node discovery records |

### Backup procedure

```bash
#!/usr/bin/env bash
# backup_bos.sh — safe online backup using SQLite .backup command
# Schedule daily via cron or run manually before major changes

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="$HOME/bos-backups/$TIMESTAMP"
mkdir -p "$BACKUP_DIR"

BOS_ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"

DATABASES=(
  "organs/D-Execution/data/tasks.db"
  "organs/D-Execution/data/execution.db"
  "organs/D-Memory/data/fact_graph.db"
  "data/db/organs/memory/nks_graph.db"
  "organs/D-Memory/data/traces.db"
  "data/sessions.db"
  "data/discovery.db"
)

for rel_path in "${DATABASES[@]}"; do
  db_path="$BOS_ROOT/$rel_path"
  if [ -f "$db_path" ]; then
    name=$(basename "$db_path")
    sqlite3 "$db_path" ".backup $BACKUP_DIR/$name"
    echo "Backed up: $name"
  fi
done

echo "Backup complete: $BACKUP_DIR"
```

**Important**: Use `sqlite3 .backup` rather than `cp`. The backup command
flushes WAL pages atomically. Copying a live WAL-mode database file with `cp`
can produce a corrupt backup.

### Restore procedure

```bash
# Step 1: Stop the daemon before restoring
./bin/bos daemon stop

# Step 2: Copy the backup file into place
cp "$HOME/bos-backups/<timestamp>/tasks.db" organs/D-Execution/data/tasks.db

# Step 3: Remove stale WAL/SHM files (they belong to the previous session)
rm -f organs/D-Execution/data/tasks.db-wal
rm -f organs/D-Execution/data/tasks.db-shm

# Step 4: Restart
./bin/bos daemon start

# Step 5: Verify
./bin/bos status
./bin/bos tasks
```

### Automated backup via cron

```cron
# Daily backup at 02:00 local time
0 2 * * * "$(git -C ~ rev-parse --show-toplevel 2>/dev/null || echo /opt/sharedbrain)"/bin/backup_bos.sh >> /tmp/bos_backup.log 2>&1

# Keep only the last 30 days of backups
0 3 * * 0 find $HOME/bos-backups -maxdepth 1 -type d -mtime +30 -exec rm -rf {} +
```
## 9. Common Troubleshooting

### 9.1 Daemon will not start

| Symptom | Likely cause | Fix |
|---------|-------------|-----|
| `Address already in use :7420` | Previous daemon still running | Run `lsof -i :7420` then terminate that PID |
| `ModuleNotFoundError` | Missing Python dependency | Run `pip install -r requirements.txt` |
| `unable to open database file` | Bad permissions on `data/` | Run `chmod -R u+rw organs/*/data/` |
| Immediate exit, no log output | Python syntax error in changed file | Run `python3 -m py_compile <file>` |
| `ImportError: cannot import name` | Broken domain symlink | Run `ls -la organs/D_*` and verify all are valid symlinks |

**Full diagnostic sequence:**

```bash
# Test the import chain
python3 -c "from bos_daemon.api import app; print('imports OK')"

# Run with verbose logging to observe the startup sequence
BOS_LOG_LEVEL=DEBUG ./bin/bos daemon start

# Verify all domain symlinks are intact
ls -la organs/ | grep "^l"
```

### 9.2 MCP connection refused quick checklist

| Check | Command |
|-------|---------|
| Is MCP process running? | `pgrep -a -f mcp_server` |
| Port in use by another process? | `lsof -i :7421` |
| Port override in environment? | `echo "${BOS_MCP_PORT:-7421}"` |
| Check MCP startup log | `tail -20 logs/mcp_server.log` |

### 9.3 Test suite failures

```bash
# Run the full test suite
python3 -m pytest tests/ -x -q

# Run tests for a single domain
python3 -m pytest tests/unit/organs/D-Execution/ -v

# Diagnose missing symlinks (most common import failure)
ls -la organs/D_Execution   # Should read: D_Execution -> D-Execution

# Recreate a missing symlink
cd organs && ln -s D-Execution D_Execution && cd ..

# Check for test collection errors
python3 -m pytest tests/ --collect-only 2>&1 | grep "ERROR"
```

### 9.4 BOS-URI call returns "route not found"

The BOS-URI format requires exactly three path segments: `domain/resource/action`.

```
Correct: bos://execution/intent/digest
Wrong:   bos://execution/digest          (missing resource segment)
Wrong:   bos://execution/intent/digest/  (trailing slash)
```

```bash
# Verify daemon is up and all domains loaded
./bin/bos status

# Test with a known-good URI
./bin/bos call bos://execution/task/list '{}'
```

### 9.5 High EU consumption

```bash
# Identify top EU consumers from the task list
./bin/bos tasks

# Cancel the offending task
./bin/bos call bos://execution/task/cancel '{"task_id": "<ID>"}'
```
## 11. Smoke Testing

Run these commands after every fresh deployment to verify the system is
operational end-to-end.

### 11.1 Docker Compose deployment

```bash
# Start the stack
docker compose up -d

# Wait for daemon to become healthy (up to 60 s)
timeout 60 bash -c 'until curl -sf http://localhost:7420/health/simple; do sleep 2; done'

# Verify health endpoint returns status
curl -s http://localhost:7420/health | python3 -m json.tool

# Verify readiness probe (returns 200 when fully initialised)
curl -sf http://localhost:7420/ready && echo "READY"

# Quick RPC smoke call
curl -s -X POST http://localhost:7420/bos/rpc \
  -H "Content-Type: application/json" \
  -d '{"method":"ping","params":{}}' | python3 -m json.tool

# Check metrics endpoint is reachable
curl -sf http://localhost:7420/metrics | head -5

# Tear down
docker compose down
```

### 11.2 Kubernetes deployment

```bash
# Apply manifests
kubectl apply -f deployment/k8s/

# Wait for pod to be ready
kubectl wait --for=condition=ready pod -l app=sharedbrain-bos --timeout=120s

# Port-forward and smoke-test
kubectl port-forward svc/sharedbrain-bos 7420:7420 &
PF_PID=$!
sleep 3

curl -s http://localhost:7420/health | python3 -m json.tool
curl -sf http://localhost:7420/ready && echo "READY"

kill $PF_PID
```

### 11.3 Automated smoke test via pytest

The contract test suite validates the API surface without requiring a running
server — safe to execute in CI immediately after install:

```bash
python3 -m pytest tests/unit/nucleus/Z-Microkernel/ \
  -q --override-ini="addopts=" --tb=short -v
```

Expected output: all tests pass or skip (no failures).

---

*Last updated: 2026-01-15 | Maintainer: @Prime | Version: 2.0.0*
