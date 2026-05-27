---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-26'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/operations
Summary: Canonical on-call runbook for SharedBrain incident execution, continuity validation, and service recovery.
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

This page is the canonical executable path for on-call operators. Use it to run commands and validate continuity; if you need pulse/dashboard/health/status/alerts context before acting, switch to `docs/03-operations/monitoring.md`; if you need diagnosis or failure investigation before acting, switch to `docs/03-operations/troubleshooting.md`, then hand governance closure back to `docs/03-operations/ops-governance-workflow.md`.

## 🗺️ 位置与职责

本页位于 `docs/03-operations/`，负责 SharedBrain on-call runbook 的可执行步骤：backup、restore、restart、continuity validation 与 runtime recovery。
它面向值班工程师与 operator owner，保持命令链、验收证据与恢复顺序集中在同一处；治理闭环、审批记录与最终关闭条件回到 `ops-governance-workflow.md`。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `runbook.md` | canonical executable runbook | 需要执行恢复、回滚、重启或 continuity validation 时 |
| `ops-governance-workflow.md` | governance closure handoff | 需要补齐 approval、evidence filing、post-incident follow-up 或 done criteria 时 |
| `health-check.md` | health verification evidence | 需要补充 health endpoint、probe 或 live acceptance evidence 时 |
| `monitoring.md` | observability context | 需要查看 live metrics、pulse/dashboard 投影视图或 alert context 时 |
| `troubleshooting.md` | diagnosis and follow-up analysis | 需要 root cause 分析、failure investigation 或复盘输入时 |

## ✍️ 操作规范

- 本页保留可复制执行的命令链与 continuity procedure；不要把这些步骤迁回 workflow closure 页面。
- 当 incident/change 从命令执行转入 approval、evidence filing、post-incident owner 跟踪或 closure criteria 判定时，显式切换到 `docs/03-operations/ops-governance-workflow.md`。
- 更新命令、step 顺序或 acceptance 语义时，保持本页、兼容入口与 continuity truth artifact 叙事一致。

## 🔗 依赖关系

- 上级入口：`README.md`
- workflow closure：`ops-governance-workflow.md`
- health / observability：`health-check.md`、`monitoring.md`
- post-incident analysis：`troubleshooting.md`
- machine contract：`docs/04-releases/_truth/continuity-observability-contract.json`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/runbook.md
python3 -m pytest tests/unit/test_operations_workflow_runbook_boundaries.py::test_runbook_keeps_procedure_ownership_and_hands_closure_back_to_workflow tests/unit/test_public_docs_quality.py -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- 运营入口：`docs/03-operations/README.md`
- canonical executable path：`docs/03-operations/runbook.md`
- governance closure：`docs/03-operations/ops-governance-workflow.md`
- runtime evidence：`docs/03-operations/health-check.md`、`docs/03-operations/monitoring.md`
- 兼容入口：`docs/40-operations/46-runbook.md`

## 🔄 如何更新本文件

- 只在 runbook step、command、continuity acceptance 或 operator evidence 要求变化时更新本页。
- 若 closure handoff、approval artifact 或 post-incident ownership 发生变化，同时核对 `ops-governance-workflow.md` 与兼容入口页。
- 修改后运行本页列出的 pytest 与 `context_compiler` 校验，确认命令链仍可被公共文档门禁接受。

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
## Config Change Rollout

The CLI does not expose `bos daemon reload-config`. To apply config changes safely, restart the
running deployment and verify the replacement pod becomes healthy.

```bash
kubectl rollout restart deploy/sharedbrain-bos -n sharedbrain
kubectl rollout status deploy/sharedbrain-bos -n sharedbrain
kubectl logs -n sharedbrain -l app=sharedbrain-bos --tail=20
```

For local recovery outside Kubernetes, use the supported daemon lifecycle commands:
```bash
bos daemon stop
bos daemon start
bos daemon status
bos daemon logs
```

