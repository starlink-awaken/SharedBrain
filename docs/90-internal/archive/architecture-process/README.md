---
Type: DomainNavigator
Layer: L3
Domain: docs/internal/archive/architecture-process
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/90-internal/archive/README.md
Keywords: [architecture-process, archive, reorganization, cleanup]
Summary: Archive navigator for architecture reorganization and cleanup process records.
---

# 🧭 docs/90-internal/archive/architecture-process/ — Architecture Process Archive

## 🗺️ 位置与职责

> `docs/90-internal/archive/architecture-process/` 存放架构重组、清理与过程性复盘材料。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 架构过程归档总入口 | 首次进入 architecture-process |
| `2026-03-01-architecture-audit.md` | 架构审计 | 查阅审计历史 |
| `2026-03-01-root-reorganization-plan.md` | 根重组计划 | 查阅根目录重组历史 |
| `2026-03-01-scripts-bin-merge-plan.md` | scripts/bin 合并计划 | 查阅目录整合历史 |
| `2026-03-02-architecture-consolidation-summary.md` | 架构收敛总结 | 查阅收敛历史 |
| `2026-03-02-reorganization-complete.md` | 重组完成记录 | 查阅阶段完成情况 |

## ✍️ 操作规范

- 归档材料只读，不能作为当前规范
- 新的架构过程材料应先进入活跃目录，完成后再归档
- 目录内部尽量保留时间线和因果关系

## 🔗 依赖关系

- 上级导航：`docs/90-internal/archive/README.md`
- 内部治理：`docs/90-internal/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/archive/architecture-process/README.md
```

## 📚 文档位置

- [2026-03-01-architecture-audit.md](2026-03-01-architecture-audit.md)
- [2026-03-02-architecture-consolidation-summary.md](2026-03-02-architecture-consolidation-summary.md)

## 🔄 如何更新本文件

- 新增归档过程材料时更新路由表
- 历史记录迁移时同步上级索引
- 每次修改后更新 `Updated:` 字段
