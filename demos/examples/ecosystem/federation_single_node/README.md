---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-16'
Authority: demos/examples/AGENTS.md
Layer: L3
Domain: demos/examples/ecosystem
Summary: Minimal federation starter asset for the single-node baseline path.
---

# Federation Single-Node Starter

## 🗺️ 位置与职责

本目录提供 federation 的 single-node-first starter 资产。它只覆盖 `single-node-baseline` 的最小成功路径，并明确 promotion boundary。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `README.md` | 人类可读 starter 指引 | 需要理解 single-node-first 边界时 |
| `single_node_checklist.yaml` | 最小机读 starter packet | 需要查看 smoke/readiness/proof 字段时 |

## Minimal modification points

- cluster / namespace 目标
- owner / on-call 标识
- proof artifact 路径

## Smoke validation

```bash
bos health
bos pulse --follow --metrics --slo
kubectl get pods -n sharedbrain
```

## Promotion boundary

不要从这个 starter 直接推广到更高 tier。继续到 `trusted-cluster` 前，必须先完成治理审批、proof artifact 检查和 rollback rehearsal。

## ✍️ 操作规范

- 本 starter 只服务 `single-node-baseline`
- 更高 tier 仍由 `docs/03-operations/federation-productization-profile.md` 管理

## 🔗 依赖关系

- 入口文档：`docs/03-operations/federation-productization-profile.md`
- 回滚路径：`docs/03-operations/ecosystem-rollback-runbook.md`
- Readiness / proof：`docs/03-operations/ecosystem-governance-readiness.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate demos/examples/ecosystem/federation_single_node/README.md
```

## 📚 文档位置

- 入口文档：`docs/03-operations/federation-productization-profile.md`
- 统一入口：`docs/01-users/03-guides/role-ecosystem-packaging.md`

## 🔄 如何更新本文件

- 如果 single-node smoke 命令变化，同步更新 checklist 和入口文档
- 如果 promotion boundary 变化，只更新边界描述，不把更高 tier 合并进本 starter
