---
Type: DomainNavigator
Layer: L2
Domain: demos/examples
Status: ACTIVE
Updated: 2026-05-16
Authority: 3
Keywords: [examples, demos, harness, samples, ecosystem, starter]
---

# demos/examples/ — 示例脚本与生态 Starter 资产

## 🗺️ 位置与职责

`demos/examples/` 放的是最小可运行示例、样板代码和生态 starter 资产，职责是：

- 给开发者展示能力最小闭环
- 给文档和 demo 套件提供可复用样板
- 验证某类能力能否被上层 consumer 直接接住
- 给生态构建者/运维者提供 plugin、MCP、federation 的第一跳 starter 入口

这里的内容偏"样板 / 参考实现"，不是生产运行逻辑。

## 📁 路由表

### 演示示例 (`demos/`)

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

### 生态 Starter 资产 (`ecosystem/`)

生态 starter 是构建者和运维者的第一跳入口，按 surface 分目录：

| Surface | Starter 路径 | 说明 |
|------|------|------|
| Plugin | `config/plugins/examples/file_reader/` | 本地插件式扩展的最小 starter，含 install/activate/deactivate 生命周期 |
| MCP | `ecosystem/mcp_minimal/` | MCP bounded bridge 的最小 starter，演示 `resources/list` 和 `prompts/get` |
| Federation | `ecosystem/federation_single_node/` | Federation single-node-first 的最小 starter，含 smoke checklist 和 promotion boundary |

> **诚实路线**：plugin starter 始终在 `config/plugins/examples/file_reader/`，MCP 和 federation starter 始终在 `demos/examples/ecosystem/`。不要假装 plugin starter 已经迁出原位置。

生态 starter 的统一入口和路径选择指南见 `docs/01-users/03-guides/role-ecosystem-packaging.md`。

## 使用方式

```bash
# 运行演示示例
python demos/examples/demos/activation_demo.py
python demos/examples/demos/committee_flow_demo.py
python demos/examples/demos/governance_cockpit_manifest_consumer.py /tmp/cockpit-demo/manifest.json
python demos/examples/demos/governance_cockpit_manifest_consumer.py --json /tmp/cockpit-demo/manifest.json
python demos/examples/demos/governance_cockpit_manifest_consumer.py --task-id task-a /tmp/cockpit-demo/manifest.json
python demos/examples/demos/governance_cockpit_manifest_consumer.py --html-summary /tmp/cockpit-demo/manifest.json
python demos/examples/demos/governance_cockpit_manifest_consumer.py --html-summary --output /tmp/cockpit-summary.html /tmp/cockpit-demo/manifest.json

# 运行测试框架示例
python demos/examples/harness_v2/demo_basic.py

# 运行系统级示例
python demos/examples/root/spawn_child_instance.py

# 体验 MCP starter
curl http://localhost:7421/health
curl -X POST http://localhost:7421/ -H 'content-type: application/json' --data @demos/examples/ecosystem/mcp_minimal/resources_list_request.json

# 体验 Federation starter
bos health && bos pulse --follow --metrics --slo
```

## ✍️ 操作规范

- 示例脚本必须独立可运行，避免隐式依赖其他 demo 顺序
- 新增 `.py` 文件遵循仓库 frontmatter 规则
- 示例优先展示最小闭环，不做额外产品逻辑堆叠
- 若示例依赖外部产物，必须在文件头或文档中写清输入来源
- `ecosystem/` 下的 starter 目录只承载最小样板、样例请求和验证提示，不承载 runtime 业务逻辑
- Plugin starter 保持在 `config/plugins/examples/file_reader/`，不在 `demos/examples/` 下重复维护

## 🔗 依赖关系

- 上级入口：`demos/AGENTS.md`
- 生态统一入口：`docs/01-users/03-guides/role-ecosystem-packaging.md`
- 生态 starter landing：`demos/examples/ecosystem/README.md`
- 生态 starter agent 指引：`demos/examples/ecosystem/AGENTS.md`
- 可消费：`bin/bos_cli/` 生成的 demo / snapshot / bundle 产物

## ✅ 验证与测试

```bash
python3 -m pytest tests/unit/test_ecosystem_real_starter_assets.py -q --override-ini="addopts="
python3 -m pytest tests/unit/test_public_docs_quality.py -q --override-ini="addopts=" -k "ecosystem_entry_unification"
python3 -m pytest tests/unit/test_docs_role_entry_routing.py -q --override-ini="addopts="
ruff check demos/examples/demos/
python3 organs/D-Logos/organs/context_compiler.py --validate demos/examples/AGENTS.md
```

## 📚 文档位置

- Demo 总览：`demos/README.md`
- 生态统一入口：`docs/01-users/03-guides/role-ecosystem-packaging.md`
- 生态 starter landing：`demos/examples/ecosystem/README.md`
- 用户指南：`docs/01-users/`
- Governance cockpit demo：`docs/01-users/03-guides/`

## 🔄 如何更新本文件

- 新增示例时同步更新路由表
- 若新增目录类别，补充使用方式和验证命令
- 生态 starter 路径变更时同步更新本文件、`ecosystem/README.md`、`ecosystem/AGENTS.md` 和 `role-ecosystem-packaging.md`
- 修改后运行 `context_compiler --validate demos/examples/AGENTS.md`
