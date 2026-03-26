---
Type: DomainNavigator
Layer: L2
Domain: docs/internal/archive
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/90-internal/AGENTS.md
Keywords: [archive, history, planning, implementation, assessment]
Summary: Archive navigator for historical planning, assessments, and completed implementation records.
---

# 🗄️ docs/90-internal/archive/ — Archive Navigator

## 🗺️ 位置与职责

> `docs/90-internal/archive/` 存放已归档的规划、评估、实施过程与历史研究材料。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 归档总入口 | 首次进入 archive 目录 |
| `strategy/` | 历史策略文档 | 查阅过往策略 |
| `architecture-process/` | 架构过程归档 | 查阅架构清理历史 |
| `assessments/` | 评估归档 | 查阅评估材料 |
| `implementation/` | 实施归档 | 查阅已完成实施材料 |

## ✍️ 操作规范

- 归档内容只读，不在原文件上继续写活跃结论
- 需要延续时应在活跃目录新建文档，并在 archive 中保留历史快照
- 不把归档材料当成当前实现或当前策略

## 🔗 依赖关系

- 上级导航：`docs/90-internal/README.md`
- 内部治理：`docs/90-internal/governance/README.md`
- 当前策略：`docs/10-strategy/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/archive/README.md
```

## 📚 文档位置

- [architecture-process/](architecture-process/)
- [implementation/](implementation/)
- [assessments/](assessments/)
- [strategy/](strategy/)

## 🔄 如何更新本文件

- 新增归档分类时更新路由表
- 归档内容移动时同步上级索引
- 每次修改后更新 `Updated:` 字段
