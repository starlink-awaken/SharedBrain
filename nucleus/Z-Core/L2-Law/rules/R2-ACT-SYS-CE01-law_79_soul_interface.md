---
Type: Law
Status: ACTIVE
Version: 1.0.0
Owner: @Prime
Layer: L2-Law
Constraint: [!!] Law 层文档定义系统行为规则，修改需要法律修订流程
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-law_79_soul_interface.md via Shadow Reasoning.'
Tags:
- governance
- law
- rule
---

# 🔌 Soul Interface — 角色接口标准



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

## 0. 形式化摘要 ≝

```logic
Interface(Agent) :
    Define Port ≝ {Input: Intent, Output: Artifacts, Feedback: Nectar}
    ∀ a ∈ Agent:
        Connect(a, System) ↔ Implements(a, Soul_Interface)
    □ (Interaction ⊢ Sovereignty_Encryption)
Constraint: "[!]" (Protocol_Fidelity)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!]** | **接口强制**: 严禁 Agent 绕过此接口直接读写主权核心。 | MANDATORY |
| **[!!]** | **载体隔离**: 灵魂（Role）与载体（Agent）必须物理分离，严禁载体持久化保留私人记忆。 | STRICTLY_PROHIBITED |

## 2. 接口定义
- **Part A (Identity)**: 声明 Trust Circle 级别。
- **Part B (Capability)**: 声明所承载的 GENE 片段。
- **Part C (Execution)**: 每一个 Action 必须附带 Causality ID。

---
*“接口是灵魂进入物质世界的门。”*
