---
Type: DomainNavigator
Layer: L1
Domain: monitoring
Status: ACTIVE
Updated: 2026-04-30
Authority: 2
Compiled-From: []
Keywords: [monitoring, prometheus, grafana, alerting, dashboards, slo, observability]
---

# 📊 monitoring — 监控配置目录

## ⚡ 快查

- 改 Prometheus 告警规则 → `monitoring/prometheus/`
- 改 Grafana 仪表盘 → `monitoring/grafana/`
- 想看运行时指标导出 → `organs/D-Monitoring/`（**不在这里**）

## 🗺️ 位置与职责

> `monitoring/` 收纳 SharedBrain B-OS 的**静态监控配置**——Prometheus 告警规则与 Grafana 仪表盘 JSON。它是配置 SSOT，不含任何 Python 运行时代码。
>
> 与 `organs/D-Monitoring/`（在线指标采集 / 暴露 organ）的边界：
> - **`monitoring/`**：**配置**（rules / dashboards JSON，被 Prometheus / Grafana 加载）
> - **`organs/D-Monitoring/`**：**运行时**（指标导出器、scrape endpoint 实现）

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `prometheus/` | Prometheus 告警规则配置（`*.yml`） | 调整告警阈值 / 新增告警 |
| `grafana/` | Grafana 仪表盘 JSON | 改/加面板 |

## ✍️ 操作规范

### 工作守则

- 修改告警规则需了解 Prometheus 语法（PromQL）
- 仪表盘配置使用 Grafana JSON 格式
- 告警阈值调整应基于 SLO 要求
- 告警规则按组件和优先级组织
- 仪表盘按功能域分类（D-Execution、D-Memory 等）
- 使用 labels 进行多维聚合

### 验证要求

- `promtool check rules monitoring/prometheus/*.yml` 校验告警规则语法
- 确保 Grafana 仪表盘 JSON 格式正确（`jq . monitoring/grafana/*.json`）

## 🔗 依赖关系

### 内部
- `organs/D-Monitoring/` — 监控指标导出（运行时对应物）
- 各 D-Domain — 暴露领域特定指标

### 外部
- Prometheus — 指标采集与存储
- Grafana — 可视化仪表盘
- AlertManager — 告警路由

## ✅ 验证与测试

```bash
# 配置语法
promtool check rules monitoring/prometheus/*.yml
jq . monitoring/grafana/*.json > /dev/null

# 完整套（治理）
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- 运行时对应：`organs/D-Monitoring/AGENTS.md`
- 部署 / SLO：`docs/40-operations/`

## 🔄 如何更新本文件

- 新增 `monitoring/<topic>/` 子目录 → 同步加到路由表
- 修改后跑：`python3 organs/D-Logos/organs/context_compiler.py --validate monitoring/AGENTS.md`
