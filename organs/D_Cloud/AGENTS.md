---
Type: ModuleNavigator
Layer: L3
Domain: organs
Module: D-Cloud
Status: ACTIVE
Updated: 2026-04-30
---

<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-04-27 | Updated: 2026-04-27 -->

# D-Cloud

## Purpose
多租户云基础设施管理 - 负责计费、用量追踪、资源配额管理与租户生命周期。网关层实现 JWT 认证、速率限制和租户感知中间件，确保每个租户的数据与资源完全隔离。

## Key Files

| File | Description |
|------|-------------|
| `__init__.py` | 模块入口 |
| `organs/cloud_gateway.py` | API 网关，租户中间件与 JWT 鉴权 |
| `organs/billing_engine.py` | 订阅计费引擎，Stripe 集成 |
| `organs/usage_tracker.py` | 租户级用量指标采集与聚合 |
| `organs/quota_manager.py` | 资源配额强制执行 |
| `organs/tenant_manager.py` | 多租户生命周期管理 |

## Subdirectories

| Directory | Purpose |
|-----------|---------|
| `organs/` | 核心组件实现 |

## For AI Agents

### Working In This Directory
- 修改网关配置前先理解多租户隔离要求
- 计费操作必须幂等，支持重试与对账
- 配额超限时拒绝请求并发出 EventBus 告警事件
- 敏感凭据（Stripe API Key 等）通过 `bos://D-Immunity` 安全存储

### Testing Requirements
- 新增组件必须包含单元测试
- 跨租户隔离必须通过集成测试验证

### Common Patterns
- 订阅生命周期：Free / Pro / Enterprise 三级方案
- 所有外部请求必须经过 CloudGateway 的租户中间件
- 租户间数据严格隔离，禁止跨租户直接访问
- BOS-URI 接口：`bos://D-Cloud/{resource}/{action}`

## BOS-URI Interface

```
bos://D-Cloud/tenant/create          — 创建租户
bos://D-Cloud/tenant/provision       — 预配资源
bos://D-Cloud/billing/subscribe      — 订阅管理
bos://D-Cloud/billing/usage          — 用量查询
bos://D-Cloud/quota/check            — 配额检查
bos://D-Cloud/quota/enforce          — 配额强制执行
```

## Dependencies

### Internal
- `D-Gateway` - 外部流量入口
- `D-Monitoring` - 用量指标
- `D-Immunity` - 凭据与安全
- `Z-Microkernel` - 路由与事件总线

### External
- Stripe - 订阅计费

## Architecture Constraints

- 所有外部请求必须经过 CloudGateway 的租户中间件
- 租户间数据严格隔离，禁止跨租户直接访问
- 计费操作必须幂等，支持重试与对账
- 配额超限时拒绝请求并发出 EventBus 告警事件
- 敏感凭据（Stripe API Key 等）通过 `bos://D-Immunity` 安全存储

<!-- MANUAL: 云基础设施相关的手动注释 -->

## 🔄 如何更新本文件

模块文件、接口或路由变化时同步本导航并更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate <path>/AGENTS.md`

## 🗺️ 位置与职责

本模块的位置与职责，详见父级 `AGENTS.md` 与本目录代码注释。

## 📁 路由表

请参阅本文件上方的目录说明 / Key Files 表，与 `__init__.py` 暴露的对外接口。

## ✍️ 操作规范

- 修改前先读本目录 `AGENTS.md` 与父级 `organs/AGENTS.md`
- 新 `.py` 文件必须带 YAML frontmatter
- 跨域能力优先走 `bos://`，禁止反向 import

## 🔗 依赖关系

依赖 `nucleus/Z-Microkernel` 与同域内部接口；详见各 `.py` 文件 import。

## ✅ 验证与测试

提交前运行：
```bash
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check .
python3 organs/D-Logos/organs/context_compiler.py --validate <this AGENTS.md>
```

## 📚 文档位置

- 模块代码：本目录
- 父级导航：`organs/AGENTS.md`
- 根导航：`AGENTS.md`、`SOUL.md`
