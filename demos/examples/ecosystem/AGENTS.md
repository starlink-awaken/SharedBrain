---
Type: DomainNavigator
Layer: L3
Domain: demos/examples/ecosystem
Status: ACTIVE
Updated: 2026-05-16
Authority: demos/examples/AGENTS.md
Keywords: [ecosystem, starter, mcp, federation, plugin]
---

# Ecosystem Starter 资产 — 统一入口

## 🗺️ 位置与职责

本目录是生态 starter 资产的统一 landing/index 表面，职责是：

- 给构建者和运维者提供 plugin / MCP / federation 的第一跳 starter 入口
- 每个 starter 只承载最小成功路径，不做完整产品逻辑
- 保持诚实：plugin starter 在 `config/plugins/examples/file_reader/`，MCP 和 federation starter 在本目录下

## 📁 路由表

| Surface | Starter 路径 | 成熟度 | 说明 |
|------|------|------|------|
| Plugin | `config/plugins/examples/file_reader/` | `emerging` | 本地插件式扩展，含 install/activate/deactivate 生命周期 |
| MCP | `mcp_minimal/` | `emerging` | MCP bounded bridge，演示 `resources/list` + `prompts/get` 最小闭环 |
| Federation | `federation_single_node/` | `emerging` | Federation single-node-first，含 smoke checklist 和 promotion boundary |

## 📁 选择指南

| 场景 | 选择 | 第一跳文档 |
|------|------|------|
| 需要本地 package-style 扩展，含显式生命周期控制 | Plugin | `mcp_minimal/` 同级的 plugin starter 在 `config/plugins/examples/file_reader/` |
| 需要外部工具/服务桥接，不做唯一生产路径 | MCP | `mcp_minimal/README.md` |
| 需要 operator 控制的拓扑扩展，含治理审批 | Federation | `federation_single_node/README.md` |
| 不需要生态特定能力 | Runtime core path | `docs/01-users/03-guides/cli-guide.md` |

## ✅ 快速验证

```bash
# MCP starter smoke
curl http://localhost:7421/health
curl -X POST http://localhost:7421/ -H 'content-type: application/json' --data @demos/examples/ecosystem/mcp_minimal/resources_list_request.json

# Federation starter smoke
bos health && bos pulse --follow --metrics --slo

# Plugin starter 验证
ls config/plugins/examples/file_reader/
```

## ✍️ 操作规范

- 本目录只做 starter 资产的路由和索引，不做 runtime 业务逻辑
- 人类读者优先看 `README.md`；本文件只补 agent 导航语义
- Plugin starter 不在本目录下重复维护，始终指向 `config/plugins/examples/file_reader/`
- 新增 ecosystem surface 的 starter 时，先在本目录下创建子目录，再更新本文件和 `demos/examples/AGENTS.md`
- 成熟度标签与 `docs/04-releases/_truth/ecosystem-readiness-policy.json` 保持一致

## 🔗 依赖关系

- 上级入口：`demos/examples/AGENTS.md`
- 人类入口：`demos/examples/ecosystem/README.md`
- 生态统一入口：`docs/01-users/03-guides/role-ecosystem-packaging.md`
- 机读 source map：`docs/04-releases/_truth/ecosystem-supported-journeys.json`
- Readiness policy：`docs/04-releases/_truth/ecosystem-readiness-policy.json`

## ✅ 验证与测试

```bash
python3 -m pytest tests/unit/test_ecosystem_real_starter_assets.py -q --override-ini="addopts="
python3 organs/D-Logos/organs/context_compiler.py --validate demos/examples/ecosystem/AGENTS.md
```

## 📚 文档位置

- 生态统一入口：`docs/01-users/03-guides/role-ecosystem-packaging.md`
- MCP starter：`demos/examples/ecosystem/mcp_minimal/README.md`
- Federation starter：`demos/examples/ecosystem/federation_single_node/README.md`
- Plugin starter：`config/plugins/examples/file_reader/`

## 🔄 如何更新本文件

- 新增 ecosystem surface starter 时同步更新路由表和选择指南
- 成熟度变化时同步更新标签
- 修改后运行验证命令确保一致性
