---
Type: DomainNavigator
Status: ACTIVE
Layer: L1
Domain: docs/developers
Updated: 2026-05-16
Authority: docs/AGENTS.md
---
# 💻 开发者文档

面向开发者的技术文档，包含架构设计、API 参考、开发指南等。

---

## 🗺️ 位置与职责

本页是 SharedBrain 的开发者入口，负责把研发人员路由到架构、API、贡献规范和扩展开发等当前有效文档。

## Route class

- **Truth / Canonical**: this page is the active developer route.
- **Process / In Flight**: `docs/25-implementation/`, `docs/99-internal/`, `docs/superpowers/`.
- **History / Compatibility**: `docs/archive/`, older proposal and beta material.

## Canonical Source Map

| Topic | Canonical route | Supporting route | Historical / process route |
|---|---|---|---|
| Product | [../01-users/README.md](../01-users/README.md) | [../../README.md](../../README.md) | `docs/99-internal/`, `docs/archive/` |
| Architecture | [../20-architecture/README.md](../20-architecture/README.md) | [../../ARCHITECTURE.md](../../ARCHITECTURE.md) | `docs/archive/`, `docs/99-internal/` |
| Operations | [../03-operations/README.md](../03-operations/README.md) | [../03-operations/runbook.md](../03-operations/runbook.md) | `docs/40-operations/` |
| FAQ | [../01-users/04-faq/faq.md](../01-users/04-faq/faq.md) | [../01-users/README.md](../01-users/README.md) | `docs/beta/`, `docs/archive/` |
| Governance / truth | [../04-releases/README.md](../04-releases/README.md) | [../04-releases/_truth/](../04-releases/_truth/) | `docs/25-implementation/`, `docs/99-internal/` |

## Role entry

- **Developer**: this page -> [架构概览](02-architecture/README.md) -> [API 参考](03-api/README.md)  
  Evidence: `analysis/wave5_evidence/S03_bos_uri_cross_domain.log`
  Proof status: available
- **Governance owner**: [../04-releases/README.md](../04-releases/README.md) -> [../04-releases/_truth/](../04-releases/_truth/)  
  Evidence: `analysis/wave5_evidence/S04_governance_flow.log`
  Proof status: available

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| [01-contributing/03-contributing.md](01-contributing/03-contributing.md) | 贡献规范 | 准备修改仓库时 |
| [02-architecture/README.md](02-architecture/README.md) | 开发者视角架构入口 | 需要理解模块边界时 |
| [03-api/README.md](03-api/README.md) | API 与集成入口 | 需要对接接口时 |
| [04-plugin-dev/extension-dev.md](04-plugin-dev/extension-dev.md) | 扩展开发入口 | 需要做插件或扩展时 |
| [05-reference/51-developer-guide.md](05-reference/51-developer-guide.md) | 开发规范与工具参考 | 需要查规范时 |

## 📚 文档导航

### 🤝 贡献指南
如何参与项目开发：

| 文档 | 描述 |
|------|------|
| [贡献指南](01-contributing/03-contributing.md) | 如何贡献代码 |
| [行为准则](01-contributing/04-code-of-conduct.md) | 社区规范 |

### 🏗️ 架构设计
系统架构核心文档：

| 文档 | 描述 | 层级 |
|------|------|------|
| [系统架构概览](02-architecture/README.md) | 架构总览入口 | L1 |
| [B-OS 核心架构](02-architecture/bos-core.md) | 核心设计 | L0 |
| [功能架构](02-architecture/functional.md) | 功能边界与组织 | L2 |
| [简化架构说明](05-reference/53-architecture-simplified.md) | 快速了解架构 | 入门 |

### 🔌 API 参考
接口文档和集成指南：

| 文档 | 描述 |
|------|------|
| [API 版本策略](03-api/00-api-versioning-policy.md) | 版本管理 |
| [BOS 能力目录](03-api/60-bos-capabilities-catalog.md) | 系统能力 |
| [NKS API 参考](03-api/61-nks-api-reference.md) | 知识服务 API |
| [工作池扩缩容](03-api/62-worker-pool-scaling-guide.md) | Worker 管理 |
| [LLM 提供商集成](03-api/63-llm-provider-integration.md) | LLM 配置 |
| [工具注册与调用](03-api/64-tool-registry-and-tool-calling.md) | 工具系统 |
| [监控与可观测性](03-api/65-monitoring-and-observability.md) | 监控接口 |
| [MCP 资源与提示](03-api/66-mcp-resources-and-prompts.md) | MCP 协议 |
| [内存 API 参考](03-api/67-memory-api-reference.md) | 内存管理 |
| [OpenAPI 规范](03-api/openapi.yaml) | OpenAPI 定义 |

### 🔧 插件开发
扩展和插件开发：

| 文档 | 描述 |
|------|------|
| [插件迁移指南](04-plugin-dev/plugin-migration.md) | 迁移旧插件 |
| [扩展开发](04-plugin-dev/extension-dev.md) | 新扩展开发 |

### 📖 参考文档
开发工具和参考：

| 文档 | 描述 |
|------|------|
| [开发者指南](05-reference/51-developer-guide.md) | 开发规范 |
| [开发工具目录](05-reference/52-devtools-catalog.md) | 工具介绍 |

---

## 🎯 快速问题定位

| 我想... | 查看 |
|--------|------|
| 了解系统架构 | [架构概览](02-architecture/README.md) |
| 查看 API 文档 | [API 参考](03-api/README.md) |
| 开发插件 | 插件开发 |
| 贡献代码 | [贡献指南](01-contributing/03-contributing.md) |

## ✍️ 操作规范

- 架构和 API 的 canonical route 以本页链接为准，不从 process 文档反向充当入口。
- 插件、扩展、MCP 等增长带能力需要显式回指治理真值。
- 本页只做导航，不复制长篇实现说明。

## 🔗 依赖关系

- 上级入口：`docs/README.md`
- 架构总入口：`../20-architecture/README.md`
- 用户入口：`../01-users/README.md`
- 治理入口：`../04-releases/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/02-developers/README.md
python3 -m pytest tests/unit/test_docs_role_entry_routing.py -q --tb=no
```

## 📚 文档位置

- contribute：`docs/02-developers/01-contributing/`
- architecture：`docs/02-developers/02-architecture/`
- api：`docs/02-developers/03-api/`
- plugin dev：`docs/02-developers/04-plugin-dev/`
- reference：`docs/02-developers/05-reference/`

## 🔄 如何更新本文件

- 新增开发者主入口时更新路由表。
- 架构/API canonical route 变化时同步更新 source map。
- 修改后运行结构校验和 role-entry 测试。

---

*返回 [文档中心](/docs/README.md)*
