---
Type: DomainNavigator
Layer: L1
Domain: sdk
Status: ACTIVE
Updated: 2026-04-30
Authority: 3
Compiled-From: [sdk/bos-plugin-sdk/README.md]
Keywords: [sdk, bos-plugin-sdk, plugin, base-plugin, plugin-context, distribution, pyproject]
---

# 📦 sdk — 对外 SDK 包

## ⚡ 快查

- 安装 SDK → `pip install bos-plugin-sdk`
- 查看 API → `sdk/bos-plugin-sdk/docs/api.md`
- 起步指南 → `sdk/bos-plugin-sdk/docs/QUICKSTART.md`
- 看示例 → `sdk/bos-plugin-sdk/examples/basic-plugin/`
- 跑测试 → `pytest sdk/bos-plugin-sdk/tests/`
- CLI 脚手架 → `python -m bos_plugin_sdk.cli scaffold <name>`

## 🗺️ 位置与职责

> `sdk/` 是 SharedBrain B-OS **对外发布**的 Python SDK 集合。当前唯一的 SDK 是 `bos-plugin-sdk`——为外部插件作者提供 `BasePlugin` 基类、`PluginContext` 调用契约、CLI 脚手架与示例代码。
>
> 与运行时层不同，`sdk/` 是**对外稳定 API 边界**：变更需向后兼容、要打 tag、要发布到 PyPI（参见 `pyproject.toml`）。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `bos-plugin-sdk/` | 官方插件 SDK 包（PyPI 发布单元） | 所有 SDK 修改 |
| `bos-plugin-sdk/bos_plugin_sdk/` | SDK 源码（plugin / context / cli） | 改 API 契约 |
| `bos-plugin-sdk/docs/` | QUICKSTART + api.md | 改用户文档 |
| `bos-plugin-sdk/examples/` | basic-plugin 等可运行示例 | 加新示例 |
| `bos-plugin-sdk/tests/` | SDK 单测（conftest + test_sdk） | 守 API 契约 |
| `bos-plugin-sdk/pyproject.toml` | 包元数据 / 依赖 / 版本 | 发版 / 升依赖 |
| `bos-plugin-sdk/README.md` | 包入口文档（PyPI 渲染） | 用户首屏 |

## ✍️ 操作规范

### 关键约束

- **API 稳定性**：`bos_plugin_sdk` 公开符号（`BasePlugin`, `PluginContext`, ...）一旦发布即**只允许向后兼容扩展**，破坏性改动需 major bump + RFC
- **隔离**：SDK 内部**不得**反向依赖 `organs/`、`nucleus/` 或 `workflows/`——它是给 *外部* 插件作者用的，必须能独立 `pip install`
- **版本号**：跟随 `pyproject.toml` 里的 SemVer，不要从根 `version.json` 自动同步
- **frontmatter**：`sdk/bos-plugin-sdk/bos_plugin_sdk/*.py` 都已有 frontmatter，新增模块同样要求

### 发布前清单

1. 改 `pyproject.toml` `version`
2. `pytest sdk/bos-plugin-sdk/tests/`
3. 更新 `bos-plugin-sdk/README.md` 与 `docs/QUICKSTART.md`（必要时）
4. 打 git tag `bos-plugin-sdk-v<X.Y.Z>`
5. 发 PyPI（`python -m build` + `twine upload`）

## 🔗 依赖关系

- **依赖于**：仅标准库 + `pyproject.toml` 声明的轻量第三方包
- **被依赖于**：
  - `plugins/official/bos-*-plugin/`（first-party 消费者）
  - 外部社区插件（PyPI 用户）
- **对外接口**：`from bos_plugin_sdk import BasePlugin, PluginContext, ...`

## ✅ 验证与测试

```bash
# SDK 单测
pytest sdk/bos-plugin-sdk/tests/ -q --override-ini="addopts="

# 完整套
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check sdk/ 2>&1 | grep -v E902
```

## 📚 文档位置

- 用户首屏：`sdk/bos-plugin-sdk/README.md`
- 起步：`sdk/bos-plugin-sdk/docs/QUICKSTART.md`
- API 参考：`sdk/bos-plugin-sdk/docs/api.md`
- 示例：`sdk/bos-plugin-sdk/examples/basic-plugin/`

## 🔄 如何更新本文件

- 新增 SDK 包 → 在路由表追加新行（路径 `<name>/`）
- SDK 重大版本变更 → 更新「关键约束」段
- 修改后跑：`python3 organs/D-Logos/organs/context_compiler.py --validate sdk/AGENTS.md`
