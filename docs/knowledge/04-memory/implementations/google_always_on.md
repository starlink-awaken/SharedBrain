---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Google Always-On Memory Agent: 解决AI Agent"健忘"问题

链接: https://zhuanlan.zhihu.com/p/2014105980577817185

## 核心问题

> Agent 很聪明，但很健忘

你和它聊了很多事情，但只要会话结束，它基本就忘得差不多了。

这是当前 AI Agent 的一个**结构性问题**。

## 现有方案的局限性

### 1. 上下文窗口 (Context Window)
- 只是短期记忆
- 对话变长，旧信息就被挤掉

### 2. RAG + Vector Database
- 可以存储知识
- 但是**被动记忆**：只有用户查询时才被检索
- **AI并不会主动"思考"它存储的信息**

## Always-On Memory Agent 的核心思想

> 让 AI 的记忆系统 24 小时持续运行

这个 Agent 不是在用户提问时才工作，而是像后台服务一样一直运行。

## 三层架构

### 第一层：信息摄取 (Ingest)

Agent 持续读取各种数据：
- 文本、图片、音频、视频、PDF

自动提取结构化信息：
- 摘要
- 关键实体
- 主题
- 重要程度

**示例**:
```
输入: "Anthropic 报告显示 Claude 62% 的使用场景是代码相关"
输出:
- Summary: Claude usage is 62% code-related
- Entities: Anthropic, Claude
- Topics: AI, coding, agents
- Importance: 0.8
```

写入长期记忆数据库。

### 第二层：记忆整理 (Consolidate) ⭐

这是这个项目**最有意思**的部分。

Agent 定期（默认每30分钟）运行 **Consolidate Agent**，做类似人类大脑"睡眠整理记忆"的事情：
- 复盘已有记忆
- 找出它们之间的联系
- 合并相似信息
- 生成新的洞察

**示例**:
```
Memory 1: AI Agents 增长很快，但可靠性是问题
Memory 2: 公司 Q1 目标是降低推理成本 40%
Memory 3: 当前 LLM memory 方案都有缺陷

Consolidation 后的新洞察:
"下一代 AI 工具的关键瓶颈，是从静态 RAG 转向动态记忆系统"
```

> 我们并不是简单"存储记忆"，而是在不断重组记忆

### 第三层：查询 (Query)

当用户提问时，Agent 读取：
- 原始 memory
- consolidation insight

然后综合回答问题，并引用对应 memory 作为来源。

## 一个关键点：没有使用 Vector Database

这个项目**完全没有使用 Vector Database**。

### 传统 RAG 流程
```
Query → Embedding → Vector Search → LLM
```

### Always-On Memory Agent 流程
```
信息输入 → LLM理解 → 结构化记忆 → 定期整理 → 回答问题
```

> 让 LLM 本身成为记忆管理器

这种方式更接近人类的记忆机制。

## 为什么这个方向很重要

### 核心趋势

> Agent 的核心能力正在从"对话"变成"长期记忆"

未来真正有价值的 Agent：
- 不是"会聊天的模型"
- 而是**拥有持续记忆的 AI 系统**

### AI 助手的进化

**ChatGPT**: 一次性对话
**未来 Agent**: 长期共存的助手

你的 AI 助手会记住：
- 你的习惯
- 你的项目
- 你的思考方式
- 你的长期目标

### 新的基础设施层

```
Application
    ↓
Agent Runtime
    ↓
Agent Memory ← 新的爆发点
    ↓
Storage
    ↓
Compute
```

过去几年主要做：
- GPU Infrastructure
- Model Infrastructure
- Inference Infrastructure

接下来很可能爆发：**Memory Infrastructure for Agents**

## Always-On AI

如果未来每个人都有自己的 AI Agent：
- 持续运行
- 持续学习
- 持续记忆

我们可能会看到一种新的软件形态：**Always-On AI**

## 系统架构突破

> AI Agent 的真正突破，很可能不在模型本身，而在系统架构

关键领域：
- 长期记忆
- Agent orchestration
- 多 Agent 协作
- 持续学习

## 结论

> AI 不只是回答问题，而是持续思考

**GitHub 仓库**:
https://github.com/GoogleCloudPlatform/generative-ai/tree/main/gemini/agents/always-on-memory-agent

---

**作者**: Jimmy Song
**发布时间**: 2026-03-08
**标签**: #Agent #记忆 #Google #AlwaysOn #系统架构
**收集时间**: 2026-03-25
