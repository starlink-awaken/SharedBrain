---
Type: DomainNavigator
Layer: L1
Domain: docs/api
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/AGENTS.md
Keywords: [api, reference, openapi, capabilities]
Summary: API reference navigator for BOS capabilities, OpenAPI, memory, tools, and monitoring interfaces.
---

# 🔌 docs/02-developers/03-api/ — API Reference

## 🗺️ 位置与职责

> `docs/02-developers/03-api/` 存放对外 API、能力目录和接口参考文档。

## Ecosystem productization docs

> **Runtime core default path**: `CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`  
> Plugin, MCP, and federation are ecosystem growth surfaces — not runtime core. Use these canonical docs to understand the default route, when to fail closed, and how to roll back.

| Doc | Who uses it | Answers |
|---|---|---|
| [ecosystem-productization-profile.md](../03-operations/ecosystem-productization-profile.md) | Builder, operator, governance | What is the default route? What are the minimum supported journeys? |
| [ecosystem-rollback-runbook.md](../03-operations/ecosystem-rollback-runbook.md) | Operator, on-call | When do we fail closed? Where is the rollback path? |
| [ecosystem-governance-readiness.md](../03-operations/ecosystem-governance-readiness.md) | Governance owner | Who approves promotion? What evidence is required? |

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | API 总入口 | 首次进入 API 目录 |
| `00-api-versioning-policy.md` | API 版本策略 | 版本管理 |
| `60-bos-capabilities-catalog.md` | 能力目录 | BOS 能力 |
| `60-openapi-guide.md` | OpenAPI 指南 | API 规范 |
| `61-nks-api-reference.md` | NKS API | 语义存储接口 |
| `62-worker-pool-scaling-guide.md` | Worker 扩缩容 | 扩缩容指南 |
| `63-llm-provider-integration.md` | LLM 集成 | LLM 接口 |
| `64-tool-registry-and-tool-calling.md` | 工具注册 | 工具调用 |
| `65-monitoring-and-observability.md` | 监控可观测 | 监控 API |
| `66-mcp-resources-and-prompts.md` | MCP 资源 | MCP 接口 |
| `67-memory-api-reference.md` | Memory API | 内存接口 |
| `cognitive-functions.md` | 认知功能 | 功能接口 |
| `reputation-system.md` | 信誉系统 | 信誉接口 |
| `openapi.yaml` | OpenAPI 定义 | 规范文件 |

## ✍️ 操作规范

- 受测试保护的接口目录需要保持章节标题稳定
- 接口参考与实现代码必须保持术语一致
- 版本策略优先于文档中的临时约定

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 架构入口：`../02-architecture/README.md`
- 用户指南：`../../30-user-guides/README.md`
- 参考资料：`../05-reference/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/60-api/README.md
```

## 📚 文档位置

- [60-bos-capabilities-catalog.md](60-bos-capabilities-catalog.md) — 能力目录
- [60-openapi-guide.md](60-openapi-guide.md) — OpenAPI 指南
- [61-nks-api-reference.md](61-nks-api-reference.md) — NKS API
- [67-memory-api-reference.md](67-memory-api-reference.md) — Memory API

## 🔄 如何更新本文件

- 新增 API 或能力目录时更新路由表
- 接口变动时同步 `openapi.yaml`
- 每次修改后更新 `Updated:` 字段
