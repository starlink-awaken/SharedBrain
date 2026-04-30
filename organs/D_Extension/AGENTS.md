---
Type: ModuleNavigator
Layer: L1
Domain: organs
Module: D-Extension
Status: ACTIVE
Updated: 2026-04-30
Authority: 3
Compiled-From: []
Keywords: [extension, plugin, adapter, integration]
---

# 🔌 D-Extension — Extension & Plugin Domain

## ⚡ 快查

- 扩展管理器 → `core/extension_manager.py`
- 扩展加载器 → `core/extension_loader.py`
- 插件注册表 → `plugin/plugin_registry.py`
- 插件基类 → `plugin/plugin_base.py`
- 适配器 → `adapters/`

## 🗺️ 位置与职责

> `D-Extension/` 负责 B-OS 的扩展系统、插件管理和外部适配器。
> 从 `D-Execution` 拆分而来（Phase 2, 2026-03-27）。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `core/` | 扩展核心 | 管理器、加载器、接口 |
| `plugin/` | 插件系统 | 注册表、基类、桥接 |
| `adapters/` | 适配器 | 外部工具适配 |

## 🔗 依赖关系

- **依赖于**: `nucleus/`, `organs/D-Execution/`
- **被依赖于**: `organs/D-Gateway/`, `config/extensions/`

## ✅ 验证

```bash
python3 -m pytest tests/unit/organs/D-Extension/ -q
```

## 🔄 如何更新本文件

模块文件、接口或路由变化时同步本导航并更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate <path>/AGENTS.md`

## ✍️ 操作规范

- 修改前先读本目录 `AGENTS.md` 与父级 `organs/AGENTS.md`
- 新 `.py` 文件必须带 YAML frontmatter
- 跨域能力优先走 `bos://`，禁止反向 import

## ✅ 验证与测试

提交前运行：
```bash
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check .
python3 organs/D-Logos/organs/context_compiler.py --validate <this AGENTS.md>
```

## 📚 文档位置

- 模块代码：本目录
- 父级导航：`organs/AGENTS.md`
- 根导航：`AGENTS.md`、`SOUL.md`
