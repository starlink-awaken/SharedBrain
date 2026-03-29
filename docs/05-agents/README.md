# 🤖 Agent 使用指南

SharedBrain 支持多 Agent 协作，本指南帮助您配置和使用各类 AI Agent。

---

## 🎯 支持的 Agent 类型

| Agent | 用途 | 配置路径 |
|-------|------|---------|
| **Claude** | 代码开发、架构设计 | `.claude/` |
| **Gemini** | 分析、研究 | `.gemini/` |
| **Kimi** | 代码审查、优化 | `.kiro/` |
| **OMC** | 监控、告警 | `.omc/` |
| **Serena** | 项目管理 | `.serena/` |
| **Sisyphus** | 任务规划 | `.sisyphus/` |

---

## 📚 文档导航

### 🚀 快速开始
适合首次配置 Agent：

| 文档 | 描述 | 阅读时间 |
|------|------|---------|
| [Agent 概述](01-getting-started/overview.md) | 了解 Agent 系统 | 5 min |
| [快速配置](01-getting-started/quick-setup.md) | 5 分钟配置第一个 Agent | 5 min |

### 📖 使用指南
各类 Agent 的详细使用说明：

| 文档 | 描述 | 适用场景 |
|------|------|---------|
| [Claude 使用指南](02-guides/claude-guide.md) | Claude 最佳实践 | 代码开发 |
| [Gemini 使用指南](02-guides/gemini-guide.md) | Gemini 配置与使用 | 分析研究 |
| [多 Agent 协作](02-guides/multi-agent.md) | Agent 间协作模式 | 复杂任务 |
| [Agent 选择指南](02-guides/agent-selection.md) | 如何选择合适的 Agent | 任务分配 |

### ⚙️ 配置参考
配置文件模板和示例：

| 文档 | 描述 |
|------|------|
| [Claude 配置](03-configs/claude-config.md) | `.claude/settings.local.json` |
| [Gemini 配置](03-configs/gemini-config.md) | `.gemini/settings.json` |
| [Serena 配置](03-configs/serena-config.md) | `.serena/project.yml` |
| [MCP 配置](03-configs/mcp-config.md) | MCP 工具配置 |

### 🤖 Agent 列表
系统中注册的 Agent：

| Agent | 角色 | 文档 |
|-------|------|------|
| @Prime | 架构师 | [prime.md](04-agents/prime.md) |
| @Builder | 开发者 | [builder.md](04-agents/builder.md) |
| @SRE | 运维工程师 | [sre.md](04-agents/sre.md) |
| @Researcher | 研究员 | [researcher.md](04-agents/researcher.md) |

---

## 🎯 快速问题定位

| 我想... | 查看 |
|--------|------|
| 了解 Agent 系统 | [Agent 概述](01-getting-started/overview.md) |
| 配置 Claude | [Claude 使用指南](02-guides/claude-guide.md) |
| 配置 Gemini | [Gemini 使用指南](02-guides/gemini-guide.md) |
| 多 Agent 协作 | [多 Agent 协作](02-guides/multi-agent.md) |
| 查看配置示例 | [配置参考](03-configs/) |

---

## 🔗 相关资源

- [CLI 指南](../01-users/03-guides/cli-guide.md) - 命令行操作
- [开发者文档](../02-developers/) - 开发指南
- [API 参考](../02-developers/03-api/) - 编程接口

---

*返回 [文档中心](../README.md)*
