---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# D-Harvest 监控指标规范

> domain: D-Harvest
> layer: observability
> status: active
> version: 1.0.0
> author: worker-3
> date: 2026-03-24

## 概述

本文档定义D-Harvest知识收割系统的关键监控指标，用于Prometheus监控和Grafana可视化。

---

## 1. 指标分类体系

### 1.1 核心指标类别

| 类别 | 目的 | 优先级 |
|------|------|--------|
| **收割指标** | 监控知识提取操作的吞吐和延迟 | P0 |
| **调度指标** | 监控作业调度和执行状态 | P0 |
| **质量指标** | 监控内容质量和门控通过率 | P1 |
| **存储指标** | 监控持久化和同步状态 | P1 |
| **资源指标** | 监控系统资源使用情况 | P2 |
| **业务指标** | 监控业务价值指标 | P2 |

---

## 2. 详细指标定义

### 2.1 收割指标 (Harvest Metrics)

#### 2.1.1 收割延迟

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `harvest_duration_seconds` | Histogram | 秒 | 单次收割操作耗时 |
| `harvest_extract_duration_seconds` | Histogram | 秒 | 提取阶段耗时 |
| `harvest_store_duration_seconds` | Histogram | 秒 | 存储阶段耗时 |
| `harvest_sync_duration_seconds` | Histogram | 秒 | 同步阶段耗时 |

**标签维度:**
```yaml
labels:
  - source_id: 来源标识 (e.g., "github-repo-xyz")
  - source_type: 来源类型 (file/directory/url/api/git)
  - extractor_type: 提取器类型 (code/doc/api/json/html)
  - status: 操作状态 (success/failed/partial)
```

**聚合规则:**
```yaml
quantiles:
  - 0.50    # p50 延迟
  - 0.95    # p95 延迟
  - 0.99    # p99 延迟
buckets:
  - 0.1
  - 0.5
  - 1
  - 5
  - 10
  - 30
  - 60
  - 300
```

#### 2.1.2 收割吞吐

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `harvests_total` | Counter | 次 | 收割操作总计数 |
| `items_harvested_total` | Counter | 条 | 提取的知识条目总数 |
| `harvest_rate` | Gauge | 条/秒 | 当前收割速率 |

**标签维度:**
```yaml
labels:
  - source_id: 来源标识
  - source_type: 来源类型
  - outcome: 结果类型 (success/failed/skipped)
```

#### 2.1.3 收割错误

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `harvest_errors_total` | Counter | 次 | 收割错误总数 |
| `harvest_error_rate` | Gauge | % | 错误率百分比 |

**标签维度:**
```yaml
labels:
  - source_id: 来源标识
  - error_type: 错误类型
    - network_error: 网络错误
    - parse_error: 解析错误
    - storage_error: 存储错误
    - timeout_error: 超时错误
    - permission_error: 权限错误
  - retry_count: 重试次数

```

---

### 2.2 调度指标 (Scheduler Metrics)

#### 2.2.1 作业状态

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `scheduler_jobs_total` | Gauge | 个 | 作业总数 |
| `scheduler_jobs_by_status` | Gauge | 个 | 按状态分类的作业数 |
| `scheduler_running_jobs` | Gauge | 个 | 当前运行中的作业数 |

**标签维度:**
```yaml
labels:
  - status: 作业状态
    - scheduled: 已调度
    - running: 运行中
    - paused: 已暂停
    - completed: 已完成
    - failed: 已失败
  - schedule_type: 调度类型 (once/interval/event)
  - priority_level: 优先级 (1-10)
```

#### 2.2.2 调度延迟

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `schedule_execution_delay_seconds` | Histogram | 秒 | 从到期到开始执行的延迟 |
| `schedule_queue_wait_seconds` | Histogram | 秒 | 作业在队列中等待时间 |

