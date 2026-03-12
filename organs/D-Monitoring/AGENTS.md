---
Type: DomainNavigator
Layer: L1
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-09
Authority: 2
Keywords: [monitoring, slo, alerts, metrics, observability, prometheus, audit, tracing, rl]
---

# D-Monitoring Domain — AGENTS.md

## 🗺️ 位置与职责

> `D-Monitoring` 是 B-OS 的**观测性器官**，提供端到端的系统健康可见性。

**Primary responsibility:** Collect → Aggregate → Alert → Report

**重要**: `D_Monitoring` 是 Python 可导入的符号链接，指向 `D-Monitoring/`。**永远不要删除它**。

## 📐 层级位置

```
Z-Core (Authority=1) → Z-Microkernel (Authority=3)
→ D-Monitoring (Authority=2, 观测域)
→ D-Execution (执行域) → ...
```

## 📁 路由表

| 模块 | 路径 | 职责 |
|------|------|------|
| MetricsCollector | `organs/metrics_collector.py` | 采集 TraceContext，计算 P50/P95/P99 |
| SLORecorder | `organs/slo_recorder.py` | 持久化 SLO 观测，评估合规阈值 |
| AlertRouter | `organs/alert_router.py` | 评估指标，分级告警，5分钟抑制 |
| CognitiveTrigger | `organs/cognitive_trigger.py` | AOP 桥：CRITICAL+ → CognitiveLoop |
| TraceIntegrator | `organs/trace_integrator.py` | AOP 桥：注入 uri_router 边界 |
| SLACalculator | `organs/sla_calculator.py` | 滚动窗口可用性计算 |
| PrometheusBridge | `organs/prometheus_bridge.py` | Prometheus 指标注册（PB-1 新增） |
| RLDashboard | `rl_dashboard.py` | RL 训练历史 |

## ✍️ 操作规范

- 所有实现放入 `organs/` 子目录
- 必须继承 `BaseMembrane`（Phase 2 PB-1）
- 使用 SQLite 存储指标数据（`data/db/organs/monitoring/`）
- 遵循 B-OS 命名规范（snake_case.py）
- 保持域间解耦，通过 AOP 钩子接入

## 🔗 依赖关系

- **依赖于**: `nucleus.interfaces.trace_context.TraceContext`, `BaseMembrane`, `CognitiveLoop`
- **被依赖于**: `uri_router`, `bos health` CLI, RL 优化系统
- **对外接口**: `MetricsCollector`, `SLORecorder`, `AlertRouter`, `PrometheusBridge`

## ✅ 验证与测试

```bash
# 运行监控域测试
python3 -m pytest tests/unit/organs/D-Monitoring/ -q --timeout=30 --override-ini="addopts="
```

## 📚 文档位置

- `organs/D-Monitoring/README.md` — 域说明文档
- `docs/40-operations/` — 运维文档
- 本文件的 Architecture Overview 节

## 🔄 如何更新本文件

新增监控模块时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。

验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Monitoring/AGENTS.md`

---

## Purpose

D-Monitoring is the **observability organ** of B-OS SharedBrain. It provides
end-to-end visibility into system health, SLO compliance, alert routing, and
RL training history. Every production request flows through this organ's
pipeline, enabling data-driven incident response and trend analysis.

**Primary responsibility:** Collect → Aggregate → Alert → Report

---

## Architecture Overview

```
uri_router.py
     │
     ▼
TraceIntegrator          ← AOP lifecycle hooks (on_request_start / on_request_end)
     │
     ├─► MetricsCollector   → SQLite metrics.db (P50/P95/P99 per endpoint)
     ├─► SLORecorder        → SQLite slo.db     (availability & latency compliance)
     └─► AlertRouter        → SQLite alerts.db  (4-level, 5-min suppression)
              │
              └─► CognitiveTrigger → CognitiveLoop (CRITICAL+ → auto incident response)
