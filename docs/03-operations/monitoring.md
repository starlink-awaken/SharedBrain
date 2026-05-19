---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Unified Monitoring Dashboard — B-OS Observability

> **Sources:** D-Harvest (`observability/`) + D-Monitoring (`organs/`)
> **Updated:** 2026-03-25

---

## Observability truth vs projection boundary

> **Important**: observability surfaces are projections of runtime state, not the truth source.

| Surface | Role |
|---|---|
| `bos pulse --follow` | **Projection** — live stream of runtime events |
| `bos dashboard` | **Projection** — full-screen TUI rendering of runtime state |
| `bos health` / `bos status` | **Entry points** — help decide where to enter the procedure; not the truth object |
| `docs/04-releases/_truth/continuity-observability-contract.json` | **Machine truth** — canonical vocabulary for steps, evidence, failure modes |
| `docs/03-operations/runbook.md` | **Procedure** — operator recovery and continuity procedure |

Use `pulse` and `dashboard` to observe and detect. Use the continuity contract to record what happened. Use the runbook to act.

---



All metrics follow the B-OS naming convention `{prefix}_{domain}_{name}_{unit}`.

### Prefix Map

| Prefix | Component | Port |
|--------|-----------|------|
| `bos_` | D-Monitoring · GrafanaExporter | 9090 (prometheus_client) |
| `d_harvest_` | D-Harvest · HarvestMetricsCollector | 9091 (WSGI) |

Both endpoints serve Prometheus text format and can be scraped simultaneously.

---

## 2. Key Metrics Per Organ

### D-Harvest — HarvestMetricsCollector

#### Harvesting
| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `d_harvest_harvests_total` | Counter | `source` | Total harvest operations |
| `d_harvest_items_harvested_total` | Counter | `source` | Knowledge items extracted |
| `d_harvest_harvest_errors_total` | Counter | `source` | Harvest errors |
| `d_harvest_harvest_error_rate` | Gauge | — | Error rate as percentage |

#### Harvesting Duration (Histogram, buckets: 0.1–300s)
| Metric | Description |
|--------|-------------|
| `d_harvest_harvest_duration_seconds` | Total harvest cycle |
| `d_harvest_harvest_extract_duration_seconds` | Extraction phase |
| `d_harvest_harvest_store_duration_seconds` | Storage phase |
| `d_harvest_harvest_sync_duration_seconds` | Sync phase |

#### Scheduling
| Metric | Type | Description |
|--------|------|-------------|
| `d_harvest_scheduler_jobs_total` | Gauge | Total jobs |
| `d_harvest_scheduler_running_jobs` | Gauge | Currently running |
| `d_harvest_scheduler_concurrent_limit` | Gauge | Concurrent limit config |
| `d_harvest_scheduler_concurrent_usage` | Gauge | Current concurrency |
| `d_harvest_schedule_execution_delay_seconds` | Histogram | Delay from due to start |
| `d_harvest_schedule_queue_wait_seconds` | Histogram | Queue wait time |

#### Quality Gates
| Metric | Type | Description |
|--------|------|-------------|
| `d_harvest_quality_score` | Histogram | Per-item quality score (0–1) |
| `d_harvest_quality_score_avg` | Gauge | Average quality score |
| `d_harvest_quality_gate_passed_total` | Counter | Gate passes |
| `d_harvest_quality_gate_failed_total` | Counter | Gate rejections |
| `d_harvest_quality_gate_pass_rate` | Gauge | Pass rate percentage |

#### Storage & Sync
| Metric | Type | Description |
|--------|------|-------------|
| `d_harvest_storage_items_total` | Gauge | Total stored items |
| `d_harvest_storage_insert_duration_seconds` | Histogram | DB insert latency |
| `d_harvest_storage_query_duration_seconds` | Histogram | Query latency |
| `d_harvest_storage_duplicates_skipped_total` | Counter | Deduplication skips |
| `d_harvest_sync_factgraph_lag_items` | Gauge | Items pending FactGraph sync |
| `d_harvest_sync_vector_lag_items` | Gauge | Items pending vectorization |

