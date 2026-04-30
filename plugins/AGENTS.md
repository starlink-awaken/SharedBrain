---
Type: DomainNavigator
Layer: L1
Domain: plugins
Status: ACTIVE
Updated: 2026-04-30
Authority: 3
Compiled-From: []
Keywords: [plugins, official, integrations, aws, github, metrics, notion, sdk-consumers]
---

# 🔌 plugins — 官方插件集合

## ⚡ 快查

- 想看一个官方插件如何写 → `plugins/official/bos-<integration>-plugin/`
- 想新建一个官方插件 → 用 SDK：`pip install bos-plugin-sdk` → 见 `sdk/bos-plugin-sdk/docs/QUICKSTART.md`
- 想看插件运行契约 → `sdk/bos-plugin-sdk/bos_plugin_sdk/plugin.py` + `context.py`
- 想跑某个插件的单测 → `pytest plugins/official/bos-<integration>-plugin/tests/`

## 🗺️ 位置与职责

> `plugins/` 收纳 SharedBrain B-OS 的 **官方插件**（first-party integrations）。每个插件是独立的 Python 包，依赖 `sdk/bos-plugin-sdk` 提供的 `BasePlugin` 与 `PluginContext` 契约，向外部系统（AWS、GitHub、metrics endpoint、Notion 等）提供数据/动作适配。
>
> **第三方/社区插件不放在这里**——走 plugin marketplace（见 `organs/D-Gateway/organs/extension_market_client.py`）。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `official/` | 官方维护的 first-party 插件根目录 | 所有官方插件 |
| `official/bos-aws-plugin/` | AWS 服务集成（S3 / Lambda / 等） | AWS 相关数据/动作 |
| `official/bos-github-plugin/` | GitHub 集成（PR / Issue / Actions） | GitHub 工作流自动化 |
| `official/bos-metrics-plugin/` | Prometheus / 指标导出适配 | 监控集成 |
| `official/bos-notion-plugin/` | Notion 数据库读写适配 | 知识同步 / 文档 |

## ✍️ 操作规范

### 新增插件清单

1. 用 SDK CLI 脚手架（见 `sdk/bos-plugin-sdk/bos_plugin_sdk/cli.py`）
2. 落在 `plugins/official/bos-<name>-plugin/`，命名 kebab-case
3. 实现 `BasePlugin`（继承自 SDK），声明 `plugin.yaml` 元数据
4. 至少一个 `tests/test_<name>_plugin.py` + `conftest.py`，pytest 直跑
5. 每个 `.py` 加 frontmatter：
   ```python
   # ---
   # domain: plugins
   # layer: integration
   # status: active
   # ---
   ```

### 约束

- **依赖方向**：插件可以 `import bos_plugin_sdk`，但**不能**直接 `from organs.D_X.... import ...` —— 跨域调用一律走 SDK 的 `PluginContext.call_uri("bos://...")`
- **不允许**绕过 SDK 写裸插件（破坏沙箱契约）
- **不允许**在 `plugins/` 下直接写运行时 organ——organ 一定在 `organs/D-*/`

## 🔗 依赖关系

- **依赖于**：`sdk/bos-plugin-sdk`（运行时契约 SSOT）
- **被依赖于**：`organs/D-Gateway/organs/extension_market_client.py`（插件加载器）、`organs/D-Extension/`（沙箱）
- **对外接口**：插件 `plugin.yaml` + `BasePlugin` 子类

## ✅ 验证与测试

```bash
# 单插件
pytest plugins/official/bos-<integration>-plugin/tests/ -q --override-ini="addopts="

# 全部插件
pytest plugins/ -q --override-ini="addopts="

# 提交前必跑（含全套）
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- SDK 上手：`sdk/bos-plugin-sdk/docs/QUICKSTART.md`
- SDK API：`sdk/bos-plugin-sdk/docs/api.md`
- 插件加载/沙箱：`organs/D-Extension/`、`organs/D-Gateway/organs/extension_market_client.py`

## 🔄 如何更新本文件

- 新增官方插件 → 同步加到「路由表」
- 移除/弃用插件 → 同步从路由表移除并归档说明
- 修改后跑：`python3 organs/D-Logos/organs/context_compiler.py --validate plugins/AGENTS.md`
