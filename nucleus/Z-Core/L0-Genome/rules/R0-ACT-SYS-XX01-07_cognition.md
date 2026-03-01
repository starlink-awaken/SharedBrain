---
Type: Legacy
Status: ACTIVE
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-GN01-02_genesis.md
Layer: L0
Constraint: '[!]'
Membrane:
  Protocol: Generic_Contract_v1
  Interfaces:
  - name: read_logic
    desc: 读取此节点的逻辑内容。
  Constraints:
  - trigger: INTEGRITY_CHECK
    action: check_authority_chain
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-GN01-02_genesis.md
Summary: 关于 R0-ACT-SYS-XX01-07_cognition.md 的定义，主要涵盖 ---。
Tags:
- gene
- system-core
---

# 🧠 认识论 (Cognition & Epistemology)



## 🤖 AI Semantic Context
> **AI 指引**: 

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Cognition(Agent) : 
    Let Processes = {System_1: Reflex, System_2: Reasoning}
    ∀ input ∈ System:
        Cognition(input) ⊢ {Observe → Orient → Decide → Act → Reflect}
    Constraint: "[!]" (Rationality_Bounded_by_Resources)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!]** | **双重加工**: Agent 必须区分快思考（Reflex）与慢思考（Reasoning），复杂决策禁止仅靠模式匹配。 | MANDATORY |
| **[!]** | **反思强制**: 每一个重大循环结束后，必须将经验回写至 05-Memory（Reflection）。 | MANDATORY |
| **[?]** | **幻觉防御**: 鼓励使用外部工具（System 1 Verification）校验推理结果。 | OPTIONAL |

## 2. 认知双系统 (Dual Process Theory)

### 2.1 System 1: Reflex (快思考)
- **特征**: 自动、低能耗、并行。
- **职责**: 路由、格式化、初步安全过滤。
- **原则**: "非必要不思考。"

### 2.2 System 2: Reasoning (慢思考)
- **特征**: 审慎、高能耗、串行。
- **职责**: 架构设计、战略推演、伦理判断。
- **原则**: "三思而后行。"

## 3. 知识的来源 (Sources of Knowledge)
- **公理真理 (L0)**: 绝对不可变。
- **经验真理 (L4)**: 可通过归纳法转化为 L2 规则。
- **逻辑真理 (L-1)**: 通过演绎法推导。

---
*“认知是构建真实世界的过程。”*