```

---

## Key Classes

### `MetricsCollector` (`organs/metrics_collector.py`)
Collects `TraceContext` observations and computes rolling P50/P95/P99.

| Method | Signature | Purpose |
|--------|-----------|---------|
| `collect(trace)` | `(TraceContext) → None` | Ingest a finished TraceContext |
| `record(endpoint, latency_ms, success)` | `(str, float, bool) → None` | Convenience: record without building TraceContext |
| `get_stats(endpoint, window_minutes)` | `(str, int) → MetricStats \| None` | Rolling-window P50/P95/P99 |

**Extends:** `BaseMembrane` (Phase 2 PB-1)

---

### `SLORecorder` (`organs/slo_recorder.py`)
Persists SLO observations to SQLite and evaluates compliance thresholds.

**Fixes TD-015** — the existing `SLODashboard.record()` was never called before
this class was introduced.

| Method | Signature | Purpose |
|--------|-----------|---------|
| `record(endpoint, latency_ms, success)` | `(str, float, bool) → None` | Record observation + call SLODashboard |
| `get_slo_status(window_minutes)` | `(int) → dict[str, SLOStatus]` | Per-endpoint SLO compliance |

Default thresholds: P95 < 500 ms, availability ≥ 99%.

**Extends:** `BaseMembrane` (Phase 2 PB-1)

---

### `AlertRouter` (`organs/alert_router.py`)
Evaluates `MetricStats` + `SLOStatus` and fires graded, suppressed alerts.

| Alert Level | Latency Trigger | Error Rate Trigger | Routes To |
|-------------|-----------------|--------------------|-----------|
| WARNING | p95 > 500 ms | > 5% | `@Operator` |
| CRITICAL | p95 > 1000 ms | > 15% | `@Prime` |
| EMERGENCY | p95 > 3000 ms | > 50% | `@Prime` |

**Suppression:** 5-minute window per `(level, endpoint)` key prevents alert storms.

| Method | Signature | Purpose |
|--------|-----------|---------|
| `evaluate(stats, slo)` | `(MetricStats, SLOStatus) → list[Alert]` | Single-endpoint evaluation |
| `evaluate_batch(stats_list, slo_map)` | `(list, dict) → list[Alert]` | Multi-endpoint batch |
| `route(alert)` | `(Alert) → str` | Map level → recipient role |

**Extends:** `BaseMembrane` (Phase 2 PB-1)

---

### `CognitiveTrigger` (`organs/cognitive_trigger.py`)
AOP bridge: CRITICAL+ alerts → `CognitiveLoop` automated incident response.

| Method | Purpose |
|--------|---------|
| `handle_alerts(alerts)` | Process alert list; trigger loop for CRITICAL+ |
| `attach_to(router)` | Monkeypatch `router.evaluate` (idempotent) |

**Graceful degradation:** If `CognitiveLoop` is unavailable, logs warning and skips.

---

### `TraceIntegrator` (`organs/trace_integrator.py`)
AOP bridge injected at `uri_router.py` boundary.

| Method | Signature | Purpose |
|--------|-----------|---------|
| `on_request_start(trace_id, endpoint, role_id)` | `(str, str, str\|None) → TraceContext` | Create and start trace |
| `on_request_end(trace, success, error)` | `(TraceContext, bool, str\|None) → None` | Finish trace → metrics → SLO → alerts |

Triggers alert evaluation when `sample_count ≥ 10` (avoids startup noise).

---

### `SLACalculator` (`organs/sla_calculator.py`)
Rolling-window availability calculator with breach detection.

- **Target SLA:** 99.5% (configurable via `TARGET_SLA`)
- **API:** `record_event()`, `get_availability()`, `get_sla_status()`, `get_history()`, `register_alert_callback()`

---

### `RLTrainingHistory` (`rl_dashboard.py`)
SQLite-backed training history for `QLearningAgent` (Module M10C-2).

| Method | Purpose |
|--------|---------|
| `record_step(step, state, action, reward, q_value, epsilon)` | Persist training step |
| `get_history(limit)` | Retrieve steps oldest-first |
| `get_stats()` | Aggregate statistics (total, avg_reward, etc.) |
| `clear()` | Empty all history |

---

### `PrometheusBridge` (`organs/prometheus_bridge.py`) — **NEW in PB-1**
In-process Prometheus metrics registry and text-format exposition.

| Method | Purpose |
|--------|---------|
| `register_gauge(name, help, labels)` | Register a gauge metric |
| `register_counter(name, help, labels)` | Register a counter metric |
| `set_gauge(name, value, labels)` | Set gauge value |
| `increment_counter(name, amount, labels)` | Increment counter |
| `expose_metrics()` | Render Prometheus text format |

No hard dependency on `prometheus_client` — pure-Python registry.

**Extends:** `BaseMembrane`

---

## Test Coverage (Phase 2 PB-1 baseline)

| Class | Test File | Test Count |
|-------|-----------|-----------|
| `SLACalculator` | `test_sla_calculator.py` | 40 |
| `SLORecorder` | `test_monitoring_comprehensive.py` | 8 |
| `MetricsCollector` | `test_monitoring_comprehensive.py` | 5 |
| `AlertRouter` | `test_monitoring_comprehensive.py` | 8 |
| `CognitiveTrigger` | `test_monitoring_comprehensive.py` | 5 |
| `TraceIntegrator` | `test_monitoring_comprehensive.py` | 5 |
| `RLTrainingHistory` | `test_monitoring_comprehensive.py` | 7 |
| **Total** | | **78** |

Run the suite:
```bash
python3 -m pytest tests/unit/organs/D-Monitoring/ -q --timeout=30 --override-ini="addopts="
```

---

## Integration Points

| Depends On | Why |
|------------|-----|
| `nucleus.interfaces.trace_context.TraceContext` | Core trace data model |
| `organs.D_Monitoring.slo_dashboard.SLODashboard` | Legacy dashboard (bridged by SLORecorder) |
| `nucleus.Z_Microkernel.gateways.base_membrane.BaseMembrane` | Energy metering + organ lifecycle |
| `organs.D_Governance.organs.cognitive_loop.CognitiveLoop` | Automated incident response (optional) |

| Consumed By | How |
|-------------|-----|
| `nucleus.Z_Microkernel.gateways.uri_router` | TraceIntegrator AOP hooks |
| `bos health` CLI command | `SLORecorder.get_slo_status()` |
| RL optimization system | `RLDashboard.training_stats()` |
| Future Prometheus scraper | `PrometheusBridge.expose_metrics()` |

---

## SQLite Database Paths

| Database | Default Path | Purpose |
|----------|-------------|---------|
| metrics.db | `data/db/organs/monitoring/metrics.db` | Raw P50/P95/P99 samples |
| slo.db | `data/db/organs/monitoring/slo.db` | SLO compliance records |
| alerts.db | `data/db/organs/monitoring/alerts.db` | Alert suppression state |
| rl_history.db | `data/db/organs/monitoring/rl_history.db` | RL training steps |
| sla_events.db | configurable | SLA event log |

---

## Phase History

| Phase | Changes |
|-------|---------|
| Phase 1 | Initial implementation: MetricsCollector, SLORecorder, AlertRouter, TraceIntegrator, CognitiveTrigger, RLDashboard, SLACalculator |
| Phase 2 PB-1 | +BaseMembrane on MetricsCollector/SLORecorder/AlertRouter; +AGENTS.md; +PrometheusBridge; +38 comprehensive tests |
