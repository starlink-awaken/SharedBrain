<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-03-20 | Updated: 2026-03-20 -->

# monitoring

## Purpose
监控配置目录。包含 Prometheus 指标采集和 Grafana 可视化配置。

## Key Files

无独立文件，所有配置在子目录中。

## Subdirectories

| Directory | Purpose |
|-----------|---------|
| `prometheus/` | Prometheus 告警规则配置 |
| `grafana/` | Grafana 仪表盘配置 |

## For AI Agents

### Working In This Directory
- 修改告警规则需了解 Prometheus 语法
- 仪表盘配置使用 Grafana JSON 格式
- 告警阈值调整应基于 SLO 要求

### Testing Requirements
- 使用 `promtool check rules` 验证告警规则语法
- 确保 Grafana 仪表盘 JSON 格式正确

### Common Patterns
- 告警规则按组件和优先级组织
- 仪表盘按功能域分类（D-Execution, D-Memory 等）
- 使用标签（labels）进行多维聚合

## Dependencies

### Internal
- `organs/D-Monitoring/` - 监控指标导出
- 各 D-Domain - 暴露领域特定指标

### External
- Prometheus - 指标采集与存储
- Grafana - 可视化仪表盘
- AlertManager - 告警路由

<!-- MANUAL: 监控配置相关的手动注释 -->
