---
Type: DomainNavigator
Layer: L1
Domain: docs/implementation
Status: ACTIVE
Updated: 2026-03-25
Authority: 3
Keywords: [implementation, development, milestones, team-plans, execution]
---

# 🛠️ docs/25-implementation/ — Implementation & Development

## 🗺️ 位置与职责

> `docs/25-implementation/` 汇总当前活跃实施项目、阶段执行计划和可复用模板。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 实施层入口 | 需要总览实施目录时 |
| `active/` | 进行中任务 | 查看当前开发任务 |
| `milestones/` | 里程碑文档 | 查看各阶段完成情况 |
| `templates/` | 文档模板 | 创建新文档 |
| `improvement-plan-unified.md` | 统一改进计划 | 改进方案汇总 |
| `improvement-completion-report.md` | 改进完成报告 | 改进成果总结 |
| `phase34-summary.md` | Phase3/4 总结 | 阶段总结 |

## ✍️ 操作规范

- 活跃执行内容放在 `active/`
- 阶段性执行计划放在 `milestones/`
- 可复用模板放在 `templates/`
- 已完成项目移至 `docs/90-internal/archive/implementation/`

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 架构依据：`docs/20-architecture/`
- 历史归档：`docs/90-internal/archive/implementation/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/AGENTS.md
```

## 📚 文档位置

- [README.md](README.md) — 实施层入口
- [active/README.md](active/README.md) — 当前活跃项目索引
- [milestones/README.md](milestones/README.md) — 里程碑执行计划中心

## 🔄 如何更新本文件

- 新增实施计划或模板时更新路由表
- 项目完成后移入归档并同步本页
- 每次修改后更新 `Updated:` 字段
