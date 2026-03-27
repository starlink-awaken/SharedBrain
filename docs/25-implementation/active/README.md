---
Type: DomainNavigator
Layer: L1
Domain: docs/implementation/active
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/25-implementation/AGENTS.md
Keywords: [implementation, active, execution, project, plan]
Summary: Active implementation navigator for ongoing projects and execution artifacts.
---

# 🛠️ docs/25-implementation/active/ — Active Implementation

## 🗺️ 位置与职责

> `docs/25-implementation/active/` 存放当前正在推进的实施项目、执行计划与状态入口。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 活跃实施总入口 | 首次进入 active 目录 |
| `20260302-role-worker-decoupling/` | 角色-Worker 解耦 | 查看 RWD 项目 |
| `20260303-role-worker-enhancement/` | Role-Worker 协作增强 | 查看协作增强项目 |
| `20260303-holo-swarm-evolution/` | Holo-Swarm 演进 | 查看 swarm 演进 |
| `20260311-stability-governance-program/` | 稳定性治理专项 | 持续治理修复 |
| `20260325-hive-sovereignty-program/` | Hive Sovereignty Program | 蜂巢主权计划 |
| `20260327-hive-next-phase-plan.md` | Hive 下一阶段实施拆解 | 下一阶段蓝图/战略/战术/执行 |
| `20260303-core-evolution/` | 核心演进 | 核心方案与迁移计划 |
| 根级计划文件 | 直接执行入口 | 需要快速定位任务时 |

## ✍️ 操作规范

- 当前进行中的项目保留在本目录，已完成项目移至内部归档
- 项目 README 只做导航，不承载长篇正文叙述
- 新项目目录建立时先补本页再补项目内 README

## 🔗 依赖关系

- 上级导航：`docs/25-implementation/README.md`
- 设计依据：`docs/20-architecture/README.md`
- 历史归档：`docs/90-internal/archive/implementation/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/active/README.md
```

## 📚 文档位置

- [20260302-role-worker-decoupling/README.md](20260302-role-worker-decoupling/README.md)
- [20260303-role-worker-enhancement/README.md](20260303-role-worker-enhancement/README.md)
- [20260303-holo-swarm-evolution/README.md](20260303-holo-swarm-evolution/README.md)
- [20260311-stability-governance-program/README.md](20260311-stability-governance-program/README.md)
- [20260325-hive-sovereignty-program/README.md](20260325-hive-sovereignty-program/README.md)
- [20260327-hive-next-phase-plan.md](20260327-hive-next-phase-plan.md)

## 🔄 如何更新本文件

- 新增活跃项目时更新路由表
- 项目完成后移入归档并同步主导航
- 每次修改后更新 `Updated:` 字段
