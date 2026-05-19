---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 🤖 Agent 概述

SharedBrain 支持多 AI Agent 协作，每个 Agent 有其专长领域。

---

## 🎯 什么是 Agent？

Agent 是具备特定能力的 AI 助手，能够：
- 理解自然语言指令
- 执行特定任务
- 与其他 Agent 协作
- 访问项目上下文

---

## 🏗️ Agent 架构

```
┌─────────────────────────────────────────┐
│           SharedBrain B-OS              │
├─────────────────────────────────────────┤
│  ┌─────────┐ ┌─────────┐ ┌─────────┐   │
│  │ Claude  │ │ Gemini  │ │  Kimi   │   │
│  │(@Prime) │ │(@Research│ │(@Builder│   │
│  └────┬────┘ └────┬────┘ └────┬────┘   │
│       └───────────┼───────────┘         │
│                   ▼                     │
│         ┌─────────────────┐             │
│         │  Agent Router   │             │
│         └─────────────────┘             │
└─────────────────────────────────────────┘
```

---

## 📋 Agent 类型

### 内置 Agent

| Agent | 提供商 | 专长 | 触发方式 |
|-------|--------|------|---------|
| @Prime | Claude | 架构设计、决策 | `@Prime` |
| @Builder | Claude | 代码开发 | `@Builder` |
| @SRE | Claude | 运维、部署 | `@SRE` |
| @Researcher | Gemini | 研究、分析 | `@Researcher` |

### 工具 Agent

| Agent | 用途 | 目录 |
|-------|------|------|
| OMC | 监控告警 | `.omc/` |
| Serena | 项目管理 | `.serena/` |
| Sisyphus | 任务规划 | `.sisyphus/` |

---

## 🚀 开始使用

1. **选择 Agent** - 根据任务选择合适的 Agent
2. **配置环境** - 设置 API Key 和偏好
3. **开始对话** - 使用 `@AgentName` 触发

---

*返回 [Agent 指南](../README.md)*
