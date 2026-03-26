---
Type: DomainNavigator
Layer: L1
Domain: docs/roadmap
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/AGENTS.md
Keywords: [roadmap, phase5, future, planning]
Summary: Long-horizon roadmap navigator for future phases and strategic development.
---

# 🗺️ docs/roadmap/ — Future Roadmaps

## 🗺️ 位置与职责

> `docs/roadmap/` 存放面向未来阶段的长期路线图与战略规划材料。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 路线图总入口 | 首次进入 roadmap 目录 |
| `phase5+.md` | Phase 5+ 规划 | 未来阶段规划 |

## ✍️ 操作规范

- 长期路线图保持趋势与假设清晰，不与活跃实施计划混写
- 只放高层战略规划，不放短期执行任务
- 版本变化时同步主导航

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 策略入口：`docs/10-strategy/README.md`
- 实施入口：`docs/25-implementation/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/roadmap/README.md
```

## 📚 文档位置

- [phase5+.md](phase5+.md) — Phase 5+ 路线图

## 🔄 如何更新本文件

- 新增长期路线图时更新路由表
- 路线变化时同步 `docs/README.md`
- 每次修改后更新 `Updated:` 字段
