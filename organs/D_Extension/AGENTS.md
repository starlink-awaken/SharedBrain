---
Type: DomainNavigator
Layer: L1
Domain: D-Extension
Status: ACTIVE
Updated: 2026-03-27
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
