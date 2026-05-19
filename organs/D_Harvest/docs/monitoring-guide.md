---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# D-Harvest 监控告警指南

**版本**: v1.0
**最后更新**: 2026-03-18
**维护者**: CTO Team

---

## 📊 概述

D-Harvest 监控告警系统基于 Prometheus + Grafana 架构，提供全面的性能监控、质量跟踪和故障告警能力。

### 监控架构

```
┌─────────────────┐     ┌──────────────┐     ┌─────────────┐
│  D-Harvest Pods │────▶│  Prometheus  │────▶│  Grafana    │
│   (metrics)     │     │  (scrape)    │     │ (dashboard) │
└─────────────────┘     └──────────────┘     └─────────────┘
                              │
                              ▼
                       ┌──────────────┐
                       │ AlertManager │
                       │  (routing)   │
                       └──────────────┘
```

---

## 🚀 快速开始

### 本地开发环境（Docker Compose）

**启动监控栈：**

```bash
# 启动所有服务（包括 Prometheus 和 Grafana）
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f prometheus
docker-compose logs -f grafana
```

**访问监控界面：**

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)
- **D-Harvest Health**: http://localhost:8080/health

### 生产环境（Kubernetes）

**部署监控资源：**

```bash
# 部署 Prometheus Operator（如果未安装）
kubectl apply -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/main/bundle.yaml

# 部署 D-Harvest 监控配置
kubectl apply -f organs/D_Harvest/deployments/kubernetes/

# 验证部署
kubectl get pods -n sharedbrain
kubectl get svc -n sharedbrain
```

**访问监控：**

```bash
# 端口转发到本地
kubectl port-forward -n sharedbrain svc/prometheus-operated 9090:9090
kubectl port-forward -n sharedbrain svc/grafana 3000:3000
```

---

## 📈 关键指标

### 性能指标

| 指标名称 | 类型 | 描述 | 期望值 |
|---------|------|------|--------|
| `dharvest_harvest_total` | Counter | 总收割次数 | 持续增长 |
| `dharvest_harvest_errors_total` | Counter | 总错误次数 | 接近0 |
| `dharvest_harvest_duration_seconds` | Histogram | 收割耗时分布 | P95 < 30s |
| `dharvest_queue_length` | Gauge | 待处理队列长度 | < 1000 |

### 质量指标

| 指标名称 | 类型 | 描述 | 期望值 |
|---------|------|------|--------|
| `dharvest_quality_gate_total` | Counter | 质量检查总数 | 持续增长 |
| `dharvest_quality_gate_passed_total` | Counter | 质量检查通过数 | > 90% |
| `dharvest_quality_gate_rejected_total` | Counter | 质量检查拒绝数 | < 10% |

### 存储指标

| 指标名称 | 类型 | 描述 | 期望值 |
|---------|------|------|--------|
| `dharvest_storage_size_bytes` | Gauge | 存储空间使用 | < 90% 容量 |
| `dharvest_storage_items_total` | Gauge | 存储条目总数 | 持续增长 |

---

## 🚨 告警规则

### P0 - 严重告警（Critical）

**DHarvestCriticalFailure**
- **条件**: 失败率 > 10% 持续 2 分钟
- **影响**: 系统可能无法正常收割知识
- **响应**: 立即检查日志，重启服务

**DHarvestServiceDown**
- **条件**: 服务不可用 > 2 分钟
- **影响**: 所有收割任务停止
- **响应**: 检查 Pod 状态，重启 Deployment

### P1 - 警告告警（Warning）

**DHarvestHighFailureRate**
- **条件**: 失败率 > 5% 持续 5 分钟
- **影响**: 部分数据源可能出现问题
- **响应**: 检查数据源状态和网络连接

**DHarvestHighLatency**
- **条件**: P95 延迟 > 30s 持续 10 分钟
- **影响**: 用户体验下降
- **响应**: 检查资源使用情况，优化性能

**DHarvestQueueBacklog**
- **条件**: 队列积压 > 1000 持续 15 分钟
- **影响**: 处理速度跟不上需求
- **响应**: 考虑扩容或优化调度策略

### P2 - 提示告警（Info）

**DHarvestQualityGateRejection**
- **条件**: 质量拒绝率 > 10% 持续 10 分钟
- **影响**: 数据质量可能下降
- **响应**: 调整质量门控阈值

**DHarvestStorageSpaceLow**
- **条件**: 存储使用率 > 90% 持续 5 分钟
- **影响**: 可能无法写入新数据
- **响应**: 清理旧数据或扩容

