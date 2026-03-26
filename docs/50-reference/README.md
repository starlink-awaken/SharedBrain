---
Type: DomainNavigator
Layer: L2
Domain: docs/reference
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/AGENTS.md
Keywords: [reference, standards, whitepapers, technical-notes, catalog]
Summary: Stable reference navigator for standards, developer guidance, technical notes, and reserve materials.
---

# 📖 docs/50-reference/ — Reference Documentation Navigator

## 🗺️ 位置与职责

> `docs/50-reference/` 存放稳定的参考材料：命名规范、开发指南、工具目录、技术笔记、技术储备与白皮书。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 参考层总入口 | 首次进入 reference 目录 |
| `51-developer-guide.md` | 开发者指南 | 开发规范 / 工作流程参考 |
| `52-devtools-catalog.md` | 开发工具目录 | 查阅 / 新增开发工具 |
| `53-architecture-simplified.md` | 简化架构说明 | 快速了解架构全貌 |
| `standards/` | 命名规范与标准 | 文件命名 / 代码风格 |
| `technical-notes/` | 技术笔记 | 深度技术分析 |
| `technical-reserve/` | 技术储备 | 备用技术参考 |
| `whitepapers/` | 白皮书 | 深度研究 / 背景材料 |

## ✍️ 操作规范

- `52-devtools-catalog.md` 受测试保护，章节标题不得擅自更改
- 标准文档保持稳定，改动应有明确理由
- 白皮书和技术笔记不应被误表述为当前实现承诺

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 版本发布：`docs/35-releases/README.md`
- API 参考：`docs/60-api/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/50-reference/README.md
python3 -m pytest tests/unit/test_devtools_catalog.py -q --override-ini="addopts="
```

## 📚 文档位置

- [51-developer-guide.md](51-developer-guide.md) — 开发者指南
- [52-devtools-catalog.md](52-devtools-catalog.md) — 开发工具目录
- [53-architecture-simplified.md](53-architecture-simplified.md) — 简化架构说明
- [standards/](standards/) — 命名规范与标准
- [technical-notes/](technical-notes/) — 技术笔记

## 🔄 如何更新本文件

- 新增参考文档时更新路由表
- `52-devtools-catalog.md` 变更时同步测试快照
- 每次修改后更新 `Updated:` 字段
