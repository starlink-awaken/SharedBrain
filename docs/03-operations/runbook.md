---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L3
Summary: On-call runbook for SharedBrain B-OS incidents, backups, and service recovery.
Tags:
- operations
- runbook
- incident-response
- recovery
---

## 0. 形式化摘要 ≝

```logic
Document(OperationsRunbook) :
    Define(Goal)    : 为值班工程师提供可执行的恢复与应急流程
    Define(Scope)   : 备份恢复、故障响应、服务重启与运行验证
□ (Runbook_Usable ↔ Oncall_can_follow_a_stepwise_recovery_path)
Constraint: "[!!] Runbook steps must remain operationally actionable"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户需要值班处理流程、恢复步骤或事故响应路径时，优先使用本页。
>
> **使用时机**:
> 1. 发生备份、恢复或线上故障事件时
> 2. 需要制定值班手册或应急响应脚本时
>
> **禁止行为**:
> - 不要把策略性建议替代为可执行步骤；runbook 必须保留操作顺序

# B-OS Operations Runbook

**Audience**: SRE / On-call engineer  
**System**: SharedBrain B-OS Daemon (`sharedbrain-bos`)  
**Namespace**: `sharedbrain` (production), `bos-system` (alerting resources)  
**Metrics port**: `7420/metrics`  
**Health port**: `8080/health`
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

## Live CLI Observability Surfaces

Use `bos pulse --follow` for canonical live monitoring.
`bos monitor` remains available as a compatibility alias.
Use `bos dashboard` when you need the full-screen interactive control center.

```bash
bos pulse --follow
bos dashboard
```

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
## Escalation

1. **P0** (daemon down, backup failed): Page on-call immediately
2. **P1** (high latency, error rate): Slack `#bos-ops` channel
3. **P2** (degraded components): Create ticket, monitor for 30 min

---

*Last updated: 2025 | Maintained by the SharedBrain SRE team*