#### 2.2.3 并发控制

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `scheduler_concurrent_limit` | Gauge | 个 | 并发上限配置 |
| `scheduler_concurrent_usage` | Gauge | 个 | 当前并发使用数 |
| `scheduler_concurrent_utilization` | Gauge | % | 并发槽位利用率 |

---

### 2.3 质量指标 (Quality Metrics)

#### 2.3.1 质量分数

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `quality_score` | Histogram | 分 | 单条知识质量分数 (0-1) |
| `quality_score_avg` | Gauge | 分 | 平均质量分数 |
| `quality_score_by_source` | Gauge | 分 | 按来源的平均质量 |

**标签维度:**
```yaml
labels:
  - source_id: 来源标识
  - rule_name: 质量规则名称
    - length_rule: 长度规则
    - language_rule: 语言规则
    - structure_rule: 结构规则
    - encoding_rule: 编码规则
```

#### 2.3.2 门控指标

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `quality_gate_passed_total` | Counter | 条 | 门控通过总数 |
| `quality_gate_failed_total` | Counter | 条 | 门控拒绝总数 |
| `quality_gate_pass_rate` | Gauge | % | 门控通过率 |

**标签维度:**
```yaml
labels:
  - source_id: 来源标识
  - rejection_reason: 拒绝原因
    - low_quality: 低质量
    - encoding_error: 编码错误
    - language_mismatch: 语言不匹配
    - malformed_structure: 结构异常
```

---

### 2.4 存储指标 (Storage Metrics)

#### 2.4.1 持久化

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `storage_insert_duration_seconds` | Histogram | 秒 | 数据库插入耗时 |
| `storage_query_duration_seconds` | Histogram | 秒 | 查询耗时 |
| `storage_items_total` | Gauge | 条 | 存储的知识条目总数 |
| `storage_duplicates_skipped_total` | Counter | 条 | 跳过的重复条目数 |

**标签维度:**
```yaml
labels:
  - operation: 操作类型 (insert/query/update/delete)
  - table: 表名 (knowledge_items/source_stats)
  - status: 操作状态 (success/failed)
```

#### 2.4.2 同步状态

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `sync_factgraph_lag_items` | Gauge | 条 | 待同步到FactGraph的条目数 |
| `sync_vector_lag_items` | Gauge | 条 | 待生成向量的条目数 |
| `sync_factgraph_duration_seconds` | Histogram | 秒 | FactGraph同步耗时 |
| `sync_vector_duration_seconds` | Histogram | 秒 | 向量同步耗时 |

**标签维度:**
```yaml
labels:
  - target: 同步目标 (factgraph/vector)
  - batch_size: 批次大小
```

---

### 2.5 资源指标 (Resource Metrics)

#### 2.5.1 连接池

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `db_connections_active` | Gauge | 个 | 活跃数据库连接数 |
| `db_connections_idle` | Gauge | 个 | 空闲数据库连接数 |
| `db_connections_wait_duration_seconds` | Histogram | 秒 | 获取连接等待时间 |

#### 2.5.2 内存与缓存

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `cache_size_items` | Gauge | 条 | 缓存条目数 |
| `cache_hit_rate` | Gauge | % | 缓存命中率 |
| `memory_known_facts` | Gauge | 条 | 内存中已知facts数 |

---

### 2.6 业务指标 (Business Metrics)

| 指标名 | 类型 | 单位 | 描述 |
|--------|------|------|------|
| `knowledge_coverage_sources` | Gauge | 个 | 已覆盖的知识来源数 |
| `knowledge_freshness_seconds` | Gauge | 秒 | 最新知识距今时间 |
| `harvest_roi` | Gauge | - | 收割投资回报比 |

---

## 3. 告警阈值规范

### 3.1 P0级告警（立即处理）

| 告警名称 | 条件 | 持续时间 | 通知渠道 |
|----------|------|----------|----------|
| HarvestCriticalFailure | `rate(harvest_errors_total[5m]) > 0.5` | 2分钟 | PagerDuty + 钉钉 |
| StorageDown | `storage_insert_duration_seconds > 30` | 1分钟 | PagerDuty |
| VectorSyncStalled | `sync_vector_lag_items > 10000` | 10分钟 | 邮件 + 钉钉 |