## Live CLI Observability Surfaces

Use `bos pulse --follow` for canonical live monitoring.
`bos monitor` remains available as a compatibility alias.
Use `bos dashboard` when you need the full-screen interactive control center.

```bash
bos pulse --follow
bos dashboard
```

## Continuity chain (store -> sync -> restore -> recover)

Use this ordered chain when validating continuity closure during incidents or drills.

1. **store**: backup archive exists and is listable from `/backup/`.
2. **sync**: a current backup job has succeeded and latest archive is visible.
3. **restore**: selected archive is restored and integrity check returns readable snapshot output.
4. **recover**: service rollout is healthy and live CLI stream confirms runtime activity.

Machine contract source: `docs/04-releases/_truth/continuity-observability-contract.json`.

## Continuity failure modes

Use this table to classify and respond to continuity failures. Vocabulary matches the continuity contract JSON.

| Step | Failure class | Operator decision |
|---|---|---|
| `store` | backup artifact missing or unreadable | Stop and re-establish backup existence before proceeding |
| `sync` | scheduled or manual backup job failed, or latest archive is stale | Re-run or repair sync before making restore claims |
| `restore` | restore command failed or integrity probe returned unreadable result | Treat state as untrusted; do not promote to recovery step |
| `recover` | rollout unhealthy or live pulse absent after restart | Treat service as not recovered; continue incident flow |

For each failure, use the commands in the corresponding section of this runbook. Do not skip a failed step.

## Observability acceptance (CLI-first)

For each continuity step, capture CLI-first acceptance evidence with:

- `step`: store | sync | restore | recover
- `status`: pass | fail
- `proof`: one short command-derived statement
- `timestamp`: UTC ISO8601 record time

Acceptance checklist language:

- store evidence: backup file listed under `/backup/`.
- sync evidence: backup CronJob/manual Job succeeded and latest archive visible.
- restore evidence: restore command returned success and integrity probe printed snapshot count.
- recover evidence: `kubectl rollout status` passed and `bos pulse --follow` shows live events.

## Governance closure handoff

When the incident or change moves from command execution into governance closure, continue in `docs/03-operations/ops-governance-workflow.md`.

- Route there to complete approval records or production-critical sign-off.
- Route there to file evidence against the incident/change record.
- Route there to assign post-incident follow-up owners and deadlines.
- Route there to evaluate closure criteria and mark the final workflow complete.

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
kubectl exec -n sharedbrain bos-daemon-xxx -- ls -lh /app/analysis/logs/
kubectl exec -n sharedbrain bos-daemon-xxx -- tail -50 /app/analysis/logs/bos_bos_daemon.jsonl
```

Override log directory:
```bash
# Set BOS_LOG_DIR env var in deployment to point to PVC
env BOS_LOG_DIR=/app/logs bos daemon start
```
## Failure modes

Known failure modes for the continuity chain (store → sync → restore → recover):

| Step | Failure symptom | First response |
|---|---|---|
| store | Backup archive absent from `/backup/`; CronJob not run in expected window | See [Backup Failure Response](#backup-failure-response) |
| sync | Latest backup job failed or archive not visible; sync lag detected | Trigger manual backup job; check CronJob logs |
| restore | Restore command failed or integrity check returned 0 snapshot nodes | Check PVC mount, re-run restore with explicit archive path |
| recover | Daemon rollout status non-zero or pulse stream shows no live events | Check pod logs; use `kubectl rollout restart`; verify `bos pulse --follow` output |

Contract source: `docs/04-releases/_truth/continuity-observability-contract.json`.

## Escalation

1. **P0** (daemon down, backup failed): Page on-call immediately
2. **P1** (high latency, error rate): Slack `#bos-ops` channel
3. **P2** (degraded components): Create ticket, monitor for 30 min

---

*Last updated: 2025 | Maintained by the SharedBrain SRE team*
