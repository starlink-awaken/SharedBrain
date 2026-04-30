---
Type: DomainNavigator
Layer: L1
Domain: ui
Status: ACTIVE
Updated: 2026-04-30
Authority: 2
Compiled-From: []
Keywords: [ui, cli, frontend-cli, terminal-ui, entry-point]
---

# 🖥️ ui — 终端 UI 入口（轻量）

## ⚡ 快查

- 主 CLI 入口 → `bin/bos`（**不在这里**）
- 本目录的 `cli.py` → 轻量备用入口 / 历史包装

## 🗺️ 位置与职责

> `ui/` 是**轻量级、保留性**的终端 UI 入口目录，当前仅含 `cli.py` 一个脚本。SharedBrain B-OS 的真正 CLI 中枢在 `bin/bos`（与 `bin/bos_cli/`），所有新 CLI 子命令都应在那里实现。
>
> 本目录不承载新功能——它的存在仅为了：
>
> 1. 保留极小的兼容性入口（如外部脚本曾 `python3 ui/cli.py` 直跑）
> 2. 给未来非 CLI UI（TUI、可选 GUI、web dashboard 入口）预留命名空间
>
> **不要**在这里增量扩张 CLI 命令——那会与 `bin/bos` 形成第二条路由，破坏 single-entry-point 原则。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `cli.py` | 轻量 CLI 入口（保留兼容） | 仅维护现有调用方 |

## ✍️ 操作规范

### 约束

- **single entry-point**：所有新 CLI 子命令落 `bin/bos`，由 `bin/bos_cli/` 实现
- **不增量**：本目录禁止扩张新文件；如需新 UI 形态（TUI / web dashboard 入口），新建独立子目录并先开 RFC
- 现有 `cli.py` 维护时保持其 frontmatter（已有 `# domain: ui`）

## 🔗 依赖关系

- **依赖于**：`bin/bos_cli/` 部分共享代码（如有）
- **被依赖于**：极少；保留向后兼容
- **对外接口**：`python3 ui/cli.py`

## ✅ 验证与测试

```bash
# 冒烟
python3 ui/cli.py --help

# 完整套
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- 主 CLI：`bin/AGENTS.md`
- CLI 实现：`bin/bos_cli/`

## 🔄 如何更新本文件

- 增加新 UI 形态 → 先开 RFC，确认不与 `bin/` 冲突后，路由表追加
- 删除 `cli.py` → 同步移除路由表行，并审计外部 caller
- 修改后跑：`python3 organs/D-Logos/organs/context_compiler.py --validate ui/AGENTS.md`
