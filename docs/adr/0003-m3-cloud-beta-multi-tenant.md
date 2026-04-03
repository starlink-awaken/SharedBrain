# ADR-0003: M3 Cloud Beta - Multi-Tenant Architecture

**状态:** Accepted  
**日期:** 2026-04-01  
**作者:** @Prime, @Architect

## 背景

B-OS从单机部署演进为云服务(B-OS Cloud)，需要支持：
- 多租户隔离（Free/Pro/Enterprise套餐）
- 按使用量计费
- K8s部署和自动扩缩容

## 决策

### 1. 租户模型

```
Tenant
├── tenant_id (唯一标识)
├── tier (free/pro/enterprise)
├── quota (ResourceQuota)
└── namespace (K8s隔离)
```

### 2. 隔离策略

| 层级 | 策略 | 实现 |
|------|------|------|
| 计算 | 容器隔离 | K8s namespace per tenant |
| 存储 | Schema隔离 | SQLite per tenant / PostgreSQL schema |
| 网络 | 路由隔离 | API Gateway + JWT |
| 计费 | 事件驱动 | UsageTracker异步记录 |

### 3. 定价模型

| 套餐 | 月费 | 计算小时 | 存储 | API |
|------|------|----------|------|-----|
| Free | $0 | 10 | 1GB | 1,000 |
| Pro | $49 | 100 | 10GB | 10,000 |
| Enterprise | $499 | 1,000 | 100GB | 100,000 |

## 影响

### 正面影响

- ✅ 商业模式验证（SaaS）
- ✅ 资源利用率提升（多租户共享）
- ✅ 自动扩缩容降低成本

### 负面影响

- ⚠️ 冷启动延迟（容器启动时间）
- ⚠️  noisy neighbor 问题需监控
- ⚠️ 数据合规复杂性（GDPR/等保）

## 实施

- [x] D_Cloud organ创建
- [x] Tenant/ResourceQuota模型
- [x] API Gateway (JWT + Rate Limiting)
- [x] UsageTracker计费追踪
- [x] Helm Chart K8s部署
- [x] Terraform EKS基础设施

## 参考

- [Cloud Deployment Guide](../../deployment/helm/bos-cloud/README.md)
- [Billing System](../../organs/D_Cloud/organs/billing/)
- [Pricing Configuration](../../organs/D_Cloud/organs/billing/pricing.py)
