---
Type: DomainNavigator
Status: ACTIVE
Layer: L1
Domain: docs/operations
Updated: 2026-05-16
Authority: docs/AGENTS.md
---
# ⚙️ 运维文档

面向运维人员和 SRE 的部署、监控和故障排查文档。

---

## Canonical operator entrypoint surfaces

| Surface | Command | Role | Notes on ambiguity |
|---|---|---|---|
| Health check | `bos health` | Liveness and component readiness | **Primary** first-check surface; answers "is the daemon alive?" |
| Status | `bos status` | High-level system status summary | **Primary** operator summary; not a truth source |
| Live pulse | `bos pulse --follow` | Live event stream | **Primary** canonical observability stream (Truth / Canonical) |
| Monitor | `bos monitor` | Compatibility alias for pulse | **Compatibility** alias only; not a separate truth source |
| Dashboard | `bos dashboard` | Full-screen interactive control center | Projection of live state; use for interactive ops context |
| Runbook | `docs/03-operations/runbook.md` | Incident and recovery procedures | Canonical operator truth for continuity and incident response |

**Primary**: use as first choice for operator workflows.  
**Compatibility**: available but routes to primary surface; not independently authoritative.

Quick operator paths:
- **Quick health check**: `bos health` → `bos status`
- **Live pulse monitoring**: `bos pulse --follow`
- **Incident / recovery**: see [runbook.md](runbook.md) Failure modes section

## 🗺️ 位置与职责

本页是 SharedBrain 的运维入口，负责把 operator/SRE 路由到部署、runbook、监控、联邦产品化和故障处理等当前有效操作文档。

## Operator Observability Entrypoint Matrix

Use this matrix to choose the right surface for your operator need.

| Surface | Primary purpose | Operator question it answers |
|---|---|---|
| `bos health` / `bos health --verbose` | readiness / probe view | "Is the CLI/runtime reachable and basically healthy?" |
| `bos status` | snapshot / summary view | "What is the current overall state right now?" |
| `bos daemon status` | daemon lifecycle view | "Is the daemon process up and responding?" |
| `bos pulse --follow` | **primary** live observability stream | "What is happening right now over time?" |
| `bos monitor` | compatibility alias for `bos pulse --follow` | "How do older habits/scripts keep working while `pulse` stays primary?" |
| `bos dashboard` | richer TUI projection | "When do I want a full-screen control center instead of a stream?" |
| `runbook.md` | operator procedure | "What exact recovery path should I follow?" |
| continuity contract JSON | machine truth | "What step/evidence vocabulary is canonical?" |

> **Key distinction**: `pulse` is the primary live stream. `monitor` is a compatibility alias only — prefer `pulse` for new workflows.
> `dashboard` and `pulse` are observability **projections**. The continuity contract JSON (`docs/04-releases/_truth/continuity-observability-contract.json`) is the machine-readable truth source. The runbook is the procedural operator source.

## Quick Operator Navigation

| I need to… | Start here |
|---|---|
| Quick health check | `bos health` → [health-check.md](health-check.md) |
| State snapshot | `bos status` → [monitoring.md](monitoring.md) |
| Live pulse stream | `bos pulse --follow` → [monitoring.md](monitoring.md) |
| Incident recovery | [runbook.md](runbook.md) |
| Continuity drill / recovery proof | [runbook.md](runbook.md) → `docs/04-releases/_truth/continuity-observability-contract.json` |



## Ecosystem productization docs

> **Runtime core default path**: `CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`  
> Plugin, MCP, and federation are ecosystem growth surfaces — not runtime core. Use the canonical ecosystem packet below for default route, fail-close decisions, and rollback paths.

| Doc | Who uses it | Answers |
|---|---|---|
| [ecosystem-productization-profile.md](ecosystem-productization-profile.md) | Builder, operator, governance | What is the default route? What are the minimum supported journeys? |
| [ecosystem-rollback-runbook.md](ecosystem-rollback-runbook.md) | Operator, on-call | When do we fail closed? Where is the rollback path? |
| [ecosystem-governance-readiness.md](ecosystem-governance-readiness.md) | Governance owner | Who approves promotion? What evidence is required? |

## Route class

- **Truth / Canonical**: this page, `runbook.md`, `monitoring.md`, and linked active operations docs.
- **Process / In Flight**: `docs/25-implementation/`, `docs/99-internal/`, working rollout notes.
- **History / Compatibility**: `docs/40-operations/`, `docs/archive/`.

## Canonical Source Map

| Topic | Canonical route | Supporting route | Historical / process route |
|---|---|---|---|
| Product | [../01-users/README.md](../01-users/README.md) | [../../QUICKSTART.md](../../QUICKSTART.md) | `docs/99-internal/`, `docs/archive/` |
| Architecture | [../20-architecture/README.md](../20-architecture/README.md) | [../../ARCHITECTURE.md](../../ARCHITECTURE.md) | `docs/archive/`, `docs/99-internal/` |
| Operations | this page + [runbook.md](runbook.md) | [monitoring.md](monitoring.md) | `docs/40-operations/`, `docs/archive/` |
| FAQ | [../01-users/04-faq/faq.md](../01-users/04-faq/faq.md) | [troubleshooting.md](troubleshooting.md) | `docs/archive/`, `docs/beta/` |
| Governance / truth | [../04-releases/README.md](../04-releases/README.md) | [ops-governance-workflow.md](ops-governance-workflow.md) | `docs/25-implementation/`, `docs/99-internal/` |

