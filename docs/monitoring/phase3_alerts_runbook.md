# Phase 3 Alert Runbook

FactGraph Phase 3告警处理手册 - 智能衰减与CRDT同步

---

## Table of Contents

1. [Critical Alerts](#critical-alerts)
2. [Warning Alerts](#warning-alerts)
3. [Info Alerts](#info-alerts)
4. [General Procedures](#general-procedures)

---

## Critical Alerts

### FreshnessDecayFailed

**症状**: 新鲜度衰减操作失败

**告警条件**: `rate(factgraph_freshness_decay_executions_total{status="failed"}[5m]) > 0`

**影响**:
- 陈旧知识无法自动降级
- 低重要性事实堆积

**诊断步骤**:

1. **检查日志**:
   ```bash
   # 查看FactGraph错误日志
   grep "FactGraph.*freshness.*error" /var/log/b-os/factgraph.log | tail -50

   # 检查数据库锁定
   grep "database is locked" /var/log/b-os/factgraph.log
   ```

2. **验证数据库健康**:
   ```bash
   # 检查数据库文件完整性
   sqlite3 /path/to/fact_graph.db "PRAGMA integrity_check;"

   # 检查数据库大小
   du -h /path/to/fact_graph.db

   # 检查表锁状态
   sqlite3 /path/to/fact_graph.db "PRAGMA database_list;"
   ```

3. **检查内存和磁盘**:
   ```bash
   # 检查可用内存
   free -h

   # 检查磁盘空间
   df -h /path/to/database/dir
   ```

**解决方案**:

| 原因 | 解决方案 |
|------|----------|
| 数据库锁定 | 等待其他事务完成，或重启HarvestScheduler |
| 磁盘满 | 清理空间或迁移数据库到更大磁盘 |
| 数据库损坏 | 从备份恢复 |
| 内存不足 | 增加服务器内存或减少批量大小 |

**预防措施**:
- 配置数据库备份策略
- 监控磁盘空间使用
- 设置合理的批量处理大小

---

### CRDTSyncFailed

**症状**: CRDT同步失败率过高

**告警条件**: `rate(factgraph_crdt_sync_snapshots_merged_total{status="failed"}[5m]) > 0.1`

**影响**:
- 节点知识不同步
- 集群状态分歧

**诊断步骤**:

1. **检查网络连接**:
   ```bash
   # 测试到其他节点的连接
   ping <remote-node-host>
   telnet <remote-node-host> <sync-port>

   # 检查防火墙规则
   sudo iptables -L -n | grep <sync-port>
   ```

2. **查看同步日志**:
   ```bash
   # 查看同步错误
   grep "CRDT.*sync.*failed\|merge.*error" /var/log/b-os/factgraph.log | tail -50

   # 检查节点ID冲突
   grep "BOS_NODE_ID" /var/log/b-os/factgraph.log
   ```

3. **验证快照内容**:
   ```bash
   # 检查快照大小
   curl -s http://localhost:9090/metrics | grep crdt_sync_facts_per_snapshot
   ```

**解决方案**:

| 原因 | 解决方案 |
|------|----------|
| 网络不可达 | 修复网络配置或防火墙规则 |
| 节点ID冲突 | 重启节点并使用唯一BOS_NODE_ID |
| 快照过大 | 启用增量同步或增加超时时间 |
| Schema不匹配 | 更新所有节点到相同版本 |

**预防措施**:
- 部署前验证BOS_NODE_ID唯一性
- 配置网络监控
- 使用增量同步减少快照大小

---

## Warning Alerts

### LargeSnapshotSize

**症状**: 同步快照过大

**告警条件**: `histogram_quantile(0.95, rate(factgraph_crdt_sync_facts_per_snapshot_bucket[5m])) > 5000`

**影响**:
- 同步延迟增加
- 内存使用过高
- 超时风险

**诊断步骤**:

1. **检查知识总数**:
   ```bash
   sqlite3 /path/to/fact_graph.db "SELECT COUNT(*) FROM fact_triples;"
   ```

2. **分析快照内容**:
   ```python
   # 查看快照统计
   import sqlite3
   conn = sqlite3.connect("fact_graph.db")
   cursor = conn.execute("""
       SELECT COUNT(*), AVG(LENGTH(vector_clock))
       FROM fact_triples
       WHERE timestamp > datetime('now', '-1 day')
   """)
   print(cursor.fetchone())
   ```

**解决方案**:

| 方案 | 描述 |
|------|------|
| 启用增量同步 | 使用`since_timestamp`参数 |
| 调整同步频率 | 减少全量同步，增加增量同步 |
| 清理陈旧数据 | 运行`apply_freshness_decay`降低重要性 |
| 分片同步 | 按时间范围分批同步 |

**配置示例**:
```python
# 增量同步配置
snapshot = node.generate_sync_snapshot(
    since_timestamp=last_sync_time  # 只同步变更
)
```

---

### StaleDataRatio

**症状**: 陈旧数据比例过高

**告警条件**: `(sum(factgraph_fact_freshness_score{age_bucket=">=90d"}) / sum(factgraph_fact_freshness_score)) > 0.3`

**影响**:
- 查询相关性降低
- 存储浪费

**诊断步骤**:

1. **分析陈旧数据分布**:
   ```bash
   sqlite3 /path/to/fact_graph.db "
       SELECT
           CASE
               WHEN timestamp < datetime('now', '-90 days') THEN '>=90d'
               WHEN timestamp < datetime('now', '-30 days') THEN '30-90d'
               ELSE '<30d'
           END as age_bucket,
           COUNT(*),
           AVG(importance)
       FROM fact_triples
       GROUP BY age_bucket;
   "
   ```

2. **检查衰减任务**:
   ```bash
   # 查看衰减任务最后执行时间
   grep "apply_freshness_decay" /var/log/b-os/factgraph.log | tail -5
   ```

**解决方案**:

| 方案 | 描述 |
|------|------|
| 运行衰减任务 | 执行`apply_freshness_decay(threshold_days=90)` |
| 调整衰减阈值 | 降低`threshold_days`使衰减更激进 |
| 清理低重要性数据 | 直接删除`importance < 0.2`的事实 |
| 导出归档 | 将陈旧数据导出到冷存储 |

---

## Info Alerts

### LowFreshnessDecayActivity

**症状**: 衰减任务未运行

**告警条件**: `increase(factgraph_freshness_decay_executions_total[24h]) < 1`

**影响**:
- 知识老化机制不活跃
- 重要性分数未更新

**诊断步骤**:

1. **检查HarvestScheduler**:
   ```bash
   # 查看调度器状态
   ps aux | grep harvest_scheduler

   # 查看配置
   cat /etc/b-os/harvest_scheduler.toml | grep freshness_decay
   ```

2. **验证任务配置**:
   ```bash
   # 检查cron配置
   crontab -l | grep freshness
   ```

**解决方案**:

| 方案 | 描述 |
|------|------|
| 启动HarvestScheduler | `systemctl start harvest-scheduler` |
| 启用衰减任务 | 在配置中设置`enable_freshness_decay = true` |
| 手动触发 | `python -c "from organs.D_Memory.organs.fact_graph import FactGraph; FactGraph().apply_freshness_decay()"` |

---

### DefaultNodeIDInUse

**症状**: 使用默认节点ID

**告警条件**: `factgraph_node_id_info{node_id="local"} > 0`

**影响**:
- 多节点部署时可能冲突
- 无法追踪知识来源

**解决方案**:

```bash
# 设置唯一节点ID
export BOS_NODE_ID="node-$(hostname)-$(uuidgen | cut -c1-8)"
systemctl restart factgraph
```

**验证**:
```bash
# 检查新节点ID
grep "BOS_NODE_ID" /var/log/b-os/factgraph.log | tail -1
```

---

### CRDTSyncNoActivity

**症状**: 无CRDT同步活动

**告警条件**: `increase(factgraph_crdt_sync_snapshots_generated_total[1h]) == 0`

**影响**:
- 知识未复制
- 单点故障风险

**诊断步骤**:

1. **检查同步配置**:
   ```bash
   cat /etc/b-os/factgraph.toml | grep -A5 crdt_sync
   ```

2. **验证远程节点**:
   ```bash
   # 查看配置的远程节点
   grep "remote_node" /etc/b-os/factgraph.toml
   ```

**解决方案**:

| 方案 | 描述 |
|------|------|
| 配置远程节点 | 在配置中添加`remote_nodes = ["node1", "node2"]` |
| 启用同步 | 设置`enable_crdt_sync = true` |
| 手动触发同步 | 调用`node.generate_sync_snapshot()`和`merge_remote_snapshot()` |

---

## General Procedures

### Prometheus配置示例

```yaml
# /etc/prometheus/prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - 'monitoring/prometheus/alerts/phase3_rules.yml'

scrape_configs:
  - job_name: 'factgraph'
    static_configs:
      - targets: ['localhost:9090']
    metrics_path: '/metrics'
```

### 验证告警规则

```bash
# 检查规则语法
promtool check rules monitoring/prometheus/alerts/phase3_rules.yml

# 测试告警
promtool test rules monitoring/prometheus/alerts/phase3_rules.yml
```

### 常用Prometheus查询

```promql
# 衰减成功率
rate(factgraph_freshness_decay_executions_total{status="success"}[5m]) /
rate(factgraph_freshness_decay_executions_total[5m])

# 同步成功率
rate(factgraph_crdt_sync_snapshots_merged_total{status="success"}[5m]) /
rate(factgraph_crdt_sync_snapshots_merged_total[5m])

# 平均快照大小
rate(factgraph_crdt_sync_facts_per_snapshot_sum[5m]) /
rate(factgraph_crdt_sync_facts_per_snapshot_count[5m])

# 新鲜度分布
sum by (age_bucket) (factgraph_fact_freshness_score)
```

### 紧急关闭

如果告警导致系统不稳定：

```bash
# 禁用衰减
# /etc/b-os/harvest_scheduler.toml
enable_freshness_decay = false

# 禁用同步
# /etc/b-os/factgraph.toml
enable_crdt_sync = false

# 重启服务
systemctl restart harvest-scheduler factgraph
```

### 联系支持

如果runbook无法解决问题：
- 收集日志: `/var/log/b-os/factgraph.log`
- 收集指标: Prometheus导出JSON
- 系统信息: `uname -a`, `df -h`, `free -h`

---

**版本**: 1.0.0
**更新日期**: 2026-03-17
**维护者**: D-Memory Team
