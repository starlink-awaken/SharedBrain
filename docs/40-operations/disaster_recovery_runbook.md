# Disaster Recovery Runbook — SharedBrain B-OS

> **Owner:** @Prime · **Last updated:** 2026-07-01 · **Review cycle:** Quarterly

---

## 1. Recovery Objectives

| Metric | Target | Measured By |
|--------|--------|-------------|
| **RPO** (Recovery Point Objective) | ≤ 1 hour | Time since last verified backup |
| **RTO** (Recovery Time Objective) | ≤ 15 minutes | Time from incident declaration to service restoration |
| **MTTR** (Mean Time to Recovery) | ≤ 30 minutes | Rolling 90-day average across all P1 incidents |

### Service Level Tiers

| Tier | Components | RPO | RTO |
|------|-----------|-----|-----|
| **Tier 0 — Critical** | BOS Daemon API (`:7420`), MCP Server (`:7421`) | 5 min | 5 min |
| **Tier 1 — Essential** | D-Memory, D-Execution, D-Governance | 15 min | 10 min |
| **Tier 2 — Important** | D-Immunity, D-Monitoring, D-Economy | 1 hour | 30 min |
| **Tier 3 — Deferrable** | D-Logos, D-Genesis, D-Harvest | 4 hours | 2 hours |

---

## 2. Backup Procedures

### 2.1 Automated Backup Schedule

| Data Store | Method | Frequency | Retention | Script |
|-----------|--------|-----------|-----------|--------|
| SQLite databases (`data/db/`) | `sqlite3 .backup` | Every 15 min | 7 days | `scripts/backup_sqlite.sh` |
| Configuration (`config/`) | Git snapshot | Every commit | Permanent | Git history |
| Audit logs (`data/audit_log.db`) | WAL checkpoint + copy | Hourly | 90 days | `scripts/backup_audit.sh` |
| Federation ledger | CRDT state export | Every 5 min | 30 days | `scripts/backup_federation.sh` |
| Agent state (`data/agents/`) | Tar archive | Daily | 14 days | `scripts/backup_agents.sh` |

### 2.2 Manual Backup Commands

```bash
# Full system backup
./bin/bos backup --full --dest /backup/bos/$(date +%Y%m%d-%H%M%S)

# SQLite hot backup (non-blocking)
sqlite3 data/db/core/registry.db ".backup '/backup/registry-$(date +%s).db'"

# Configuration snapshot
git -C /Volumes/Work/Workspace/SharedBrain stash create "DR snapshot $(date)"

# Verify backup integrity
sha256sum /backup/bos/latest/*.db > /backup/bos/latest/checksums.sha256
```

### 2.3 Backup Verification

Run weekly (automated via cron):

```bash
# Restore to temp directory and verify
./bin/bos backup --verify --source /backup/bos/latest --dest /tmp/bos-verify
sqlite3 /tmp/bos-verify/registry.db "PRAGMA integrity_check;"
rm -rf /tmp/bos-verify
```

---

## 3. Restore Procedures

### 3.1 Full System Restore

**Precondition:** BOS daemon is stopped.

```bash
# Step 1: Stop all services
./bin/bos stop --force

# Step 2: Verify backup integrity
sha256sum -c /backup/bos/latest/checksums.sha256

# Step 3: Restore database files
cp /backup/bos/latest/registry.db data/db/core/registry.db
cp /backup/bos/latest/audit_log.db data/db/organs/immunity/audit_log.db
cp /backup/bos/latest/memory.db data/db/organs/memory/memory.db

# Step 4: Restore configuration
git checkout -- config/

# Step 5: Verify database integrity
sqlite3 data/db/core/registry.db "PRAGMA integrity_check;"
sqlite3 data/db/organs/immunity/audit_log.db "PRAGMA integrity_check;"

# Step 6: Restart services
./bin/bos start

# Step 7: Verify health
curl -sf http://localhost:8080/health | python3 -m json.tool
./bin/bos pulse --limit 5
```

### 3.2 Single Database Restore

```bash
# Stop dependent services
./bin/bos stop --organ D-Memory

# Restore from backup
cp /backup/bos/latest/memory.db data/db/organs/memory/memory.db
sqlite3 data/db/organs/memory/memory.db "PRAGMA integrity_check;"

# Restart organ
./bin/bos start --organ D-Memory

# Verify
curl -sf http://localhost:7420/api/v1/health/D-Memory
```

### 3.3 Point-in-Time Recovery (SQLite WAL)

```bash
# List available WAL checkpoints
ls -la /backup/bos/wal-archive/

# Restore base + replay WAL
cp /backup/bos/base/registry.db /tmp/pit-restore.db
sqlite3 /tmp/pit-restore.db "PRAGMA wal_checkpoint(TRUNCATE);"

# Verify and swap
sqlite3 /tmp/pit-restore.db "PRAGMA integrity_check;"
cp /tmp/pit-restore.db data/db/core/registry.db
```

---

## 4. Failover Checklist

### 4.1 Automated Failover (< 5 min)

| Step | Action | Owner | Timeout |
|------|--------|-------|---------|
| 1 | Health check detects failure | Prometheus + AlertManager | 30s |
| 2 | Alert fires (`BosAgentHeartbeatMissing`) | AlertManager | 30s |
| 3 | Standby daemon promoted | systemd / container orchestrator | 60s |
| 4 | DNS/load-balancer updated | Infra automation | 30s |
| 5 | Synthetic health probe passes | Monitoring | 60s |
| 6 | Federation peers re-sync | D-Governance CRDT merge | 120s |

