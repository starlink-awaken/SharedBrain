---
Type: DomainNavigator
Layer: L1
Domain: docs/plans
Status: ACTIVE
Updated: 2026-04-02
Authority: docs/plans/AGENTS.md
Keywords: [plans, roadmap, strategy, execution]
Summary: Planning document index for roadmap notes, strategic discussions, and historical plan snapshots.
---

# 🗺️ docs/plans/ — Plan Library

## 🗺️ 位置与职责

> `docs/plans/` 收纳一次性的计划、路线图、战略讨论和阶段性完成报告。
> 其中部分文件是历史快照或愿景文档，不能直接替代当前代码与验证结果。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 计划目录入口 | 需要总览计划文件时 |
| `m1-m2-execution-plan.md` | M1/M2 执行计划快照 | 需要了解 2026-04-01 的架构治理设想时 |
| `product-strategy-v11.md` | 产品战略研讨文档 | 需要查看中长期愿景与路线图时 |
| `week2-completion-report.md` | Week 2 完成报告 | 需要核对阶段性交付物时 |
| `2026-05-16-next-phase-growth-governance-roadmap.md` | 当前下一阶段增长治理路线图 | 需要查看 30/90 天增长治理与产品化计划时 |

## ✍️ 操作规范

- 这里放短生命周期计划、策略讨论和阶段性完成报告，不放长期活跃实施面
- 已迁移的计划草案不在本目录重复维护
- 如果计划进入实施阶段，应迁移到 `docs/25-implementation/`
- 如果计划完成并沉淀为记录，应迁移到 `docs/90-internal/`
- 仍保留在本目录的历史计划，应在文件顶部明确说明其当前性，避免与实时实现状态混淆

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 实施层：`docs/25-implementation/`
- 内部归档：`docs/90-internal/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/plans/README.md
```

## 📚 文档位置

- [m1-m2-execution-plan.md](m1-m2-execution-plan.md) — 历史执行计划快照（部分内容已过时）
- [product-strategy-v11.md](product-strategy-v11.md) — 战略讨论/愿景文档（不等同于当前交付状态）
- [week2-completion-report.md](week2-completion-report.md) — 阶段性完成报告（核心交付物已落地）
- [2026-05-16-next-phase-growth-governance-roadmap.md](2026-05-16-next-phase-growth-governance-roadmap.md) — 当前下一阶段增长治理路线图
- 迁移后的活跃实施计划请见 `docs/25-implementation/`
- 已完成且仅供记录的计划/报告应逐步迁移到 `docs/90-internal/` 或归档目录

## 🔄 如何更新本文件

- 新增计划文件时更新路由表
- 计划迁移到实施或归档时先移出本目录，再更新目录指引
- 每次修改后更新 `Updated:` 字段
