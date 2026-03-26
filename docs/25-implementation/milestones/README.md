---
Type: DomainNavigator
Layer: L1
Domain: docs/implementation/milestones
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/25-implementation/AGENTS.md
Keywords: [milestones, implementation, execution, phase]
Summary: Milestone navigator for active and completed implementation phases.
---

# 📌 docs/25-implementation/milestones/ — Milestones Navigator

## 🗺️ 位置与职责

> `docs/25-implementation/milestones/` 存放阶段性执行计划、阶段总结与技术债收口进展。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 里程碑总入口 | 首次进入 milestones 目录 |
| `Phase-10-Consolidation.md` | Phase 10 里程碑 | 查看当前阶段目标 |
| `p10-product-ops-plan.md` | 产品运营计划 | 查看产品/运维协同 |
| `p10-feedback-instrumentation.md` | 反馈仪表化 | 查看反馈闭环 |
| `p10-release-cadence.md` | 发布节奏 | 查看版本节奏 |
| `tech-debt-tracker.md` | 技术债追踪 | 查阅待办债务 |
| `2026-03-07-final-cleanup-plan.md` | 清理计划 | 收口计划参考 |
| `completed/` | 已完成里程碑 | 回顾已完成阶段 |

## ✍️ 操作规范

- 里程碑文件按阶段组织，不混写多个阶段的进展
- 已完成内容放入 `completed/`，当前进行中内容保留在活跃目录
- 技术债记录与里程碑叙述保持一致

## 🔗 依赖关系

- 上级导航：`docs/25-implementation/README.md`
- 策略入口：`docs/10-strategy/README.md`
- 内部治理：`docs/90-internal/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/milestones/README.md
```

## 📚 文档位置

- [Phase-10-Consolidation.md](Phase-10-Consolidation.md) — Phase 10 里程碑
- [tech-debt-tracker.md](tech-debt-tracker.md) — 技术债追踪

## 🔄 如何更新本文件

- 新增阶段计划时更新路由表
- 阶段完成后移动到 `completed/`
- 每次修改后更新 `Updated:` 字段
