---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L3
Summary: Service level objectives and alerting baseline for SharedBrain B-OS runtime surfaces.
Tags:
- operations
- slo
- alerting
- monitoring
---

## 0. 形式化摘要 ≝

```logic
Document(SLOBaseline) :
    Define(Goal)    : 定义关键运行端点的可用性、延迟与错误率基线
    Define(Scope)   : health、ready、RPC 与相关告警规则
□ (SLO_Baseline_Usable ↔ Operators_can_map_alerts_to_runtime_expectations)
Constraint: "[!!] SLO claims must remain aligned with current endpoints and monitoring docs"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户需要 SLO、告警和观测性目标时，优先用本页做基线解释。
>
> **使用时机**:
> 1. 设计监控与告警策略时
> 2. 评估服务健康目标和值班阈值时
>
> **禁止行为**:
> - 不要把示例告警规则误写成唯一生产配置来源
# SLO Baseline

## Service Level Objectives

| Endpoint | Latency P99 | Availability | Error Rate |
|----------|-------------|--------------|------------|
| GET /health | < 100ms | 99.9% | < 0.1% |
| GET /health/simple | < 50ms | 99.99% | < 0.01% |
| GET /ready | < 200ms | 99.5% | < 0.5% |
| POST /bos/rpc | < 2000ms | 99.5% | < 1% |
| POST /call | < 2000ms | 99.5% | < 1% |

> **Note:** `/health/simple` is the liveness probe used by Docker `HEALTHCHECK`
> and K8s `livenessProbe`. `/ready` is the K8s `readinessProbe`.

## Alerting Rules

See `deployment/` for Prometheus alert rule files.

### Conceptual Rule Definitions

```yaml
# P1 — All endpoints down (immediate page)
- alert: BOSDaemonDown
  expr: up{job="bos-daemon"} == 0
  for: 1m
  severity: critical
  annotations:
    summary: "B-OS daemon is unreachable"

# P2 — Readiness failing (5-minute alert)
- alert: BOSDaemonNotReady
  expr: bos_readiness_status == 0
  for: 5m
  severity: warning
  annotations:
    summary: "B-OS daemon readiness probe failing"

# P3 — Latency degraded (30-minute alert)
- alert: BOSDaemonHighLatency
  expr: histogram_quantile(0.99, rate(http_request_duration_seconds_bucket{job="bos-daemon"}[5m])) > 0.1
  for: 30m
  severity: info
  annotations:
    summary: "B-OS daemon P99 latency exceeds 100ms SLO"
```

## Incident Escalation

| Priority | Trigger | Response Time | Action |
|----------|---------|---------------|--------|
| **P1** | All endpoints down | Immediate page | Wake on-call, start incident |
| **P2** | Readiness failing | 5-minute alert | On-call investigates, may escalate |
| **P3** | Latency degraded | 30-minute alert | Next business hour review |

### P1 Runbook (All Endpoints Down)

1. Check daemon process: `bos status`
2. Inspect logs: `tail -f logs/bos.log`
3. Restart if needed: `bos daemon restart`
4. Run diagnostics: `python -m bin.bos_cli.doctor --json --fail-fast`
5. Escalate if not resolved within 15 minutes

### P2 Runbook (Readiness Failing)

1. Check readiness details: `curl http://localhost:7420/ready`
2. Identify failing check (storage, router, session_manager)
3. For storage: verify `data/` directory permissions
4. For router: check `nucleus/Z-Microkernel` import path
5. Run doctor: `bos doctor --json`

## SLO Measurement

SLOs are measured against the `bos-daemon` Prometheus job scraping port **7420**.

Burn rate windows:
- **Fast burn**: 1h window, 14× error budget consumed → page immediately
- **Slow burn**: 6h window, 6× error budget consumed → ticket

## Runbook Links

The live Prometheus alert rules that implement these SLOs are in
[`deployment/alert_rules.yaml`](../../deployment/alert_rules.yaml).
Each alert carries a `runbook:` annotation pointing to an anchor in this
document. The sections below provide the diagnosis steps for each tier.
## P2: Readiness Failing {#p2-readiness-failing}

*Fires when `probe_success{job="bos-readiness"} == 0` for > 5 minutes
(`BOSReadinessProbeFailure`) or RPC error rate > 1% for > 10 minutes
(`BOSRPCErrorRateHigh`).*

- **Probe the endpoint directly:** `curl -s http://localhost:7420/ready | jq .`
  — identify which subsystem check is returning `false`.
- **Storage failures:** verify `data/` directory permissions and available
  disk space (`df -h`).
- **Router / session manager failures:** confirm `nucleus/Z-Microkernel`
  import paths are intact; run `bos doctor --json`.
- **RPC errors:** correlate with recent deploys or config changes in
  `config/`; roll back if needed.
## Reference

- Health endpoint implementation: `nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py`
- Contract tests: `tests/unit/nucleus/test_health_contracts.py`
- Prometheus alert rules: `deployment/alert_rules.yaml`
- K8s PrometheusRule CRD: `deployment/k8s/prometheus-rules.yaml`
- Deployment config: `deployment/`
- Runbook: `docs/40-operations/46-runbook.md`
