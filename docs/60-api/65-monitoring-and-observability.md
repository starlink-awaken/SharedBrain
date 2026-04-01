---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: API reference for monitoring, metrics collection, and observability surfaces in D-Monitoring.
Tags:
- api
- monitoring
- observability
- metrics
---

## 0. 形式化摘要 ≝

```logic
Document(MonitoringObservabilityAPI) :
    Define(Goal)    : 描述监控与观测接口的用途、输入输出与运维意义
    Define(Scope)   : metrics collection、trace context、统计查询与告警数据来源
□ (Observability_Usable ↔ Operators_and_integrators_can_query_monitoring_surfaces_correctly)
Constraint: "[!!] Monitoring docs must reflect current runtime metrics surfaces"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户需要理解监控 API、指标采集或可观测性接口时，优先使用本页。
>
> **使用时机**:
> 1. 配置监控数据接入时
> 2. 查询某个指标接口或观测对象时
>
> **禁止行为**:
> - 不要把示例统计值当成 SLA/SLO 承诺

# D-Monitoring: Observability & Alerting API Reference

> **Domain**: `D-Monitoring` | **Layer**: L4 | **Status**: ACTIVE  
> **Source**: `organs/D_Monitoring/organs/`
## MetricsCollector

**File**: `organs/D_Monitoring/organs/metrics_collector.py`

Collects `TraceContext` observations and computes rolling P50/P95/P99 percentiles
over a configurable time window (default: 5 minutes).

### Constructor

```python
from organs.D_Monitoring.organs.metrics_collector import MetricsCollector

collector = MetricsCollector(
    db_path="data/db/organs/monitoring/metrics.db",  # default
    window_seconds=300,                               # 5-min rolling window
)
```

| Parameter        | Type    | Default                                    | Description                              |
|------------------|---------|--------------------------------------------|------------------------------------------|
| `db_path`        | `str`   | `"data/db/organs/monitoring/metrics.db"`  | SQLite database path (auto-created)      |
| `window_seconds` | `float` | `300.0`                                   | Rolling window for percentile calculation |

### `record(endpoint, latency_ms, success=True)`

Record a single request observation.

```python
collector.record(
    endpoint="bos://execution/workers/execute",
    latency_ms=124.5,
    success=True,
)
```

| Parameter    | Type    | Description                                       |
|--------------|---------|---------------------------------------------------|
| `endpoint`   | `str`   | BOS-URI or route identifier                       |
| `latency_ms` | `float` | Request duration in milliseconds                  |
| `success`    | `bool`  | `True` = 2xx / no exception; `False` = error      |

### `get_stats(endpoint) → MetricStats | None`

Retrieve aggregated statistics for an endpoint within the rolling window.
Returns `None` if fewer than 1 sample exists.

```python
stats = collector.get_stats("bos://execution/workers/execute")
if stats:
    print(f"P50={stats.p50_ms:.1f}ms  P95={stats.p95_ms:.1f}ms  "
          f"P99={stats.p99_ms:.1f}ms  ok_rate={stats.success_rate:.2%}")
```

### `MetricStats` dataclass

```python
@dataclass
class MetricStats:
    endpoint:      str    # BOS-URI / route key
    p50_ms:        float  # 50th-percentile latency
    p95_ms:        float  # 95th-percentile latency
    p99_ms:        float  # 99th-percentile latency
    success_rate:  float  # fraction of successful requests (0.0–1.0)
    sample_count:  int    # observations in the current window
    window_start:  float  # epoch timestamp of window start
```
## AlertRouter

**File**: `organs/D_Monitoring/organs/alert_router.py`

Evaluates `MetricStats` and `SLOStatus` objects to produce graded `Alert`
instances, applies a 5-minute suppression window to prevent alert storms, and
routes each alert to the appropriate recipient role.

### Alert Levels

| Level       | Numeric | P95 Trigger       | Error Rate Trigger | Recipient   |
|-------------|---------|-------------------|--------------------|-------------|
| `INFO`      | 0       | —                 | —                  | `@Builder`  |
| `WARNING`   | 1       | > 500 ms          | > 5%               | `@Operator` |
| `CRITICAL`  | 2       | > 1,000 ms        | > 15%              | `@Operator` |
| `EMERGENCY` | 3       | > 3,000 ms        | > 50%              | `@Prime`    |

### Constructor

```python
from organs.D_Monitoring.organs.alert_router import AlertRouter

router = AlertRouter(
    db_path="data/db/organs/monitoring/alerts.db",  # default
)
```

### `route(alert) → str`

Route a pre-constructed `Alert` to a recipient. Returns the recipient role
string (`"@Prime"`, `"@Operator"`, `"@Builder"`). Suppressed alerts return
`"suppressed"`.

```python
from organs.D_Monitoring.organs.alert_router import Alert, AlertLevel
import time

alert = Alert(
    level=AlertLevel.CRITICAL,
    domain="D-Execution",
    endpoint="bos://execution/workers/execute",
    message="P95 latency exceeded 1000ms threshold",
    timestamp=time.time(),
    suppressed_until=0.0,
)
recipient = router.route(alert)
print(f"Alert routed to: {recipient}")
```

### `evaluate_batch(metrics, slo_statuses) → list[Alert]`

Evaluate a batch of `MetricStats` and `SLOStatus` objects and return all
triggered (non-suppressed) alerts.

```python
from organs.D_Monitoring.organs.metrics_collector import MetricsCollector
from organs.D_Monitoring.organs.slo_recorder import SLORecorder

collector = MetricsCollector()
slo = SLORecorder()

stats = [collector.get_stats(ep) for ep in endpoints if collector.get_stats(ep)]
slo_statuses = [slo.get_slo_status(ep) for ep in endpoints if slo.get_slo_status(ep)]

alerts = router.evaluate_batch(stats, slo_statuses)
for alert in alerts:
    print(f"[{alert.level.name}] {alert.domain}/{alert.endpoint}: {alert.message}")
```
## OpenTelemetry Integration

`D-Monitoring` is OTel-aware. When `OTEL_EXPORTER_OTLP_ENDPOINT` is set, the
`TraceContext` spans are exported via OTLP to any compatible backend (Jaeger,
Grafana Tempo, Honeycomb, etc.).

```bash
# Configure OTLP export before starting the daemon
export OTEL_EXPORTER_OTLP_ENDPOINT="http://localhost:4317"
export OTEL_SERVICE_NAME="sharedbrain-bos"
bos daemon start
```

The `TraceContext` and `TraceSpan` interfaces are defined in
`nucleus/interfaces/trace_context.py`.
## `bos health` Integration

`bos health --verbose` automatically queries `SLORecorder` and `AlertRouter`
to surface the current SLO status and any active suppressions in the terminal.

```bash
bos health --verbose
# ✅ slo_recorder       PASS — all endpoints within P95 threshold
# ✅ alert_router       PASS — no active suppressed alerts
```

---

## See Also

- `docs/60-api/64-tool-registry-and-tool-calling.md` — execution pipeline
- `organs/D_Monitoring/slo_dashboard.py` — legacy SLO dashboard (now wrapped by SLORecorder)
- `nucleus/interfaces/trace_context.py` — TraceContext / TraceSpan protocol
