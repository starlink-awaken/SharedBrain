---
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Archetype_Source: Z-Spore/archetypes/cells/law_32_contract.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-law_32_contract.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
---

---


## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


**Status**: ACTIVE
**Version**: v1.0
**Created**: 2026-02-13
**Authority**: RFC_Three_Realms_Architecture v2.0 §8
**Layer**: Ring 2 — 核心协议
**Protected**: Ring 2

# Protocols Directory Contract

## 1. 定义 (Definition)
本目录存放 SharedBrain 系统的核心协议文档。协议是对系统"动态交互"的定义，描述"怎么做" (How) 和 "如何交互" (Interaction)。

## 2. 约束 (Constraints)

### 2.1 命名规范
- 文件名必须使用 `PascalCase` (大驼峰命名法)。
- 必须以 `.md` 结尾。

### 2.2 元数据 (Metadata)
所有协议文档必须包含以下元数据：
- `Status`: [DRAFT, ACTIVE, DEPRECATED]
- `Version`: 版本号
- `Participants`: 参与角色

### 2.3 内容结构 (Content Structure)
文档正文 **必须包含 (Must include)** 以下章节：
- **目的 (Purpose, 设计哲学)**: 明确协议解决什么问题。
- **流程 (Process, 通信频道, 执行流程, 协议流程, 对抗式提取)**: 具体的执行步骤 (通常包含时序图或步骤列表)。
- **消息格式 (Message Format, 频道格式, 消息类型与格式, 调研报告标准结构, 输出格式, 输出产物, 产出物, 知识刻蚀模板)**: 如果涉及通信，必须定义消息结构。

## 3. 变更控制
- 修改本目录下的 ACTIVE 文档需要通过 RFC 流程。