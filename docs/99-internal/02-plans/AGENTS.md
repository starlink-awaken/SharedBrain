---
Type: DomainNavigator
Layer: L1
Domain: docs/plans
Status: ACTIVE
Updated: 2026-04-27
Authority: 3
Keywords: [plans, roadmap, strategy, execution]
---

# 🗺️ docs/plans/ — Plan Library

## 🗺️ 位置与职责

> `docs/plans/` 收纳短生命周期计划、路线图、战略讨论和阶段性完成报告，作为实施与治理之间的过渡层。
> 目录中的部分文件是历史快照或愿景草案，使用前需要先判断其是否仍与当前 `HEAD` 一致。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 计划目录入口 | 需要总览计划文件时 |
| `m1-m2-execution-plan.md` | M1/M2 执行计划快照 | 回看架构治理计划初稿时 |
| `product-strategy-v11.md` | 战略研讨与演进路线图 | 讨论中长期方向时 |
| `week2-completion-report.md` | Week 2 阶段完成报告 | 核对第二周交付物时 |
| `digital-twin-evolution-roadmap.md` | 已完成路线图记录 | 查验已落地里程碑时 |
| `2026-04-27-module-maturity-uplift-plan.md` | 当前模块成熟度提升路线图 | 规划文档迭代、风险修复和各 D-domain 成熟度提升时 |
| `2026-05-16-next-phase-growth-governance-roadmap.md` | 当前下一阶段增长治理路线图 | 规划 observability / continuity / ecosystem / docs convergence / scenario proof 时 |

## ✍️ 操作规范

- 这里放短生命周期计划、策略讨论和阶段性总结，不放长期活跃实施面
- 已迁移的计划草案不在本目录重复维护
- 如果计划进入实施阶段，应迁移到 `docs/25-implementation/`
- 如果计划完成并沉淀为记录，应迁移到 `docs/90-internal/`
- 保留在本目录的历史计划或完成报告，必须在文件顶部明确说明其 `historical / aspirational / current` 属性
- 含未勾选 checklist 的计划文档，不应在未核对仓库现状前被当作当前 source of truth

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 实施层：`docs/25-implementation/`
- 内部归档：`docs/90-internal/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/plans/AGENTS.md
```

## 📚 文档位置

- [README.md](README.md) — 计划目录入口
- [m1-m2-execution-plan.md](m1-m2-execution-plan.md) — M1/M2 执行计划快照
- [product-strategy-v11.md](product-strategy-v11.md) — 产品战略研讨文档
- [week2-completion-report.md](week2-completion-report.md) — Week 2 完成报告
- [2026-04-27-module-maturity-uplift-plan.md](2026-04-27-module-maturity-uplift-plan.md) — 当前模块成熟度提升路线图
- [2026-05-16-next-phase-growth-governance-roadmap.md](2026-05-16-next-phase-growth-governance-roadmap.md) — 当前下一阶段增长治理路线图
- 其他计划/路线图文件保留为历史上下文；进入实施或归档后请迁移到对应目录

## 🔄 如何更新本文件

- 新增计划文件时更新路由表
- 计划迁移到实施或归档时更新目录指引
- 每次修改后更新 `Updated:` 字段
