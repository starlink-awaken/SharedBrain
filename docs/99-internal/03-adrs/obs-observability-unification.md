---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Observability Unification: D-Harvest + D-Monitoring

**Date:** 2026-03-25
**Status:** Implemented
**Deciders:** @Copilot / Phase 2 Team

---

## Context

两个 Domain 各自维护了独立的指标收集实现：

| Source | Location | Metric Prefix | Storage | Export |
|---|---|---|---|---|
| D-Monitoring | `metrics_collector.py` | `bos_rpc_*`, `bos_agent_*` | SQLite + in-process | `get_prometheus_text()` |
| D-Monitoring | `grafana_exporter.py` | `bos_*` (tasks, AMM, synapse) | Prometheus registry | `start_http_server` (port 9090) |
| D-Harvest | `D_Harvest/observability/metrics_collector.py` | `harvest_*`, `scheduler_*`, `quality_*`, `storage_*` | In-memory + `save_to_file()` | `export_prometheus()` |

这导致：
- Prometheus 需要抓取两个不同的 HTTP 端口（9090 + D-Harvest 文件）
- Grafana 面板无法看到 harvest 域指标
- `MetricForwarder` 和 `TaskMonitor` 各自订阅 event bus，存在数据孤岛

---

## Decision

创建 `UnifiedMetricsFacade` 作为单一入口，绑定三个数据源并合并 Prometheus 输出。

### New File

- **`organs/D-Monitoring/organs/unified_metrics_facade.py`**

### Architecture

```
                    ┌─────────────────────────────────────────┐
                    │     UnifiedMetricsFacade (singleton)     │
                    │  get_all_metrics() → merged Prometheus   │
                    └──────────┬──────────────┬────────────────┘
                               │              │
              ┌────────────────┘              └────────────────┐
              ▼                                             ▼
   ┌──────────────────────┐                    ┌───────────────────────────┐
   │ D-Monitoring         │                    │ D-Harvest                 │
   │  ├─ MetricsCollector │                    │  └─ HarvestMetricsCollector│
   │  │   (SQLite+P50/P99)│                    │      (harvest/scheduler/  │
   │  │                   │                    │       quality/storage)     │
   │  └─ GrafanaExporter │                    └───────────────────────────┘
   │      (bos_*, polling)│
   └──────────────────────┘

   [PrometheusServer / unified HTTP endpoint]
              reads get_all_metrics() → single /metrics endpoint
```

### API Surface

```python
from organs.D_Monitoring.organs import UnifiedMetricsFacade

facade = UnifiedMetricsFacade.get_instance()

# Merged Prometheus text (all three sources)
print(facade.get_all_metrics())

# Shortcuts
facade.record_trace("/api/harvest", latency_ms=45.0, success=True)
facade.record_harvest("harvests_total", 1.0, {"source": "rss"})

# Query P50/P95/P99
stats = facade.get_stats("/api/harvest", window_minutes=5)
```

### Unification Strategy

| Concern | Decision |
|---|---|
| Singleton pattern | `get_instance()` — matches existing GrafanaExporter/MetricsCollector |
| Lazy binding | Sources are bound on first call; missing deps logged, not fatal |
| No shared registry | Each source keeps its own data; facade only merges output |
| Prometheus output | Append-mode merge; each source writes its own `# HELP / # TYPE` block |
| HTTP endpoint | Callers (e.g. `PrometheusServer`) should call `get_all_metrics()` on `GET /metrics` |

---

## Consequences

### Positive
- Single `/metrics` HTTP endpoint satisfies Prometheus scrape
- Existing `MetricForwarder` and `TaskMonitor` continue to work unchanged
- No breaking changes to `GrafanaExporter` or `HarvestMetricsCollector`

### Negative
- Each source still maintains independent in-memory state (no single write-through)
- GrafanaExporter polling thread remains active alongside unified facade

### Mitigated
- `UnifiedMetricsFacade` is additive, not a replacement
- All three underlying collectors can be replaced later with a shared Prometheus registry

---

## References

- RFC-034/035 (GrafanaExporter domain mapping)
- METRICS_SPECIFICATION.md (D-Harvest observability spec)
- `organs/D-Monitoring/organs/metrics_collector.py` — MetricsCollector
- `organs/D-Monitoring/organs/grafana_exporter.py` — GrafanaExporter
- `organs/D_Harvest/observability/metrics_collector.py` — HarvestMetricsCollector