### 4.2 Manual Failover

```bash
# On standby node:

# Step 1: Verify primary is unreachable
curl -sf --max-time 5 http://primary:8080/health || echo "Primary down"

# Step 2: Promote standby
export BOS_ROLE=primary
./bin/bos start --promote

# Step 3: Update federation peers
./bin/bos federation announce --self-as-primary

# Step 4: Verify
./bin/bos pulse --limit 5
curl -sf http://localhost:8080/health
```

---

## 5. Federation Re-sync After Split-Brain

Split-brain occurs when federation peers lose connectivity and accept independent writes.

### 5.1 Detection

```bash
# Check for divergent state
./bin/bos federation status --check-consistency

# List conflicting records
./bin/bos federation conflicts --format table
```

### 5.2 Resolution Procedure

```bash
# Step 1: Pause all writes on BOTH peers
./bin/bos federation pause --all-peers

# Step 2: Export CRDT state from both sides
./bin/bos federation export --peer primary --out /tmp/crdt-primary.json
./bin/bos federation export --peer secondary --out /tmp/crdt-secondary.json

# Step 3: Merge with conflict resolution (last-writer-wins + manual review)
./bin/bos federation merge \
    --base /tmp/crdt-primary.json \
    --incoming /tmp/crdt-secondary.json \
    --strategy lww \
    --conflicts-out /tmp/conflicts.json

# Step 4: Review and resolve manual conflicts
cat /tmp/conflicts.json | python3 -m json.tool
# Edit conflicts.json if needed, then:
./bin/bos federation resolve --input /tmp/conflicts.json

# Step 5: Apply merged state
./bin/bos federation apply --state /tmp/merged-state.json

# Step 6: Resume writes
./bin/bos federation resume --all-peers

# Step 7: Verify consistency
./bin/bos federation status --check-consistency
```

### 5.3 Prevention

- Prometheus alert `BosFederationPeerDisconnect` fires at 5 min disconnect
- Automatic CRDT merge runs on reconnection for non-conflicting changes
- Conflicting changes are queued for manual resolution
- Maximum independent write window: 30 minutes (configurable via `BOS_FEDERATION_MAX_PARTITION_SEC`)

---

## 6. Data Integrity Verification Post-Restore

### 6.1 Automated Verification Script

```bash
#!/bin/bash
# Run after every restore operation
set -euo pipefail

echo "=== B-OS Post-Restore Integrity Verification ==="

# SQLite integrity checks
for db in data/db/core/registry.db \
          data/db/organs/immunity/audit_log.db \
          data/db/organs/memory/memory.db; do
    if [ -f "$db" ]; then
        result=$(sqlite3 "$db" "PRAGMA integrity_check;" 2>&1)
        if [ "$result" = "ok" ]; then
            echo "[PASS] $db — integrity OK"
        else
            echo "[FAIL] $db — $result"
            exit 1
        fi
    else
        echo "[SKIP] $db — not found"
    fi
done

# Checksum verification
if [ -f /backup/bos/latest/checksums.sha256 ]; then
    sha256sum -c /backup/bos/latest/checksums.sha256 && \
        echo "[PASS] Checksum verification" || \
        { echo "[FAIL] Checksum mismatch"; exit 1; }
fi

# Service health
curl -sf http://localhost:8080/health > /dev/null && \
    echo "[PASS] Health endpoint responding" || \
    echo "[WARN] Health endpoint not responding (service may need start)"

# Federation state
./bin/bos federation status --check-consistency 2>/dev/null && \
    echo "[PASS] Federation consistency" || \
    echo "[WARN] Federation check skipped or failed"

echo "=== Verification complete ==="
```

### 6.2 Manual Verification Checklist

| Check | Command | Expected |
|-------|---------|----------|
| DB integrity | `sqlite3 <db> "PRAGMA integrity_check;"` | `ok` |
| Table counts | `sqlite3 <db> "SELECT COUNT(*) FROM <table>;"` | Non-zero, consistent with pre-incident |
| API health | `curl localhost:8080/health` | `{"status": "healthy"}` |
| Daemon API | `curl localhost:7420/api/v1/status` | 200 OK |
| MCP server | `curl localhost:7421/health` | 200 OK |
| Federation | `./bin/bos federation status` | All peers connected |
| Audit trail | `sqlite3 audit_log.db "SELECT MAX(timestamp) FROM audit_trail;"` | Recent timestamp |
| Pulse stream | `./bin/bos pulse --limit 3` | Events flowing |

---

## 7. Incident Communication Template

```
INCIDENT: [P1/P2/P3] — [Short description]
TIME: [UTC timestamp]
STATUS: [Investigating / Identified / Mitigating / Resolved]
IMPACT: [User-facing impact description]
NEXT UPDATE: [ETA]

TIMELINE:
- HH:MM — [Event]
- HH:MM — [Action taken]

ROOT CAUSE: [When known]
REMEDIATION: [Steps taken]
FOLLOW-UP: [Post-incident actions]
```

---

## 8. Contact & Escalation

| Level | Contact | Response Time |
|-------|---------|---------------|
| L1 — On-call | `@on-call` via PagerDuty | 5 min |
| L2 — Platform | `@platform-team` | 15 min |
| L3 — Architecture | `@Prime` | 30 min |

---

## Revision History

| Date | Author | Change |
|------|--------|--------|
| 2026-07-01 | @Prime | Initial DR runbook creation |
