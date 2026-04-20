---
Type: Organ Documentation
Status: Active
Version: 1.0.0
Owner: @Prime
Layer: D-Monitoring
Constraint: Alert suppression window must be at least 5 minutes for CRITICAL+
Summary: '监控域 - 提供 SLO/SLI 管理、异常检测、分级告警与实时可观测性仪表盘'
Tags:
- monitoring
- alerting
- observability
- slo
Authority: organs/D-Monitoring/AGENTS.md
---

# D-Monitoring - 监控域

**版本**: 1.0.0
**状态**: Active
**作者**: @Copilot
**日期**: 2026-04-20

---

## 概述

D-Monitoring 提供全链路可观测性基础设施。核心能力包括：SLO/SLI 录入与智能 SLA 计算（自适应阈值）、多引擎异常检测（统计学、机器学习、深度学习）、分级告警路由（INFO / WARNING / CRITICAL / EMERGENCY，CRITICAL 及以上强制 5 分钟抑制窗口）。

同时提供实时仪表盘、服务拓扑视图、分布式追踪集成、Prometheus 指标桥接与 Grafana 导出器。UnifiedMetricsFacade 作为统一指标访问入口，屏蔽底层采集器差异。认知触发器（CognitiveTrigger）支持基于告警模式的自动化认知循环。

## 核心组件

| 组件 | 路径 | 说明 |
|------|------|------|
| IntelligentSLOEngine | `organs/intelligent_slo_engine.py` | SLO/SLI 引擎，自适应阈值 |
| AdvancedAnomalyDetector | `organs/advanced_anomaly_detector.py` | ML 异常检测引擎 |
| DeepLearningAnomalyDetector | `organs/deep_learning_anomaly_detector.py` | 深度学习异常检测 |
| AnomalyDetector | `organs/anomaly_detector.py` | 基础统计异常检测 |
| AlertRouter | `organs/alert_router.py` | 分级告警路由 |
| AlertAggregator | `organs/alert_aggregator.py` | 告警聚合与去重 |
| AlertRuleValidator | `organs/alert_rule_validator.py` | 告警规则校验 |
| CognitiveTrigger | `organs/cognitive_trigger.py` | 认知循环告警触发器 |
| GrafanaExporter | `organs/grafana_exporter.py` | Grafana 仪表盘导出 |
| PrometheusBridge | `organs/exporters/prometheus_bridge.py` | Prometheus 指标桥接 |
| MetricsCollector | `organs/exporters/metrics_collector.py` | 指标采集器 |
| MetricCardinalityController | `organs/exporters/metric_cardinality_controller.py` | 指标基数控制 |
| DashboardV2 | `organs/dashboard_v2.py` | 实时监控仪表盘 |
| UnifiedMetricsFacade | `organs/unified_metrics_facade.py` | 统一指标访问门面 |
| OutcomeCollector | `organs/outcome_collector.py` | 执行结果采集器 |

## BOS-URI 接口

```
bos://monitoring/slo/record          # 录入 SLO/SLI 指标
bos://monitoring/slo/status          # 查询 SLO 达成状态
bos://monitoring/anomaly/detect      # 触发异常检测
bos://monitoring/alert/send          # 发送告警
bos://monitoring/alert/suppress      # 告警抑制管理
bos://monitoring/metrics/push        # 推送自定义指标
bos://monitoring/metrics/query       # 查询指标数据
bos://monitoring/dashboard/snapshot  # 仪表盘快照
bos://monitoring/topology/view       # 服务拓扑视图
```

## 架构约束

- CRITICAL 及以上级别告警强制 5 分钟抑制窗口，防止告警风暴
- 异常检测引擎按统计 → ML → 深度学习逐级升级
- 指标基数控制器限制高基数标签扩散
- Prometheus 桥接遵循 OpenMetrics 命名规范
- UnifiedMetricsFacade 为唯一对外指标查询入口

## 依赖关系

- **被依赖**: 全部 `D-*` 器官（指标上报）、`D-Governance`（SLA 审计）、`D-Harness`（测试指标）
- **依赖于**: `Z-Microkernel`（BOS-URI 路由、EventBus）、`Z-Core`（系统配置）
