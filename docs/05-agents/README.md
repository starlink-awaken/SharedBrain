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
> ⚠️ **Under Construction** — 详细使用指南暂未完成，预计在下个版本提供。

| 文档 | 描述 | 适用场景 |
|------|------|---------|
| Claude 使用指南 | Claude 最佳实践 | 代码开发 |
| Gemini 使用指南 | Gemini 配置与使用 | 分析研究 |
| 多 Agent 协作 | Agent 间协作模式 | 复杂任务 |
| Agent 选择指南 | 如何选择合适的 Agent | 任务分配 |

### ⚙️ 配置参考
> ⚠️ **Under Construction** — 详细配置参考暂未完成，预计在下个版本提供。

| 文档 | 描述 |
|------|------|
| Claude 配置 | `.claude/settings.local.json` |
| Gemini 配置 | `.gemini/settings.json` |
| Serena 配置 | `.serena/project.yml` |
| MCP 配置 | MCP 工具配置 |

### 🤖 Agent 列表
> ⚠️ **Under Construction** — Agent 详细文档暂未实现。

| Agent | 角色 | 文档 |
|-------|------|------|
| @Prime | 架构师 | `TODO: implement` |
| @Builder | 开发者 | `TODO: implement` |
| @SRE | 运维工程师 | `TODO: implement` |
| @Researcher | 研究员 | `TODO: implement` |

---

## 🎯 快速问题定位

| 我想... | 查看 |
|--------|------|
| 了解 Agent 系统 | [Agent 概述](01-getting-started/overview.md) |
| 配置 Claude | [快速配置](01-getting-started/quick-setup.md) |
| 配置 Gemini | [快速配置](01-getting-started/quick-setup.md) |
| 多 Agent 协作 | 详见 Agent 概述（即将推出） |
| 查看配置示例 | [开发者文档](../../02-developers/README.md) |

---

## 🔗 相关资源

- [CLI 指南](../01-users/03-guides/cli-guide.md) - 命令行操作
- [开发者文档](../02-developers/) - 开发指南
- [API 参考](../02-developers/03-api/) - 编程接口

---

*返回 [文档中心](../README.md)*