#### Resources
| Metric | Type | Description |
|--------|------|-------------|
| `d_harvest_db_connections_active` | Gauge | Active DB connections |
| `d_harvest_db_connections_idle` | Gauge | Idle DB connections |
| `d_harvest_cache_size_items` | Gauge | Cache size |
| `d_harvest_cache_hit_rate` | Gauge | Cache hit rate % |

#### Business
| Metric | Type | Description |
|--------|------|-------------|
| `d_harvest_knowledge_coverage_sources` | Gauge | Covered knowledge sources |
| `d_harvest_knowledge_freshness_seconds` | Gauge | Age of newest knowledge |

### D-Monitoring — GrafanaExporter (prometheus_client on :9090)

#### Economic Pulse
| Metric | Type | Description |
|--------|------|-------------|
| `bos_eu_reserve_total` | Gauge | EU reserved in AMM pool |
| `bos_token_reserve_total` | Gauge | Tokens reserved in AMM pool |
| `bos_amm_swaps_total` | Counter | AMM swap count |

#### Execution Matrix
| Metric | Type | Description |
|--------|------|-------------|
| `bos_tasks_pending` | Gauge | Pending tasks |
| `bos_tasks_running` | Gauge | Running tasks |
| `bos_tasks_completed_total` | Counter | Completed tasks |

#### Synapse Activity
| Metric | Type | Description |
|--------|------|-------------|
| `bos_synapse_cache_hits_total` | Counter | Association cache hits |
| `bos_synapse_cache_misses_total` | Counter | Association cache misses |
| `bos_rerank_duration_seconds` | Histogram | Semantic reranking latency |

#### Domain Vitality
| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `bos_domain_maturity_pct` | Gauge | `domain` | Maturity % per domain |
| `bos_domain_health_status` | Gauge | `domain` | 1=healthy, 0=degraded |

### D-Monitoring — AlertAggregator

SQLite-backed alert deduplication and correlation engine (`data/db/organs/monitoring/alert_aggregation.db`):

| Feature | Value |
|---------|-------|
| Deduplication window | 300 s |
| Grouping | `endpoint + severity + message[0:50]` |
| Correlation types | CAUSAL, TEMPORAL, TOPOLOGICAL, SEMANTIC |
| Silence rules | JSON matcher + time-window |

### D-Monitoring — AnomalyDetector

Z-score / IQR-based anomaly detection (`data/db/organs/monitoring/anomaly.db`):

| Parameter | Value |
|---------|-------|
| Z-score threshold | 3.0 |
| IQR multiplier | 1.5 |
| Spike / drop threshold | 2.0× baseline |
| Baseline cache TTL | 5 min |
| Baseline window | 1-hour rolling (min 30 samples) |
| Detection methods | z-score outlier, IQR outlier, spike, drop, trend drift |

### D-Monitoring — DistributedTracing

OpenTelemetry integration (`nucleus/interfaces/trace_context.py`):

| Feature | Detail |
|---------|--------|
| Exporters | `console`, `otlp`, `jaeger`, `tempo` |
| Context propagation | `traceparent` header (W3C TraceContext) |
| B-OS correlation headers | `X-BOS-Trace-ID`, `X-BOS-Root-Span` |
| Decorator | `@traced("operation_name")` for automatic spans |
| Batch timeout | 30 s |
| Max queue size | 2048 |

### D-Monitoring — SLODashboard & RLDashboard

| Component | Description |
|-----------|-------------|
| `SLODashboard` | Rolling 1000-sample window; P50/P95/P99 per operation; ASCII terminal render; singleton via `get_slo_dashboard()` |
| `RLDashboard` | SQLite-backed Q-learning agent (`data/db/organs/monitoring/rl_history.db`); tracks reward trend, top actions, Q-table; configurable alpha/gamma/epsilon decay |

### D-Monitoring — TaskMonitor (via event subscriptions)

