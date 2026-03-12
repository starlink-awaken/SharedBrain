---
Type: Documentation
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Layer: L4
Summary: 'SharedBrain B-OS Operator Manual - daily operations, incident response, and troubleshooting'
Tags:
- operator-manual
- operations
- runbook
Authority: docs/AGENTS.md
---

# SharedBrain B-OS Operator Manual

Version 2.0.0 | Covers B-OS v5.4.x (Epoch Beta, Phase Immune and Dreaming)

*"你的意图，是它进化的唯一动力。"*

---

## Table of Contents

1. Core Philosophy
2. Feeding Intent
3. Daily Health Check Procedure
4. Port Reference Table
5. Log Monitoring and Alerting Thresholds
6. Capacity Thresholds
7. Backup and Restore for SQLite Databases
8. Incident Response Runbook
9. Common Troubleshooting
10. Phagocytosis Control

---

## 1. Core Philosophy

In SharedBrain B-OS you are **@Prime** — the intent-giver, not the code-writer.
The system's **Intent Metabolic System (IMS)** automatically decomposes, routes,
and executes tasks. Your role is to:

- Feed the system high-quality intent
- Monitor metabolic health and capacity
- Respond to daemon crashes and resource exhaustion
- Maintain data integrity via periodic backups

The system is alive. Treat it accordingly.

---

## 2. Feeding Intent

### 2.1 CLI (preferred)

```bash
# Submit intent
./bin/bos intent "Refactor D-Memory to optimise EU consumption"

# Check active metabolic particles
./bin/bos tasks

# View system status dashboard
./bin/bos status
```

### 2.2 Direct BOS-URI call

```bash
# Digest an intent
./bin/bos call bos://execution/intent/digest \
  '{"raw_intent": "Optimise EU consumption in D-Memory", "priority": "high"}'

# Query EU balance
./bin/bos call bos://economy/ledger/balance '{}'

# Query swarm radar
./bin/bos call bos://execution/swarm/radar '{}'

# Query fact graph
./bin/bos call bos://memory/fact_graph/query '{"query": "architecture decisions"}'
```

### 2.3 Intent digestion modes

| Mode | Trigger keywords | LLM used |
|------|-----------------|----------|
| **Static** | `architecture`, `refactor`, `restructure` | Preset Symphony template |
| **Dynamic** | Complex or ambiguous intent | `qwen3-coder` or `llama3` via Ollama |

### 2.4 Task lifecycle

The lifecycle for every metabolic particle is:

    SUBMITTED -> DIGESTED -> QUEUED -> EXECUTING -> SYNTHESIZED
                                          |
                                       FAILED  (see section 8)

Query the task ledger directly:

```bash
sqlite3 organs/D-Execution/data/tasks.db \
  "SELECT id, stage, intent_raw, created_at
   FROM metabolic_particles
   WHERE stage != 'synthesized'
   ORDER BY created_at DESC LIMIT 20;"
```

---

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

---

## 4. Port Reference Table

| Port | Service | Env override | Protocol | Notes |
|------|---------|-------------|----------|-------|
| **7420** | B-OS REST API | `BOS_API_PORT` | HTTP/JSON | Primary interface for all BOS-URI calls |
| **8080** | Health server | `BOS_HEALTH_PORT` | HTTP/JSON | Liveness probe; `GET /health` |
| **7421** | MCP SSE server | `BOS_MCP_PORT` | HTTP + SSE | Model Context Protocol for AI clients |

All ports bind to `127.0.0.1` by default. Set `BOS_API_HOST=0.0.0.0` to expose
externally — only behind a reverse proxy with authentication.

**Port conflict resolution:**

```bash
# Check what process owns port 7420
lsof -i :7420

# Override to a free port for this session
BOS_API_PORT=7425 ./bin/bos daemon start
```

---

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

---

## 6. Capacity Thresholds

### Worker pool

Default: **4 concurrent workers** (configurable via `BOS_WORKER_COUNT`).

| Metric | Healthy | Warning | Action |
|--------|---------|---------|--------|
| `active_workers` | 1 to 8 | 0 with tasks queued | Restart swarm |
| `active_workers` | — | == `max_workers` for 5+ min | Scale up or reduce load |
| Worker crash rate | 0 | > 2 per hour | Check worker logs |

```bash
# Check current worker state
./bin/bos call bos://execution/swarm/radar '{}'

# Check environment override
echo "Worker count: ${BOS_WORKER_COUNT:-4 (default)}"
```

### Task queue depth

| Queue depth | Status | Action |
|-------------|--------|--------|
| 0 to 10 | Normal | None |
| 11 to 50 | Busy | Monitor; consider scaling workers |
| 51 to 200 | Overloaded | Pause intent submission; scale workers |
| Over 200 | Critical | Emergency: drain queue, investigate root cause |

### Memory and disk usage

```bash
# Check daemon process memory (RSS column)
ps aux | grep uvicorn

# Check SQLite database sizes
du -sh organs/D-Execution/data/*.db
du -sh organs/D-Memory/data/*.db
```

