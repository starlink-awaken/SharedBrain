---
Type: DomainNavigator
Layer: L1
Domain: docs/implementation
Status: ACTIVE
Updated: 2026-03-27
Authority: docs/AGENTS.md
Keywords: [implementation, development, milestones, templates, execution]
Summary: Implementation section index for active work, milestones, templates, and execution notes.
---

# 🛠️ docs/25-implementation/ — Implementation & Development

## 🗺️ 位置与职责

> `docs/25-implementation/` 是实施层入口，承载当前活跃项目、阶段执行计划、可复用模板，以及少量面向实施过程的汇总文档。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 实施层入口 | 需要总览实施目录时 |
| `active/` | 进行中任务 | 查看当前开发任务 |
| `digital-twin-evolution-roadmap.md` | P5–P8 实施完成状态 | 查看数字分身演进路线图已完成状态 |
| `milestones/` | 里程碑文档 | 查看各阶段完成情况 |
| `templates/` | 文档模板 | 创建新实施文档 |
| `baseline_report.json` | 基线报告 | 查看实施基线状态 |
| `cluster-monitor-dashboard.md` | 集群监控看板 | 查看实施监控概览 |
| `phase34-summary.md` | Phase3/4 总结 | 查看阶段性总结 |
| `improvement-plan-unified.md` | 统一改进计划 | 查看改进方案汇总 |
| `improvement-completion-report.md` | 改进完成报告 | 查看改进成果总结 |

## ✍️ 操作规范

- 活跃执行内容放在 `active/`
- 阶段性执行计划放在 `milestones/`
- 可复用模板放在 `templates/`
- 已完成的实施项目移至 `docs/90-internal/archive/implementation/`
- 新增文档先确认是否属于实施过程材料，再决定是否放入本目录

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 设计依据：`docs/20-architecture/`
- 历史归档：`docs/90-internal/archive/implementation/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/README.md
```

## 📚 文档位置

- [active/README.md](active/README.md) — 当前活跃项目索引
- [milestones/README.md](milestones/README.md) — 里程碑执行计划中心
- [digital-twin-evolution-roadmap.md](digital-twin-evolution-roadmap.md) — P5–P8 数字分身演进路线图（含完成状态）
- [templates/](templates/) — 实施文档模板

## 🔄 如何更新本文件

- 新增实施计划、模板或汇总文档时更新路由表
- 活跃项目完成后同步移出 `active/` 并更新本页
- 每次修改后更新 `Updated:` 字段