> Exposed via `bos_tasks_*` GrafanaExporter metrics. Internally tracks:
> - `task_id`, `created_at`, `started_at`, `completed_at`, `duration`, `status`, `error`, `source`

### D-Monitoring — MetricsCollector (SQLite-backed, rolling 5-min window)

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `bos_rpc_calls_total` | Counter | — | Total RPC calls received |
| `bos_rpc_errors_total` | Counter | — | Total RPC errors |
| `bos_agent_spawns_total` | Counter | — | Total agent spawn attempts |
| `bos_agent_spawn_failures_total` | Counter | — | Agent spawn failures |
| `bos_active_agents_count` | Gauge | — | Current active agent count |
| `bos_rpc_latency_p99_seconds` | Gauge | — | Last observed P99 RPC latency |

> **File:** `organs/D_Monitoring/organs/metrics_collector.py`
> Computes P50/P95/P99 percentiles over a rolling 5-minute window. See `docs/60-api/65-monitoring-and-observability.md` for API usage.

### D-Monitoring — PrometheusBridge (custom namespace)

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `slo_compliance_pct` | Gauge | `endpoint` | SLO compliance % |
| `alert_count` | Gauge | `severity` | Active alert count |
| `alert_escalation_total` | Counter | `severity`, `source` | Total escalations |
| `slo_violation_total` | Counter | `endpoint`, `violation_type` | Total SLO violations |
| `eu_consumption_gauge` | Gauge | `agent_id` | EU token consumption |
| `memory_usage_gauge` | Gauge | `component` | Memory usage in MB |
| `request_latency_ms` | Gauge | `endpoint`, `status` | Request latency |
| `request_throughput` | Gauge | `endpoint` | Requests per second |
| `cache_hit_ratio` | Gauge | `cache_name` | Cache hit ratio |

### D-Monitoring — UnifiedMetricsFacade

Merges `MetricsCollector` + `HarvestMetricsCollector` + `GrafanaExporter` into a single Prometheus text block on demand:

```python
from organs.D_Monitoring.organs.unified_metrics_facade import UnifiedMetricsFacade
facade = UnifiedMetricsFacade()
print(facade.get_metrics())  # Prometheus text format
```

---

## 3. Alert Thresholds

### D-Harvest Alerts (HarvestAlertManager)

| Alert | Expression | Severity | Duration |
|-------|-----------|----------|----------|
| Harvest error rate high | `d_harvest_harvest_error_rate > 0.1` | WARNING | 10 min |
| Quality gate pass rate low | `d_harvest_quality_gate_pass_rate < 0.5` | WARNING | 30 min |
| Vector sync lag critical | `d_harvest_sync_vector_lag_items > 10000` | CRITICAL | 10 min |

### D-Monitoring — AlertRouter (latency + error rate)

**Latency (p95)**

| Threshold | Level |
|-----------|-------|
| p95 > 500 ms | WARNING |
| p95 > 1000 ms | CRITICAL |
| p95 > 3000 ms | EMERGENCY |

**Error Rate**

| Threshold | Level |
|-----------|-------|
| > 5% errors | WARNING |
| > 15% errors | CRITICAL |
| > 50% errors | EMERGENCY |

**Combined EMERGENCY:** p95 ≥ 3000 ms **AND** error rate ≥ 50% → EMERGENCY.

### Routing

| Level | Recipient |
|-------|-----------|
| INFO / WARNING | `@Operator` |
| CRITICAL / EMERGENCY | `@Prime` |

### Suppression

All alerts in AlertRouter respect a **5-minute suppression window** (same key = no re-fire for 300 s).

---

## 4. Dashboard Layout Suggestion

### Prometheus Targets

```
# prometheus.yml (scrape_configs)
- job_name: 'bos-monitoring'
  static_configs:
    - targets: ['localhost:9090']   # D-Monitoring / GrafanaExporter

- job_name: 'bos-harvest'
  static_configs:
    - targets: ['localhost:9091']   # D-Harvest / PrometheusServer
```

### Grafana Panels (GrafanaExporter.export())

