---
Type: DomainNavigator
Layer: L1
Domain: docs/plans
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/plans/AGENTS.md
Keywords: [plans, roadmap, strategy, execution]
Summary: Planning document index for roadmap and debt planning notes.
---

# 🗺️ docs/plans/ — Plan Library

## 🗺️ 位置与职责

> `docs/plans/` 收纳一次性的计划、路线图和技术债草案，作为实施与治理之间的过渡层。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 计划目录入口 | 需要总览计划文件时 |
| `2026-03-23-technical-debt-roadmap.md` | 技术债路线图 | 查看当前计划草案 |

## ✍️ 操作规范

- 这里放短生命周期计划，不放活跃实施面
- 如果计划进入实施阶段，应迁移到 `docs/25-implementation/`
- 如果计划完成并沉淀为记录，应迁移到 `docs/90-internal/`

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 实施层：`docs/25-implementation/`
- 内部归档：`docs/90-internal/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/plans/README.md
```

## 📚 文档位置

- [2026-03-23-technical-debt-roadmap.md](2026-03-23-technical-debt-roadmap.md) — 技术债路线图

## 🔄 如何更新本文件

- 新增计划文件时更新路由表
- 计划迁移到实施或归档时更新目录指引
- 每次修改后更新 `Updated:` 字段
