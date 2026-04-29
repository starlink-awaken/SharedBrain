---
Type: DomainNavigator
Layer: L2
Domain: docs/archive/legacy_20260428/demos/examples
Status: ACTIVE
Updated: 2026-03-25
Authority: 3
Keywords: [examples, demos, harness, samples]
---

# 📦 docs/archive/legacy_20260428/demos/examples/ — Example Scripts

## 🗺️ 位置与职责

`docs/archive/legacy_20260428/demos/examples/` 放的是最小可运行示例和样板代码，职责是：

- 给开发者展示能力最小闭环
- 给文档和 demo 套件提供可复用样板
- 验证某类能力能否被上层 consumer 直接接住

这里的内容偏“样板 / 参考实现”，不是生产运行逻辑。

## 📁 路由表

### 演示示例 (`docs/archive/legacy_20260428/demos/`)

| 文件 | 用途 | 说明 |
|------|------|------|
| `activation_demo.py` | 激活演示 | 系统激活流程 |
| `cli_mock_hello_world.py` | CLI 模拟演示 | Hello World 示例 |
| `committee_flow_demo.py` | 委员会流程演示 | 治理流程 |
| `feedback_loop_demo.py` | 反馈循环演示 | 反馈机制 |
| `governance_cockpit_manifest_consumer.py` | Governance Cockpit manifest consumer | 读取 cockpit demo bundle 的 `manifest.json` 并输出站点摘要 |

### 测试框架示例 (`harness_v2/`)

| 文件 | 用途 | 说明 |
|------|------|------|
| `bootstrap.py` | 测试框架引导 | 测试初始化 |
| `demo_basic.py` | 基础演示 | 基础测试示例 |

### 系统级示例 (`root/`)

| 文件 | 用途 | 说明 |
|------|------|------|
| `multi_instance_config.yaml` | 多实例配置 | 配置文件示例 |
| `spawn_child_instance.py` | 创建子实例 | 实例管理示例 |

## 使用方式

```bash
# 运行演示示例
python docs/archive/legacy_20260428/demos/examples/demos/activation_demo.py
python docs/archive/legacy_20260428/demos/examples/demos/committee_flow_demo.py
python docs/archive/legacy_20260428/demos/examples/demos/governance_cockpit_manifest_consumer.py /tmp/cockpit-demo/manifest.json
python docs/archive/legacy_20260428/demos/examples/demos/governance_cockpit_manifest_consumer.py --json /tmp/cockpit-demo/manifest.json
python docs/archive/legacy_20260428/demos/examples/demos/governance_cockpit_manifest_consumer.py --task-id task-a /tmp/cockpit-demo/manifest.json
python docs/archive/legacy_20260428/demos/examples/demos/governance_cockpit_manifest_consumer.py --html-summary /tmp/cockpit-demo/manifest.json
python docs/archive/legacy_20260428/demos/examples/demos/governance_cockpit_manifest_consumer.py --html-summary --output /tmp/cockpit-summary.html /tmp/cockpit-demo/manifest.json

# 运行测试框架示例
python docs/archive/legacy_20260428/demos/examples/harness_v2/demo_basic.py

# 运行系统级示例
python docs/archive/legacy_20260428/demos/examples/root/spawn_child_instance.py
```

## ✍️ 操作规范

- 示例脚本必须独立可运行，避免隐式依赖其他 demo 顺序
- 新增 `.py` 文件遵循仓库 frontmatter 规则
- 示例优先展示最小闭环，不做额外产品逻辑堆叠
- 若示例依赖外部产物，必须在文件头或文档中写清输入来源

## 🔗 依赖关系

- 依赖：`docs/archive/legacy_20260428/demos/AGENTS.md`
- 关联：`docs/30-user-guides/`
- 关联：`docs/archive/legacy_20260428/demos/README.md`
- 可消费：`bin/bos_cli/` 生成的 demo / snapshot / bundle 产物

## ✅ 验证与测试

```bash
python3 -m pytest docs/archive/legacy_20260428/demos/tests/ -q --override-ini="addopts="
ruff check docs/archive/legacy_20260428/demos/examples/demos/
python3 organs/D-Logos/organs/context_compiler.py --validate docs/archive/legacy_20260428/demos/examples/AGENTS.md
```

## 📚 文档位置

- Demo 总览：`docs/archive/legacy_20260428/demos/README.md`
- 用户指南：`docs/30-user-guides/`
- Governance cockpit demo：`docs/30-user-guides/36-governance-cockpit-demo.md`

## 🔄 如何更新本文件

- 新增示例时同步更新路由表
- 若新增目录类别，补充使用方式和验证命令
- 修改后运行 `context_compiler --validate docs/archive/legacy_20260428/demos/examples/AGENTS.md`
