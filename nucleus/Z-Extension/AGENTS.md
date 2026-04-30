---
Type: ModuleNavigator
Layer: L0
Domain: nucleus
Module: Z-Extension
Status: ACTIVE
Updated: 2026-04-30
Authority: 2
Compiled-From: []
Keywords: [extension, plugin-base, contracts, l0-interfaces]
---

# 🧩 Z-Extension — Extension / Plugin 接口契约 (L0)

## ⚡ 快查

- 通用 extension 接口 → `interfaces/extension_interface.py`
- 插件基类（运行时契约）→ `interfaces/plugin_base.py`

## 🗺️ 位置与职责

> `nucleus/Z-Extension/` 是 SharedBrain B-OS 的 **L0 扩展契约层**——只声明 extension / plugin 的基础抽象（接口、基类），不持有任何具体实现。L1 (`Z-Microkernel`) 与 L2 (`organs/D-Extension`、`organs/D-Gateway`) 通过这些接口提供运行时能力。
>
> **零容忍**：本目录禁止 reverse import organ 或 microkernel；只允许标准库 + Z-Spore 抽象。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `interfaces/extension_interface.py` | Extension 通用接口 | 扩展机制契约 |
| `interfaces/plugin_base.py` | 插件运行时基类契约 | 插件协议 |

## ✍️ 操作规范

- L0 纪律：只 `import` 标准库 / Z-Spore；不可 `from organs...` 或 `from nucleus.Z_Microkernel...`
- 接口变更 = 公开 API 变更 → 需向后兼容或开 RFC
- 实现层 (`organs/D-Extension/`、`sdk/bos-plugin-sdk/`) 必须依赖本接口；不可绕过

## 🔗 依赖关系

- **依赖于**：标准库；Z-Spore 抽象（如 needed）
- **被依赖于**：`organs/D-Extension/`、`organs/D-Gateway/organs/extension_market_client.py`、`sdk/bos-plugin-sdk/`
- **对外接口**：`from nucleus.Z_Extension.interfaces import ExtensionInterface, PluginBase`

## ✅ 验证与测试

```bash
# 层隔离校验
python3 bin/validate_layer_isolation.py

# 完整套
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- L0 上层导航：`nucleus/AGENTS.md`
- 实现层：`organs/D_Extension/AGENTS.md`、`sdk/AGENTS.md`

## 🔄 如何更新本文件

- 新增公开接口 → 路由表追加
- 修改后跑：`python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Extension/AGENTS.md`
