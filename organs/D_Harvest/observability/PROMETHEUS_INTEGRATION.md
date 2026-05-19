---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Prometheus 集成指南

> domain: D-Harvest
> layer: observability
> status: active
> version: 1.0.0

## 概述

本文档说明如何将D-Harvest指标集成到Prometheus监控系统。

---

## 1. 快速开始

### 1.1 启动D-Harvest指标服务器

```python
from organs.D_Harvest.observability import (
    PrometheusServer,
    get_global_collector,
)

# 获取全局收集器
collector = get_global_collector()

# 启动Prometheus服务器
server = PrometheusServer(port=9090, collector=collector)
server.start()

print(f"Metrics available at: {server.metrics_url}")
```

### 1.2 启动Prometheus

```bash
# 安装Prometheus（如未安装）
brew install prometheus  # macOS
# 或下载: https://prometheus.io/download/

# 复制配置文件
cp organs/D_Harvest/observability/prometheus.yml /path/to/prometheus/
cp organs/D_Harvest/observability/alerts.yml /path/to/prometheus/

# 启动Prometheus
prometheus --config.file=prometheus.yml
```

### 1.3 验证集成

1. 访问Prometheus UI: http://localhost:9090
2. 执行查询: `up{job="d-harvest"}`
3. 应该看到值为 `1` 表示目标健康

---

## 2. 配置详解

### 2.1 抓取间隔配置

```yaml
scrape_configs:
  - job_name: 'd-harvest'
    scrape_interval: 15s      # 每15秒抓取一次
    scrape_timeout: 10s       # 单次抓取超时
    metrics_path: '/metrics'  # 指标端点路径
    static_configs:
      - targets: ['localhost:9090']
```

**推荐配置：**
- 开发环境: 15s 抓取间隔
- 生产环境: 30s 抓取间隔
- 高频监控: 5s 抓取间隔

### 2.2 数据保留配置

```yaml
storage:
  tsdb:
    path: './data/prometheus'
    retention:
      time: 15d        # 保留15天数据
      # size: 10GB     # 或按磁盘大小限制
```

**推荐保留期：**
- 开发环境: 7天
- 生产环境: 30天
- 合规要求: 90天+

---

## 3. PromQL 查询参考

### 3.1 核心指标查询

```promql
# 收割吞吐量 - 每分钟
sum(rate(d_harvest_harvests_total[1m])) by (source_type)

# 收割成功率
sum(rate(d_harvest_harvests_total{status="success"}[5m])) /
sum(rate(d_harvest_harvests_total[5m]))

# P95收割延迟
histogram_quantile(0.95,
  sum(rate(d_harvest_harvest_duration_seconds_bucket[5m])) by (le, source_type)
)

# 质量门控通过率
sum(rate(d_harvest_quality_gate_passed_total[5m])) /
(sum(rate(d_harvest_quality_gate_passed_total[5m])) +
 sum(rate(d_harvest_quality_gate_failed_total[5m])))

# 待同步积压
d_harvest_sync_vector_lag_items + d_harvest_sync_factgraph_lag_items

# 作业调度积压
sum(d_harvest_scheduler_jobs_total{status="scheduled"})
```

### 3.2 趋势分析查询

```promql
# 1小时收割趋势
rate(d_harvest_items_harvested_total[1h])

# 按来源的延迟趋势
histogram_quantile(0.95,
  sum(rate(d_harvest_harvest_duration_seconds_bucket[5m])) by (le, source_id)
) > 0

# 质量分数分布
count(d_harvest_quality_score) by (source_type)
```

---

## 4. 告警配置

### 4.1 告警级别说明

| 级别 | 响应时间 | 通知渠道 | 示例 |
|------|----------|----------|------|
| **critical** | 立即 | PagerDuty + 钉钉 | 收割严重故障 |
| **warning** | 1小时内 | 邮件 + 钉钉 | 高错误率 |
| **info** | 24小时内 | 邮件 | 覆盖率下降 |

### 4.2 自定义告警

编辑 `alerts.yml` 添加自定义规则：

```yaml
groups:
  - name: custom_alerts
    rules:
      - alert: MyCustomAlert
        expr: d_harvest_harvests_total > 1000
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "收割量超过阈值"
```

---

## 5. Grafana 集成

### 5.1 数据源配置

1. 登录Grafana
2. Configuration → Data Sources → Add data source
3. 选择 Prometheus
4. 设置 URL: `http://localhost:9090`
5. 点击 Save & Test

### 5.2 推荐面板配置

详见 `GRAFANA_DASHBOARDS.md`（P2-5任务交付物）

---

## 6. 故障排查

### 6.1 指标不可见

**问题**: Prometheus查询不到指标

**检查步骤**:
```bash
# 1. 验证指标服务器运行中
curl http://localhost:9090/metrics

# 2. 检查Prometheus目标状态
curl http://localhost:9090/api/v1/targets

# 3. 验证配置文件语法
promtool check config prometheus.yml
```

### 6.2 告警不触发

**问题**: 告警规则不生效

**检查步骤**:
```bash
# 1. 验证告警规则语法
promtool check rules alerts.yml

# 2. 检查规则加载状态
# 访问: http://localhost:9090/alerts

# 3. 查看告警评估日志
# 访问: http://localhost:9090/graph
```

### 6.3 高基数问题

**问题**: 指标基数过高导致性能问题

**解决方案**:
- 限制 `source_id` 标签的使用
- 使用 `source_type` 代替高基数标签
- 配置基数限制:
```yaml
scrape_configs:
  - sample_limit: 10000
```

---

## 7. 性能优化

### 7.1 抓取优化

```yaml
# 减少抓取频率
scrape_interval: 30s

# 启用压缩
compression: gzip

# 限制样本数量
sample_limit: 50000
```

### 7.2 存储优化

```yaml
storage:
  tsdb:
    # 启用WAL压缩
    wal_compression: true

    # 内存限制
    max_blocks_to_retain: 2
```

---

## 8. 生产部署建议

### 8.1 高可用配置

```yaml
# 多副本Prometheus
scrape_configs:
  - job_name: 'd-harvest-ha'
    static_configs:
      - targets: ['host1:9090', 'host2:9090', 'host3:9090']
```

### 8.2 远程存储

```yaml
# 配置远程写入
remote_write:
  - url: "https://cortex.example.com/api/v1/push"
    headers:
      X-Cortex-Tenant: "d-harvest"
```

---

## 9. 检查清单

- [ ] Prometheus服务器已安装
- [ ] 配置文件已复制到正确位置
- [ ] D-Harvest指标服务器运行在9090端口
- [ ] Prometheus成功抓取目标（状态为UP）
- [ ] 告警规则已加载且无语法错误
- [ ] Grafana数据源已配置
- [ ] 测试告警能够触发

---

## 10. 相关文档

- [METRICS_SPECIFICATION.md](./METRICS_SPECIFICATION.md) - 指标规范
- [alerts.yml](./alerts.yml) - 告警规则配置
- [prometheus.yml](./prometheus.yml) - Prometheus配置
