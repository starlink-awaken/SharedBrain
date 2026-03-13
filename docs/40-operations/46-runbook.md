# B-OS Operations Runbook

**Audience**: SRE / On-call engineer  
**System**: SharedBrain B-OS Daemon (`sharedbrain-bos`)  
**Namespace**: `sharedbrain` (production), `bos-system` (alerting resources)  
**Metrics port**: `7420/metrics`  
**Health port**: `8080/health`

---

## Quick Reference

| Command | Purpose |
|---|---|
| `kubectl get pods -n sharedbrain -l app=sharedbrain-bos` | List daemon pods |
| `kubectl logs -n sharedbrain -l app=sharedbrain-bos --tail=100` | Tail daemon logs |
| `curl http://bos:7420/health` | Full health check |
| `curl http://bos:8080/health/simple` | Liveness probe (fast) |
| `curl http://bos:7420/metrics` | Prometheus metrics |
| `bos daemon status` | CLI status summary |

---

## Backup Restore Procedure

**Trigger**: Data corruption detected, or explicit restore request.

1. Identify available backups:
   ```bash
   kubectl exec -n sharedbrain $(kubectl get pod -n sharedbrain -l app=bos-backup -o name | head -1) \
     -- ls -lh /backup/
   ```

2. Stop daemon to prevent writes:
   ```bash
   kubectl scale deploy/sharedbrain-bos -n sharedbrain --replicas=0
   # Wait for pod to terminate
   kubectl wait --for=delete pod -l app=sharedbrain-bos -n sharedbrain --timeout=60s
   ```

3. Restore the chosen backup:
   ```bash
   BACKUP_DATE="YYYY-MM-DD"  # Set this
   kubectl exec -n sharedbrain bos-restore-job -- \
     tar xzf /backup/${BACKUP_DATE}.tar.gz -C /app/data
   ```

4. Verify restore integrity:
   ```bash
   kubectl exec -n sharedbrain bos-restore-job -- \
     python3 -c "
   from nucleus.Z_Microkernel.mesh.discovery.distributed_discovery import Discovery
   snap = Discovery.list_all()
   print(f'Restore OK — {len(snap)} nodes registered')
   "
   ```

5. Restart daemon:
   ```bash
   kubectl scale deploy/sharedbrain-bos -n sharedbrain --replicas=1
   kubectl rollout status deploy/sharedbrain-bos -n sharedbrain
   ```

---

## SIGTERM / Pod Killed

**Trigger**: `BOSDaemonDown` alert fires, or pod restart detected.

1. Check if shutdown was graceful:
   ```bash
   kubectl logs -n sharedbrain -l app=sharedbrain-bos --previous | grep -i "graceful\|shutdown\|SIGTERM"
   ```

2. Check for OOMKill:
   ```bash
   kubectl describe pod -n sharedbrain -l app=sharedbrain-bos | grep -A5 "Last State\|OOMKilled"
   ```

3. If not graceful, check for data corruption:
   ```bash
   kubectl exec -n sharedbrain $(kubectl get pod -n sharedbrain -l app=sharedbrain-bos -o name) -- \
     python3 -c "
   import sqlite3, sys
   con = sqlite3.connect('/app/data/discovery.db')
   rows = con.execute('PRAGMA integrity_check').fetchall()
   ok = len(rows) == 1 and rows[0][0] == 'ok'
   print('Integrity:', rows[0][0])
   sys.exit(0 if ok else 1)
   "
   ```

4. Review recent OTel traces in Jaeger/Tempo for the span immediately before crash.

5. If repeated restarts (`RESTARTS > 3`), check resource limits:
   ```bash
   kubectl top pod -n sharedbrain -l app=sharedbrain-bos
   ```

---

## Backup Failure Response

**Alert**: `BOSBackupFailed` fires after backup CronJob hasn't run in 25 hours.

1. Check CronJob status:
   ```bash
   kubectl get cronjob bos-backup -n sharedbrain
   kubectl describe cronjob bos-backup -n sharedbrain
   ```

2. Check last job logs:
   ```bash
   kubectl logs -n sharedbrain job/$(kubectl get jobs -n sharedbrain --sort-by=.metadata.creationTimestamp \
     -l app=bos-backup -o name | tail -1 | cut -d/ -f2)
   ```

3. Trigger a manual backup immediately:
   ```bash
   kubectl create job manual-backup-$(date +%Y%m%d%H%M) \
     --from=cronjob/bos-backup -n sharedbrain
   ```