| # | Panel Title | Type | Expression |
|---|------------|------|-----------|
| 1 | EU Reserve | Stat | `bos_eu_reserve_total` |
| 2 | Token Reserve | Stat | `bos_token_reserve_total` |
| 3 | AMM Swaps | Timeseries | `rate(bos_amm_swaps_total[5m])` |
| 4 | Tasks Pending | Timeseries | `bos_tasks_pending` |
| 5 | Tasks Running | Timeseries | `bos_tasks_running` |
| 6 | Tasks Completed | Timeseries | `rate(bos_tasks_completed_total[5m])` |
| 7 | Domain Maturity | Bar Gauge | `bos_domain_maturity_pct` |
| 8 | Domain Health | State Timeline | `bos_domain_health_status` |
| 9 | Synapse Cache Hits | Timeseries | `rate(bos_synapse_cache_hits_total[5m])` |
|10 | Synapse Cache Misses | Timeseries | `rate(bos_synapse_cache_misses_total[5m])` |
|11 | Rerank Duration | Timeseries | `histogram_quantile(0.95, bos_rerank_duration_seconds)` |

### Suggested Grafana Dashboard Grid

```
Row 1 — Economic Pulse
  [EU Reserve - Stat]  [Token Reserve - Stat]  [AMM Swaps - Timeseries]

Row 2 — Execution Matrix
  [Tasks Pending - Timeseries]  [Tasks Running - Timeseries]  [Tasks Completed - Timeseries]

Row 3 — Synapse Activity
  [Cache Hits - Timeseries]  [Cache Misses - Timeseries]  [Rerank P95 - Timeseries]

Row 4 — Domain Vitality
  [Domain Maturity - Bar Gauge (w=24)]

Row 5 — D-Harvest Harvesting (from d_harvest_ namespace)
  [Harvest Rate - Timeseries]  [Error Rate - Timeseries]  [Quality Pass Rate - Timeseries]

Row 6 — D-Harvest Storage & Sync
  [Items Total - Stat]  [Vector Lag - Timeseries]  [DB Query Latency - Timeseries]
```

### Variables (Templating)

| Variable | Query | Description |
|----------|-------|-------------|
| `DS_PROMETHEUS` | `prometheus` | Prometheus datasource |
| `domain` | `label_values(bos_domain_maturity_pct, domain)` | Domain filter |

### Alerts to Configure in Grafana

| Alert Name | Condition | For | Severity |
|-----------|-----------|-----|----------|
| `HarvestErrorRateHigh` | `d_harvest_harvest_error_rate > 10` | 10m | Warning |
| `VectorSyncLagCritical` | `d_harvest_sync_vector_lag_items > 10000` | 10m | Critical |
| `QualityPassRateLow` | `d_harvest_quality_gate_pass_rate < 50` | 30m | Warning |
| `DomainHealthDegraded` | `bos_domain_health_status == 0` | 5m | Warning |
| `TaskFailureRateHigh` | `rate(bos_tasks_completed_total[5m]) / rate(bos_tasks_completed_total[5m] + bos_rpc_errors_total[5m]) < 0.9` | 5m | Critical |

---

## Truth vs Projection boundary

Observability surfaces (`bos pulse`, `bos dashboard`, Grafana dashboards) are **projections** of system state — they provide visibility but are not truth sources. The authoritative truth artifacts are:

- Continuity and acceptance criteria: `docs/04-releases/_truth/continuity-observability-contract.json`
- Operator procedures: `docs/03-operations/runbook.md`

Do not treat live metric snapshots as governance truth. Use them for operational awareness; route to the contract and runbook for definitive acceptance criteria.

---

## Quick Start

```python
# Start D-Harvest metrics server (port 9091)
from organs.D_Harvest.observability.prometheus_server import start_prometheus_server
start_prometheus_server(port=9091)

# Start D-Monitoring exporter (port 9090)
from organs.D_Monitoring.organs.grafana_exporter import GrafanaExporter
exporter = GrafanaExporter.get_instance(port=9090)
exporter.start()

# Export Grafana dashboard JSON
print(exporter.export_json())
```