---

## 🔍 故障排查

### 常见问题

#### 1. 收割失败率突然上升

**症状**: `dharvest_harvest_errors_total` 快速增长

**排查步骤**:
```bash
# 查看最近的错误日志
kubectl logs -n sharedbrain -l app=sharedbrain --tail=100

# 检查数据源健康状态
curl http://localhost:8080/metrics | grep dharvest_source_health

# 查看特定数据源错误
kubectl logs -n sharedbrain sharedbrain-dharvest-xxx | grep "ERROR.*api.github.com"
```

**常见原因**:
- 数据源 API 限流
- 网络连接问题
- 认证凭据过期
- 数据源结构变化

#### 2. 延迟持续升高

**症状**: `dharvest_harvest_duration_seconds` P95 > 30s

**排查步骤**:
```bash
# 检查资源使用
kubectl top pods -n sharedbrain

# 查看数据库查询性能
# (如果有慢查询日志)

# 检查网络延迟
kubectl exec -it sharedbrain-dharvest-xxx -- ping api.example.com
```

**常见原因**:
- 资源不足（CPU/内存）
- 数据库查询慢
- 外部API响应慢
- 锁竞争

#### 3. 存储空间不足

**症状**: `dharvest_storage_size_bytes` 接近容量上限

**解决方案**:
```bash
# 清理旧数据
kubectl exec -it sharedbrain-dharvest-xxx -- python -c "
from organs.D_Harvest.storage.knowledge_store import KnowledgeStore
store = KnowledgeStore('/app/data/harvest.db')
store.cleanup(days_old=90)
"

# 扩容 PVC
kubectl patch pvc dharvest-data-pvc -n sharedbrain -p '{"spec":{"resources":{"requests":{"storage":"20Gi"}}}}'
```

---

## 📝 自定义监控

### 添加新指标

**1. 在代码中定义指标：**

```python
from prometheus_client import Counter, Histogram, Gauge

# 定义指标
harvest_counter = Counter(
    'dharvest_harvest_total',
    'Total harvest operations',
    ['source', 'status']
)

harvest_duration = Histogram(
    'dharvest_harvest_duration_seconds',
    'Harvest operation duration',
    ['source'],
    buckets=[1, 5, 10, 30, 60, 300]
)

# 使用指标
def harvest(source: str):
    with harvest_duration.labels(source=source).time():
        try:
            # 执行收割逻辑
            harvest_counter.labels(source=source, status='success').inc()
        except Exception as e:
            harvest_counter.labels(source=source, status='error').inc()
            raise
```

**2. 暴露 /metrics 端点：**

```python
from prometheus_client import start_http_server

# 在应用启动时
start_http_server(8080)  # 暴露 /metrics
```

**3. 添加告警规则：**

在 `monitoring/alerts.yml` 中添加：

```yaml
- alert: DHarvestCustomAlert
  expr: your_metric > threshold
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "自定义告警"
    description: "详细描述"
```

---

## 🛠️ 维护操作

### 更新监控配置

```bash
# 更新 Prometheus 配置
kubectl create configmap prometheus-config \
  --from-file=organs/D_Harvest/monitoring/prometheus.yml \
  --dry-run=client -o yaml | kubectl apply -f -

# 重启 Prometheus
kubectl rollout restart deployment prometheus -n sharedbrain
```

### 备份监控数据

```bash
# 备份 Prometheus 数据
kubectl exec -n sharedbrain prometheus-0 -- tar czf /tmp/prom-backup.tar.gz /prometheus
kubectl cp sharedbrain/prometheus-0:/tmp/prom-backup.tar.gz ./prom-backup.tar.gz
```

### 导出 Grafana 仪表板

```bash
# 通过 UI 导出
# 1. 打开仪表板
# 2. 点击 Share → Export
# 3. 保存为 JSON 文件

# 或通过 API 导出
curl -u admin:admin http://localhost:3000/api/dashboards/uid/abc123 > dashboard.json
```

---

## 📚 相关文档

- [Prometheus 查询语言](https://prometheus.io/docs/prometheus/latest/querying/basics/)
- [Grafana 仪表板指南](https://grafana.com/docs/grafana/latest/dashboards/)
- [Kubernetes 监控最佳实践](https://kubernetes.io/docs/tasks/debug/debug-application/)

---

**最后更新**: 2026-03-18
**文档版本**: v1.0