## Role entry

- **Operator**: this page -> [运维手册](runbook.md) -> [监控看板](monitoring.md)  
  Evidence: `analysis/wave5_evidence/S16_governance_observability_bridge.log`
  Proof status: available
- **Governance owner**: [../04-releases/README.md](../04-releases/README.md) -> `docs/04-releases/_truth/continuity-observability-contract.json`  
  Evidence: `analysis/wave5_evidence/S04_governance_flow.log`, `analysis/wave5_evidence/S18_e2e_fullchain.log`
  Proof status: available

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| [deployment.md](deployment.md) | 部署入口 | 首次部署或环境重建 |
| [runbook.md](runbook.md) | 运维主手册 | 值班、恢复、连续性验证 |
| [monitoring.md](monitoring.md) | 观测与看板 | 需要看 live health / pulse 时 |
| [ops-governance-workflow.md](ops-governance-workflow.md) | 运维治理闭环 | 需要 incident 到治理闭环时 |
| [troubleshooting.md](troubleshooting.md) | 故障排查 | 遇到已知问题时 |

## 📚 文档导航

### 🚀 部署
生产环境部署指南：

| 文档 | 描述 | 场景 |
|------|------|------|
| [部署指南](deployment.md) | 生产环境部署 | 首次部署 |
| [Bootstrap 使用](bootstrap.md) | 系统启动 | 启动流程 |
| [健康检查](health-check.md) | 健康检查配置 | 监控设置 |

### 📊 运维手册
日常运维操作：

| 文档 | 描述 |
|------|------|
| [运维手册](runbook.md) | 日常运维操作 |
| [治理工作流](ops-governance-workflow.md) | 值班治理闭环与产物 |
| [联邦产品化分层](federation-productization-profile.md) | 单节点/可信集群/WAN 联邦分层与 SLO 期望 |
| [生态产品化边界](ecosystem-productization-profile.md) | 运行时主链 vs 生态增长面，最小支持旅程 |
| [生态 Rollback 手册](ecosystem-rollback-runbook.md) | 失败关闭决策、回滚执行、回滚后验证 |
| [生态治理就绪](ecosystem-governance-readiness.md) | 升级审批、生产关键放行、证据门控 |
| [租户 + 经济包运行手册](tenant-economy-package.md) | 租户生命周期、配额与 EU 账本操作 |
| [监控看板](monitoring.md) | 监控配置 |

### 🔧 故障排查
问题解决指南：

| 文档 | 描述 |
|------|------|
| [故障排查](troubleshooting.md) | 常见问题解决 |

---

## 🎯 快速问题定位

| 我想... | 查看 |
|--------|------|
| 部署系统 | [部署指南](deployment.md) |
| 启动服务 | [Bootstrap 使用](bootstrap.md) |
| 配置监控 | [监控看板](monitoring.md) |
| 排查问题 | [故障排查](troubleshooting.md) |
| 日常运维 | [运维手册](runbook.md) |
| 执行治理闭环 | [治理工作流](ops-governance-workflow.md) |
| 选择联邦产品化层级 | [联邦产品化分层](federation-productization-profile.md) |
| 了解生态扩展边界 | [生态产品化边界](ecosystem-productization-profile.md) |
| 执行生态回滚 | [生态 Rollback 手册](ecosystem-rollback-runbook.md) |
| 审批生态促进 | [生态治理就绪](ecosystem-governance-readiness.md) |
| 管理租户与经济包 | [租户 + 经济包运行手册](tenant-economy-package.md) |

## ✍️ 操作规范

- `runbook.md` 是当前运维主手册，兼容页不复制可执行命令链。
- continuity / observability / federation 等增长带描述必须回指真值工件或 canonical docs。
- 本页只负责 operator 路由，不替代具体 runbook。

## 🔗 依赖关系

- 上级入口：`docs/README.md`
- 治理真值：`../04-releases/README.md`
- 兼容入口：`../40-operations/README.md`
- 架构背景：`../20-architecture/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/README.md
python3 -m pytest tests/unit/test_public_docs_quality.py tests/unit/test_docs_role_entry_routing.py -q --tb=no
```

## 📚 文档位置

- deployment：`docs/03-operations/deployment.md`
- runbook：`docs/03-operations/runbook.md`
- monitoring：`docs/03-operations/monitoring.md`
- governance workflow：`docs/03-operations/ops-governance-workflow.md`
- troubleshooting：`docs/03-operations/troubleshooting.md`

## 🔄 如何更新本文件

- 变更 operator 默认路径时更新 role entry 与 source map。
- 新增 operations 主入口时更新路由表并检查 compatibility 页。
- 修改后运行结构校验和公共文档质量测试。

---

*返回 [文档中心](/docs/README.md)*
