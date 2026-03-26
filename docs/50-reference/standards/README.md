---
Type: DomainNavigator
Layer: L3
Domain: docs/reference/standards
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/50-reference/AGENTS.md
Keywords: [standards, naming, formatting, structure, reference]
Summary: Standards navigator for canonical naming and document structure rules.
---

# 📐 docs/50-reference/standards/ — Standards Navigator

## 🗺️ 位置与职责

> `docs/50-reference/standards/` 存放项目的权威命名与结构规范。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 标准总入口 | 首次进入 standards 目录 |
| `01-naming-convention.md` | 命名规范 | 文件 / 目录命名 |

## ✍️ 操作规范

- 标准文档是权威来源，改动必须有明确理由
- 规范变更需要同步相关目录导航和使用文档
- 避免把临时约定写成标准

## 🔗 依赖关系

- 上级导航：`docs/50-reference/README.md`
- 相关开发指南：`docs/50-reference/51-developer-guide.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/50-reference/standards/README.md
```

## 📚 文档位置

- [01-naming-convention.md](01-naming-convention.md) — 命名规范

## 🔄 如何更新本文件

- 新增标准时更新路由表
- 规范调整时同步父级 README
- 每次修改后更新 `Updated:` 字段
