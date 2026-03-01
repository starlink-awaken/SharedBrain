---
Type: Standard
Status: ACTIVE
Authority: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Layer: L2
Constraint: '[!]'
Protection: SACRED
Membrane:
  Protocol: Constitutional_Contract_v1
  Interfaces:
  - name: query_rights
    desc: 查询 Agent 在此法框架下的权限边界。
  Constraints:
  - trigger: SENSITIVE_OP
    action: InquisitionEngine.check_authority
    desc: 敏感操作必须匹配宪法授权。
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_79_soul_interface.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

# 🔌 Soul Interface — 角色接口标准



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

## 0. 形式化摘要 (Formalism Summary) ≝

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