### 3.2 P1级告警（1小时内处理）

| 告警名称 | 条件 | 持续时间 | 通知渠道 |
|----------|------|----------|----------|
| HighErrorRate | `rate(harvest_errors_total[15m]) > 0.1` | 10分钟 | 钉钉 |
| LowQualityRate | `quality_gate_pass_rate < 0.5` | 30分钟 | 邮件 |
| ScheduleBacklog | `scheduler_jobs_by_status{status="scheduled"} > 100` | 15分钟 | 钉钉 |

### 3.3 P2级告警（24小时内处理）

| 告警名称 | 条件 | 持续时间 | 通知渠道 |
|----------|------|----------|----------|
| SlowHarvest | `histogram_quantile(0.95, harvest_duration_seconds) > 60` | 30分钟 | 邮件 |
| LowQualityScore | `quality_score_avg < 0.6` | 1小时 | 邮件 |
| SyncLagWarning | `sync_factgraph_lag_items > 1000` | 1小时 | 邮件 |

---

## 4. PromQL 查询示例

### 4.1 面板查询

```promql
# 收割吞吐量 - 每分钟
sum(rate(harvests_total[1m])) by (source_type)

# 收割成功率
sum(rate(harvests_total{status="success"}[5m])) /
sum(rate(harvests_total[5m]))

# P95收割延迟
histogram_quantile(0.95,
  sum(rate(harvest_duration_seconds_bucket[5m])) by (le, source_type)
)

# 质量门控通过率
sum(rate(quality_gate_passed_total[5m])) /
(sum(rate(quality_gate_passed_total[5m])) + sum(rate(quality_gate_failed_total[5m])))

# 待同步积压
sync_vector_lag_items + sync_factgraph_lag_items

# 作业调度积压
scheduler_jobs_by_status{status="scheduled"}
```

### 4.2 告警查询

```promql
# 收割成功率低于80%
sum(rate(harvests_total{status="success"}[5m])) /
sum(rate(harvests_total[5m])) < 0.8

# P99延迟超过30秒
histogram_quantile(0.99, harvest_duration_seconds) > 30

# FactGraph同步积压
sync_factgraph_lag_items > 5000

# 作业调度延迟
histogram_quantile(0.95, schedule_execution_delay_seconds) > 60
```

---

## 5. 标签命名规范

### 5.1 标签值约定

| 标签名 | 值规范 | 示例 |
|--------|--------|------|
| `source_type` | 小写，连字符分隔 | `git-repo`, `api-endpoint` |
| `status` | 小写，下划线分隔 | `success`, `failed`, `partial` |
| `error_type` | 小写，下划线分隔 | `network_error`, `parse_error` |
| `extractor_type` | 小写 | `code`, `doc`, `api` |

### 5.2 标签基数控制

| 标签名 | 预期基数 | 说明 |
|--------|----------|------|
| `source_type` | <10 | 固定枚举值 |
| `status` | <10 | 固定枚举值 |
| `error_type` | <20 | 固定错误分类 |
| `source_id` | <1000 | 高基数，谨慎使用 |

**注意**: `source_id` 是高基数标签，只在不作为主要聚合维度时使用。

---

## 6. 实现检查清单

- [ ] Prometheus 端点暴露在 `/metrics`
- [ ] 所有指标使用 `d_harvest_` 前缀
- [ ] Histogram 指标包含预定义 bucket
- [ ] Counter 指标使用 `_total` 后缀
- [ ] 关键指标包含 HELP 和 TYPE 注释
- [ ] 告警规则配置到 Prometheus
- [ ] Grafana 仪表板已创建

---

## 7. 变更历史

| 版本 | 日期 | 作者 | 变更说明 |
|------|------|------|----------|
| 1.0.0 | 2026-03-24 | worker-3 | 初始版本 |
