# D-Monitoring: Observability & Alerting API Reference

> **Domain**: `D-Monitoring` | **Layer**: L4 | **Status**: ACTIVE  
> **Source**: `organs/D_Monitoring/organs/`

---

## Overview

`D-Monitoring` is the B-OS observability domain. It provides a four-component
pipeline that automatically collects latency/error metrics from every BOS-URI
request, evaluates SLO compliance, and routes graded alerts to the appropriate
recipient (`@Prime`, `@Operator`, or `@Builder`).

```
Request  →  TraceIntegrator.on_request_start()
               │
               ▼
         MetricsCollector.record()   ← persists latency + success to SQLite
               │
               ▼
         SLORecorder.record()        ← evaluates P95 / availability targets
               │
               ▼
         AlertRouter.route()         ← suppression + severity → recipient
               │
               ▼
         on_request_end()            ← closes the TraceContext span
```

All four components persist to separate SQLite databases under
`data/db/organs/monitoring/` and are wired together automatically by
`TraceIntegrator`.

---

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

---

## SLORecorder

**File**: `organs/D_Monitoring/organs/slo_recorder.py`

Records SLO observations and evaluates compliance against configurable
P95-latency and availability thresholds.

### Constructor

```python
from organs.D_Monitoring.organs.slo_recorder import SLORecorder

slo = SLORecorder(
    db_path="data/db/organs/monitoring/slo.db",  # default
    p95_threshold_ms=500.0,                       # P95 target
    availability_threshold=0.99,                  # 99% availability target
)
```

| Parameter                 | Type    | Default                                 | Description                          |
|---------------------------|---------|-----------------------------------------|--------------------------------------|
| `db_path`                 | `str`   | `"data/db/organs/monitoring/slo.db"`   | SQLite database path (auto-created)  |
| `p95_threshold_ms`        | `float` | `500.0`                                 | P95 latency SLO target (ms)          |
| `availability_threshold`  | `float` | `0.99`                                  | Minimum acceptable success rate      |

### `record(endpoint, latency_ms, success)`

Record an SLO observation.

```python
slo.record(
    endpoint="bos://memory/query",
    latency_ms=210.0,
    success=True,
)
```

### `get_slo_status(endpoint) → SLOStatus | None`

Evaluate current SLO compliance for an endpoint.

```python
status = slo.get_slo_status("bos://memory/query")
if status:
    icon = "✅" if status.slo_ok else "❌"
    print(f"{icon} P95={status.p95_ms:.0f}ms  avail={status.availability:.2%}")
```

### `SLOStatus` dataclass

```python
@dataclass
class SLOStatus:
    endpoint:         str    # BOS-URI / route key
    p95_ms:           float  # measured P95 latency
    availability:     float  # measured success rate
    sample_count:     int    # samples in evaluation window
    p95_ok:           bool   # p95_ms ≤ p95_threshold_ms
    availability_ok:  bool   # availability ≥ availability_threshold
    slo_ok:           bool   # p95_ok AND availability_ok
```

---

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

---

## TraceIntegrator

**File**: `organs/D_Monitoring/organs/trace_integrator.py`

AOP (aspect-oriented) bridge that connects the `TraceContext` lifecycle to the
full `MetricsCollector → SLORecorder → AlertRouter` pipeline. Designed to be
injected non-invasively at the `uri_router.py` call boundary.

### Constructor

```python
from organs.D_Monitoring.organs.trace_integrator import TraceIntegrator

integrator = TraceIntegrator(
    metrics_db="data/db/organs/monitoring/metrics.db",
    slo_db="data/db/organs/monitoring/slo.db",
    alerts_db="data/db/organs/monitoring/alerts.db",
)
```

### `on_request_start(trace_id, endpoint, role_id=None) → TraceContext`

Create and start a `TraceContext` span for an incoming request.

```python
import uuid

trace = integrator.on_request_start(
    trace_id=str(uuid.uuid4()),
    endpoint="bos://execution/workers/execute",
    role_id="@Builder",
)
```

### `on_request_end(trace, success, error=None)`

Close the span, flush latency to `MetricsCollector`, evaluate SLO, and trigger
alerts if thresholds are breached (minimum 10 samples before alerting).

```python
try:
    result = await do_work()
    integrator.on_request_end(trace, success=True)
except Exception as exc:
    integrator.on_request_end(trace, success=False, error=str(exc))
    raise
```

### Wire-in Pattern (uri_router.py)

```python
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



# Module-level singleton — created once at import time
_trace_integrator = TraceIntegrator()

async def call(self, uri, params=None, _token=None):
    trace = _trace_integrator.on_request_start(str(uuid.uuid4()), uri)
    try:
        result = await _original_call(uri, params, _token)
        _trace_integrator.on_request_end(trace, success=True)
        return result
    except Exception as exc:
        _trace_integrator.on_request_end(trace, success=False, error=str(exc))
        raise
```

---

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

---

## Working Examples

### Example 1 — Record and query metrics

```python
from organs.D_Monitoring.organs.metrics_collector import MetricsCollector
import time, random

collector = MetricsCollector(db_path="/tmp/demo_metrics.db")

# Simulate 50 requests
for _ in range(50):
    latency = random.gauss(120, 40)   # mean 120ms, stddev 40ms
    collector.record("bos://demo/endpoint", latency_ms=abs(latency), success=True)

stats = collector.get_stats("bos://demo/endpoint")
print(f"P50={stats.p50_ms:.1f}ms  P95={stats.p95_ms:.1f}ms  samples={stats.sample_count}")
```

### Example 2 — End-to-end pipeline with alerting

```python
from organs.D_Monitoring.organs.trace_integrator import TraceIntegrator
import uuid, asyncio

integrator = TraceIntegrator(
    metrics_db="/tmp/m.db",
    slo_db="/tmp/s.db",
    alerts_db="/tmp/a.db",
)

async def simulate_request(endpoint: str, latency_ms: float, ok: bool):
    trace = integrator.on_request_start(str(uuid.uuid4()), endpoint)
    await asyncio.sleep(latency_ms / 1000)
    integrator.on_request_end(trace, success=ok)

async def main():
    # Simulate 20 slow requests to trigger alert
    for _ in range(20):
        await simulate_request("bos://demo/slow", latency_ms=2000, ok=True)
    print("Alert evaluation complete — check alerts.db")

asyncio.run(main())
```

### Example 3 — Custom SLO thresholds

```python
from organs.D_Monitoring.organs.slo_recorder import SLORecorder

# Strict SLO: P95 < 200ms, availability ≥ 99.9%
slo = SLORecorder(
    db_path="/tmp/strict_slo.db",
    p95_threshold_ms=200.0,
    availability_threshold=0.999,
)

for i in range(30):
    slo.record("bos://api/critical", latency_ms=180 + i * 5, success=(i % 10 != 0))

status = slo.get_slo_status("bos://api/critical")
print(f"SLO OK={status.slo_ok}  P95={status.p95_ms:.0f}ms  avail={status.availability:.3%}")
```

---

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
