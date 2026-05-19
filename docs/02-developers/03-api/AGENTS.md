---
Type: DomainNavigator
Layer: L1
Domain: docs/02-developers/03-api
Status: ACTIVE
Updated: 2026-05-14
Authority: docs/02-developers/README.md
Keywords: [api, reference, openapi, capabilities]
---

# docs/02-developers/03-api/ — API Reference Navigator

## 🗺️ 位置与职责

该目录是开发者 API 文档的主入口，承载协议、接口、集成与 OpenAPI 规范说明。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `README.md` | API 文档总入口 | 首次进入 API 域 |
| `00-api-versioning-policy.md` | 版本策略 | 设计/变更版本策略时 |
| `60-openapi-guide.md` + `openapi.yaml` | OpenAPI 规范 | 对接自动化 API 工具链 |
| `60-bos-capabilities-catalog.md` | BOS 能力目录 | 查询能力接口总览 |
| `61-nks-api-reference.md` | NKS API | 知识检索/索引集成 |
| `62-worker-pool-scaling-guide.md` | Worker 扩缩容 | 调优执行容量 |
| `63-llm-provider-integration.md` | LLM 提供商集成 | 配置模型接入 |
| `64-tool-registry-and-tool-calling.md` | 工具注册与调用 | Tool-calling 接口集成 |
| `65-monitoring-and-observability.md` | 监控与观测 API | 接入指标/告警 |
| `66-mcp-resources-and-prompts.md` | MCP 资源与提示 | MCP 协议对接 |
| `67-memory-api-reference.md` | Memory API | 记忆层接口开发 |

## ✍️ 操作规范

- API 行为变更先更新策略/契约文档，再改调用示例。
- 文档中优先使用稳定接口路径与显式字段定义。
- 与 `openapi.yaml` 冲突时，先统一规范后再发布文档变更。

## 🔗 依赖关系

- 上级导航：`../README.md`
- 架构边界：`../../20-architecture/`
- 运行实现：`nucleus/Z-Microkernel/`、`organs/D-*/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/02-developers/03-api/AGENTS.md
.venv/bin/python -m pytest tests/unit/test_public_docs_quality.py -q
```

## 📚 文档位置

- 开发者总入口：`docs/02-developers/README.md`
- API 总入口：`docs/02-developers/03-api/README.md`

## 🔄 如何更新本文件

- 新增 API 文档时同步更新路由表。
- 目录结构变化时同步更新依赖关系与文档位置。
