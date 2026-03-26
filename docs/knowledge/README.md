---
Type: DomainNavigator
Layer: L1
Domain: docs/knowledge
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/knowledge/AGENTS.md
Keywords: [knowledge, design, quickstart, cli, index]
Summary: Knowledge domain entry point for design and quickstart material.
---

# 🧠 docs/knowledge/ — Knowledge Base

## 🗺️ 位置与职责

> `docs/knowledge/` 汇总知识管理子系统的入口文档，优先给人类读者提供“先看什么、怎么跑、往哪里深入”的清晰路径。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 知识域入口 | 需要快速总览时 |
| `design.md` | 设计文档 | 理解知识域架构时 |
| `quickstart.md` | 快速开始 | 初始化和 CLI 使用时 |

## ✍️ 操作规范

- 新读者先看 `README.md`
- 需要动手时先看 `quickstart.md`
- 需要了解架构与实现边界时再看 `design.md`
- 当前正式 CLI 入口是 `python -m organs.D_KnowledgeIntegration.ui.cli`
- 根目录 `ui/cli.py` 仅保留兼容包装

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 实现域：`organs/D_KnowledgeIntegration/`
- 记忆与存储服务：`organs/D_Memory/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/knowledge/README.md
```

## 📚 文档位置

- [design.md](design.md) — 知识管理架构与实施计划
- [quickstart.md](quickstart.md) — CLI 快速开始

## 🔄 如何更新本文件

- 新增知识域文档时更新路由表
- CLI 入口或目录结构变化时同步操作规范
- 每次修改后更新 `Updated:` 字段并重新校验
