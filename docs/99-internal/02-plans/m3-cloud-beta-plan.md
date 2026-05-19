---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# M3 B-OS Cloud Beta 执行计划

## 目标

构建 B-OS Cloud Beta 版本，支持多租户、云端部署和基础计费功能。

## 关键成果

1. **多租户架构** - 租户隔离、资源配额
2. **API 网关** - 统一入口、认证授权、限流
3. **云端部署** - K8s Helm Chart、Terraform
4. **计费系统** - 使用量追踪、账单生成
5. **安全隔离** - 命名空间隔离、网络策略
6. **监控告警** - 云端监控集成

---

## Phase 1: 多租户架构 (Day 1-2)

### 1.1 租户模型设计
```python
# organs/D_Cloud/organs/tenant/models.py
@dataclass
class Tenant:
    tenant_id: str
    name: str
    tier: str  # free, pro, enterprise
    quota: ResourceQuota
    created_at: datetime
    
@dataclass  
class ResourceQuota:
    max_workers: int
    max_requests_per_min: int
    max_storage_gb: float
    max_compute_hours: int
```

### 1.2 租户隔离实现
- 数据库级别隔离 (schema per tenant)
- 资源配额强制执行
- 命名空间隔离

---

## Phase 2: API 网关 (Day 3-4)

### 2.1 网关核心功能
- 统一 API 入口
- JWT 认证
- 请求限流
- 路由分发
- 请求/响应转换

### 2.2 配置文件
```yaml
# docs/deployment/cloud/api-gateway.yaml
gateway:
  port: 443
  tls: true
  auth:
    type: jwt
    issuer: https://auth.sharedbrain.cloud
  routes:
    - path: /api/v1/execution
      service: D_Execution
      rate_limit: 100/min
    - path: /api/v1/memory
      service: D_Memory
      rate_limit: 1000/min
```

---

## Phase 3: 云端部署 (Day 5-6)

### 3.1 Helm Chart
```
docs/deployment/helm/bos-cloud/
├── Chart.yaml
├── values.yaml
├── values-production.yaml
├── templates/
│   ├── _helpers.tpl
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── ingress.yaml
│   ├── hpa.yaml
│   ├── pdb.yaml
│   └── tenant-namespace.yaml
```

### 3.2 Terraform 基础设施
```
docs/deployment/terraform/
├── modules/
│   ├── vpc/
│   ├── eks/
│   ├── rds/
│   └── redis/
├── environments/
│   ├── staging/
│   └── production/
```

---

## Phase 4: 计费系统 (Day 7)

### 4.1 使用量追踪
```python
# organs/D_Cloud/organs/billing/usage_tracker.py
class UsageTracker:
    def track_compute_time(self, tenant_id: str, duration_ms: int)
    def track_storage(self, tenant_id: str, bytes_used: int)
    def track_api_calls(self, tenant_id: str, endpoint: str, count: int)
```

### 4.2 账单生成
- 月度账单自动生成
- 分级定价模型
- 使用报告 API

---

## 验收标准

- [ ] 多租户隔离测试通过
- [ ] API 网关限流生效
- [ ] Helm Chart 部署成功
- [ ] 计费数据准确
- [ ] 监控数据完整