| Resource | Warning | Critical |
|----------|---------|---------|
| Daemon RSS | > 1 GB | > 3 GB |
| `tasks.db` | > 500 MB | > 2 GB |
| `fact_graph.db` | > 1 GB | > 5 GB |
| Total `data/` tree | > 10 GB | > 50 GB |

---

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
| `organs/D-Memory/data/nks_graph.db` | Neuro-knowledge structure |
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
  "organs/D-Memory/data/nks_graph.db"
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

---

## 8. Incident Response Runbook

### 8.1 Daemon crash: restart and verify

**Symptoms**: `./bin/bos status` shows all ports as not OK.
`curl http://127.0.0.1:7420/health` returns `Connection refused`.

```bash
# 1. Confirm daemon is not running
pgrep -a -f uvicorn | grep bos_daemon || echo "Daemon not found - safe to restart"

# 2. Check for orphan processes holding ports
lsof -i :7420
lsof -i :8080
lsof -i :7421

# 3. Terminate any orphan process (use the PID from lsof output above)
#    Example: kill 12345

# 4. Read the crash log to understand what failed
tail -50 logs/bos_daemon.log

# 5. Restart the daemon
./bin/bos daemon start

# 6. Wait for startup (typically 5 to 15 seconds)
sleep 10

# 7. Verify all services are healthy
./bin/bos status
curl -s http://127.0.0.1:7420/health | python3 -m json.tool

# 8. Confirm task queue is intact
./bin/bos tasks
```

**If daemon crashes again on restart**, run these diagnostics:

```bash
# Check for broken Python dependencies
pip check

# Check database integrity
sqlite3 organs/D-Execution/data/tasks.db "PRAGMA integrity_check;"

# Run daemon in foreground with verbose output
BOS_LOG_LEVEL=DEBUG python3 -m uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420
```

### 8.2 MCP connection refused

**Symptoms**: AI client (Claude Desktop, Cursor, etc.) cannot connect to
the MCP server at `http://localhost:7421/mcp`.

```bash
# Check MCP health directly
curl -s http://127.0.0.1:7421/health

# Check which port MCP is configured on
echo "MCP port: ${BOS_MCP_PORT:-7421}"

# Check for a process already using that port
lsof -i :7421

# Restart MCP server
./bin/bos mcp stop
sleep 2
./bin/bos mcp start
sleep 5

# Verify
./bin/bos mcp status
```

### 8.3 Worker pool unresponsive

**Symptoms**: Tasks show `QUEUED` but never transition to `EXECUTING`.
Swarm radar shows `active_workers: 0`.

```bash
# Confirm swarm state
./bin/bos call bos://execution/swarm/radar '{}'

# Find tasks stuck executing for more than 30 minutes
sqlite3 organs/D-Execution/data/tasks.db \
  "SELECT id, stage, updated_at FROM metabolic_particles
   WHERE stage = 'executing'
   AND updated_at < datetime('now', '-30 minutes');"

# Reset stuck tasks back to QUEUED
sqlite3 organs/D-Execution/data/tasks.db \
  "UPDATE metabolic_particles SET stage = 'queued', worker_id = NULL
   WHERE stage = 'executing'
   AND updated_at < datetime('now', '-30 minutes');"

# Restart daemon to reinitialise the worker pool
./bin/bos daemon stop
sleep 3
./bin/bos daemon start
```

### 8.4 EU balance exhausted

**Symptoms**: New tasks fail immediately with `InsufficientFundsError`.
EU balance shows zero or near-zero.

```bash
# Check current balance
./bin/bos call bos://economy/ledger/balance '{}'

# List running tasks to find top EU consumer
./bin/bos tasks

# Cancel a specific task by its ID
./bin/bos call bos://execution/task/cancel '{"task_id": "<TASK-ID>"}'
```

### 8.5 Database corruption detected

```bash
# Check integrity (expected healthy output: "ok")
sqlite3 organs/D-Execution/data/tasks.db "PRAGMA integrity_check;"

# If corrupted, restore from backup
./bin/bos daemon stop

cp "$HOME/bos-backups/<latest>/tasks.db" organs/D-Execution/data/tasks.db
rm -f organs/D-Execution/data/tasks.db-wal
rm -f organs/D-Execution/data/tasks.db-shm

./bin/bos daemon start
./bin/bos status
```

---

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

---

## 10. Phagocytosis Control

The phagocytosis pipeline absorbs legacy code assets and integrates their logic
into the current B-OS structure.

```bash
# Place assets in the intake directory
mv old_module.py support/trash/

# Trigger phagocytosis (process up to 10 files per run)
python3 -m bin.total_phagocytosis --limit 10
```

**Pipeline stages**: Scan → Extract logic → L3 refactor → Immunity audit → Archive

Monitor progress in the task queue:

```bash
./bin/bos tasks
```

Look for tasks whose intent contains `phagocyte` or `absorb`. The run is
complete when all injected tasks reach the `synthesized` stage.

---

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
