---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-16'
Authority: demos/examples/AGENTS.md
Layer: L3
Domain: demos/examples/ecosystem
Summary: Minimal MCP starter asset for the bounded resources/prompts flow.
---

# MCP Minimal Starter

## 🗺️ 位置与职责

本目录提供 MCP bounded bridge 的最小 starter 资产。它只演示 `resources/list` 和 `prompts/get` 的最小成功路径，不提供完整 client 框架。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `README.md` | 人类可读 starter 指引 | 需要理解最小修改点和 smoke 步骤时 |
| `resources_list_request.json` | `resources/list` 示例请求 | 需要跑最小资源枚举时 |
| `prompts_get_request.json` | `prompts/get` 示例请求 | 需要跑最小 prompt 获取时 |

## Minimal modification points

- MCP base URL / port
- `prompts/get` 中的 prompt 名称和参数
- 调用前必须先完成 `/health` 检查

## Smoke validation

```bash
curl http://localhost:7421/health

curl -X POST http://localhost:7421/ \
  -H 'content-type: application/json' \
  --data @resources_list_request.json

curl -X POST http://localhost:7421/ \
  -H 'content-type: application/json' \
  --data @prompts_get_request.json
```

## ✍️ 操作规范

- 这是 starter asset，不是 canonical API 参考；完整语义仍回指 `docs/02-developers/03-api/66-mcp-resources-and-prompts.md`
- 生产关键场景仍必须保留 CLI/API/core fallback

## 🔗 依赖关系

- 入口文档：`docs/02-developers/03-api/66-mcp-resources-and-prompts.md`
- 回滚路径：`docs/03-operations/ecosystem-rollback-runbook.md`
- Readiness / proof：`docs/03-operations/ecosystem-governance-readiness.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate demos/examples/ecosystem/mcp_minimal/README.md
```

## 📚 文档位置

- 入口文档：`docs/02-developers/03-api/66-mcp-resources-and-prompts.md`
- 统一入口：`docs/01-users/03-guides/role-ecosystem-packaging.md`

## 🔄 如何更新本文件

- 请求样例变化时同步更新两个 JSON 文件
- smoke 命令变化时与 MCP 入口文档一起更新
