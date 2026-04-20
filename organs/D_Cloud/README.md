---
Type: Organ Documentation
Status: Active
Version: 1.0.0
Owner: '@Prime'
Layer: D-Cloud
Constraint: Must enforce per-tenant isolation at gateway layer
Summary: '云基础设施器官 - 负责多租户云服务、计费、配额与资源管理'
Tags:
- cloud
- multi-tenant
- billing
Authority: organs/D-Cloud/AGENTS.md
---

# D-Cloud - 云基础设施域

**版本**: 1.0.0
**状态**: Active
**作者**: @Copilot
**日期**: 2026-04-20

---

## 概述

D-Cloud 提供多租户云基础设施管理能力，涵盖计费、用量追踪与资源配额管理。
网关层实现 JWT 认证、速率限制和租户感知中间件，确保每个租户的数据与资源完全隔离。

订阅生命周期支持 Free / Pro / Enterprise 三级方案，通过 Stripe 集成实现自动化计费。
每个租户拥有独立的资源配额，由 QuotaManager 实时强制执行，超限请求将被拒绝并记录告警。

## 核心组件

| 组件 | 路径 | 说明 |
|------|------|------|
| CloudGateway | `organs/cloud_gateway.py` | API 网关，租户中间件与 JWT 鉴权 |
| BillingEngine | `organs/billing_engine.py` | 订阅计费引擎，Stripe 集成 |
| UsageTracker | `organs/usage_tracker.py` | 租户级用量指标采集与聚合 |
| QuotaManager | `organs/quota_manager.py` | 资源配额强制执行 |
| TenantManager | `organs/tenant_manager.py` | 多租户生命周期管理 |

## BOS-URI 接口

```
bos://D-Cloud/tenant/create          — 创建租户
bos://D-Cloud/tenant/provision       — 预配资源
bos://D-Cloud/billing/subscribe      — 订阅管理
bos://D-Cloud/billing/usage          — 用量查询
bos://D-Cloud/quota/check            — 配额检查
bos://D-Cloud/quota/enforce          — 配额强制执行
```

## 架构约束

- 所有外部请求必须经过 CloudGateway 的租户中间件
- 租户间数据严格隔离，禁止跨租户直接访问
- 计费操作必须幂等，支持重试与对账
- 配额超限时拒绝请求并发出 EventBus 告警事件
- 敏感凭据（Stripe API Key 等）通过 `bos://D-Immunity` 安全存储

## 依赖关系

- **被依赖**: D-Gateway（外部流量入口）、D-Monitoring（用量指标）
- **依赖于**: D-Immunity（凭据与安全）、Z-Microkernel（路由与事件总线）