4. Monitor the manual job:
   ```bash
   kubectl logs -n sharedbrain -f job/manual-backup-$(date +%Y%m%d%H%M)
   ```

5. Confirm backup file written:
   ```bash
   kubectl exec -n sharedbrain bos-backup-pod -- ls -lh /backup/ | tail -5
   ```

---

## Domain Restart

Restart a specific B-OS domain by name:

```bash
bos domain restart D-<Name>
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



# Example:
bos domain restart D-Execution
bos domain restart D-Memory
```

To restart all domains gracefully:
```bash
kubectl rollout restart deploy/sharedbrain-bos -n sharedbrain
kubectl rollout status deploy/sharedbrain-bos -n sharedbrain
```

---

## Config Reload (SIGHUP)

Reload daemon configuration without a full restart:

```bash
# Via CLI
bos daemon reload-config

# Via signal (find PID first)
BOS_PID=$(kubectl exec -n sharedbrain \
  $(kubectl get pod -n sharedbrain -l app=sharedbrain-bos -o name | head -1) \
  -- cat /tmp/bos_daemon.pid 2>/dev/null || echo "")

kubectl exec -n sharedbrain \
  $(kubectl get pod -n sharedbrain -l app=sharedbrain-bos -o name | head -1) \
  -- kill -HUP ${BOS_PID}
```

Verify reload via logs:
```bash
kubectl logs -n sharedbrain -l app=sharedbrain-bos --tail=20 | grep -i "reload\|config"
```

---

## High Latency Investigation

**Alert**: `BOSHighLatency` — p95 > 2s for 10 minutes.

1. Check current p95 latency from Prometheus:
   ```bash
   curl -s http://bos:7420/metrics | grep "bos_http_request_duration_seconds"
   ```

2. Identify the slowest endpoints:
   ```bash
   curl -s http://bos:7420/metrics | grep 'bos_http_request_duration' | sort -t= -k2 -rn | head -10
   ```

3. Check worker pool saturation:
   ```bash
   bos worker status
   # or
   curl -s http://bos:7420/health | python3 -m json.tool | grep -A5 '"workers"'
   ```

4. Check active/stalled tasks:
   ```bash
   bos task list --status=running
   bos task list --status=pending
   ```

5. Check OTel traces in Jaeger/Grafana Tempo for `bos.rpc_dispatch` spans with `duration > 2s`.

6. Check database health (slow SQLite PRAGMA):
   ```bash
   curl -s http://bos:7420/health | python3 -m json.tool | grep -A5 '"database"'
   ```

7. If worker pool is saturated, scale up temporarily:
   ```bash
   kubectl scale deploy/sharedbrain-bos -n sharedbrain --replicas=3
   ```

---

## Structured Log Access

Logs are emitted as JSON Lines (JSONL) to both stderr and file.

**Tail live logs** (Kubernetes):
```bash
kubectl logs -n sharedbrain -l app=sharedbrain-bos -f | python3 -m json.tool
```

**Filter by level**:
```bash
kubectl logs -n sharedbrain -l app=sharedbrain-bos | python3 -c "
import sys, json
for line in sys.stdin:
    try:
        rec = json.loads(line)
        if rec.get('level') in ('ERROR', 'CRITICAL'):
            print(json.dumps(rec, indent=2))
    except Exception:
        pass
"
```

**Log files on pod** (PVC mount at `/app/logs`):
```bash
kubectl exec -n sharedbrain bos-daemon-xxx -- ls -lh /app/logs/
kubectl exec -n sharedbrain bos-daemon-xxx -- tail -50 /app/logs/bos_bos_daemon.jsonl
```

Override log directory:
```bash
# Set BOS_LOG_DIR env var in deployment to point to PVC
env BOS_LOG_DIR=/app/logs bos daemon start
```

---

## OTel Traces

Traces are exported to the OTLP collector configured via `OTEL_EXPORTER_OTLP_ENDPOINT`.  
Key spans to watch:

| Span | Description |
|---|---|
| `bos.health_check` | Full health check duration + component status |
| `bos.rpc_dispatch` | RPC route dispatch — includes `rpc.uri` attribute |
| `bos.session_create` | Session creation — includes `session.role_id` |
| HTTP auto-spans | All routes auto-instrumented by FastAPIInstrumentor |

---

## Escalation

1. **P0** (daemon down, backup failed): Page on-call immediately
2. **P1** (high latency, error rate): Slack `#bos-ops` channel
3. **P2** (degraded components): Create ticket, monitor for 30 min

---

*Last updated: 2025 | Maintained by the SharedBrain SRE team*
