---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Grafana 仪表板使用手册

> domain: D-Harvest
> layer: observability
> status: active
> version: 1.0.0

## 概述

本文档说明D-Harvest Grafana监控仪表板的使用方法。

---

## 1. 导入仪表板

### 1.1 通过UI导入

1. 登录Grafana
2. 导航到 **Dashboards** → **Import**
3. 选择 **Upload JSON file**
4. 上传 `grafana-dashboard.json`
5. 选择Prometheus数据源
6. 点击 **Import**

### 1.2 通过API导入

```bash
curl -X POST \
  http://localhost:3000/api/dashboards/db \
  -H "Content-Type: application/json" \
  -d @organs/D_Harvest/observability/grafana-dashboard.json
```

---

## 2. 仪表板布局

### 2.1 概览行 (顶部)

| 面板 | 指标 | 说明 |
|------|------|------|
| 收割概览 | `rate(harvests_total)` | 当前收割速率 |
| 收割成功率 | 成功收割/总收割 | 实时成功率百分比 |
| 知识条目总数 | `storage_items_total` | 累计存储条目数 |
| 平均质量分数 | `quality_score_avg` | 整体质量评分 |
| 同步积压 | 待同步条目数 | FactGraph + 向量 |
| 活跃告警 | `ALERTS` | 当前触发告警数 |

### 2.2 趋势分析区 (中部)

| 面板 | 类型 | 时间范围 |
|------|------|----------|
| 收割吞吐量趋势 | 折线图 | 1小时 |
| 收割延迟分布 | 折线图 | 1小时 |
| 质量门控通过率 | 折线图 | 1小时 |
| 质量分数分布 | 热力图 | 1小时 |
| 调度作业状态 | 饼图 | 实时 |

### 2.3 同步监控区

| 面板 | 指标 | 说明 |
|------|------|------|
| FactGraph同步延迟 | P95延迟 + 积压 | 同步性能 |
| 向量同步延迟 | P95延迟 + 积压 | 向量性能 |

### 2.4 错误分析区

| 面板 | 类型 | 说明 |
|------|------|------|
| 错误率趋势 | 折线图 | 按错误类型分类 |
| 错误详情 | 表格 | TOP 10错误来源 |
| 活跃告警列表 | 表格 | 所有触发中的告警 |

---

## 3. 关键查询

### 3.1 收割性能

```promql
# 收割吞吐量 - 每分钟
sum(rate(d_harvest_harvests_total[1m])) by (source_type)

# P95收割延迟
histogram_quantile(0.95,
  sum(rate(d_harvest_harvest_duration_seconds_bucket[5m])) by (le, source_type)
)

# 收割成功率
sum(rate(d_harvest_harvests_total{status="success"}[5m])) /
sum(rate(d_harvest_harvests_total[5m])) * 100
```

### 3.2 质量分析

```promql
# 质量门控通过率
sum(rate(d_harvest_quality_gate_passed_total[5m])) /
(sum(rate(d_harvest_quality_gate_passed_total[5m])) +
 sum(rate(d_harvest_quality_gate_failed_total[5m]))) * 100

# 平均质量分数
avg(d_harvest_quality_score_avg) by (source_type)
```

### 3.3 同步状态

```promql
# FactGraph同步积压
d_harvest_sync_factgraph_lag_items

# 向量同步积压
d_harvest_sync_vector_lag_items

# 同步P95延迟
histogram_quantile(0.95,
  rate(d_harvest_sync_factgraph_duration_seconds_bucket[5m])
)
```

---

## 4. 告警配置

### 4.1 Grafana告警规则

在仪表板中配置Grafana原生告警：

1. 编辑面板
2. 切换到 **Alert** 标签
3. 设置条件（例如：`error_rate > 0.1`）
4. 配置通知渠道
5. 保存仪表板

### 4.2 推荐告警规则

| 指标 | 条件 | 级别 |
|------|------|------|
| 收割错误率 | `> 10%` | Warning |
| P95延迟 | `> 60s` | Warning |
| 质量通过率 | `< 80%` | Warning |
| 同步积压 | `> 10000` | Critical |

---

## 5. 自定义面板

### 5.1 添加新面板

1. 点击仪表板顶部 **Add panel**
2. 选择可视化类型
3. 配置查询
4. 设置样式和阈值
5. 保存

### 5.2 面板变量

支持按以下变量过滤：

- `source_type`: 来源类型 (git, api, file, url)
- `source_id`: 具体来源ID
- `severity`: 告警级别

---

## 6. 故障排查

### 6.1 数据不显示

**检查清单：**
- [ ] Prometheus数据源已配置
- [ ] 数据源连接正常
- [ ] 指标名称正确
- [ ] 时间范围设置合理

### 6.2 查询报错

**常见错误：**

| 错误 | 原因 | 解决方案 |
|------|------|----------|
| `no data` | 指标不存在 | 检查指标名称 |
| `query timeout` | 查询太复杂 | 增大查询时间窗口 |
| `invalid query` | PromQL语法错误 | 检查括号和引号 |

### 6.3 面板显示异常

**重置面板：**
1. 点击面板标题 → **Edit**
2. 检查查询和配置
3. 如果仍有问题，删除面板重新添加

---

## 7. 性能优化

### 7.1 查询优化

- 使用 `rate()` 而非 `increase()`
- 限制时间范围（避免过长的查询）
- 使用 `by()` 子句减少数据量

### 7.2 刷新设置

| 环境 | 刷新间隔 | 时间范围 |
|------|----------|----------|
| 开发 | 30s | 1h |
| 测试 | 1m | 6h |
| 生产 | 30s | 24h |

---

## 8. 快捷键

| 快捷键 | 功能 |
|--------|------|
| `d` | 快速切换时间范围 |
| `h` | 显示帮助 |
| `t` | 切换主题（亮/暗） |
| `k` | 打开/关闭面板编辑模式 |

---

## 9. 导出和分享

### 9.1 导出仪表板

1. **Dashboards** → **Manage**
2. 选择仪表板
3. **Settings** → **JSON Model**
4. 复制JSON或下载文件

### 9.2 分享快照

1. 点击右上角 **Share** 图标
2. 选择 **Snapshot**
3. 生成快照链接
4. 分享链接（无需Grafana登录）

---

## 10. 相关资源

- [Grafana文档](https://grafana.com/docs/)
- [PromQL查询语言](https://prometheus.io/docs/prometheus/latest/querying/basics/)
- [METRICS_SPECIFICATION.md](./METRICS_SPECIFICATION.md) - 指标规范
- [PROMETHEUS_INTEGRATION.md](./PROMETHEUS_INTEGRATION.md) - Prometheus集成指南
