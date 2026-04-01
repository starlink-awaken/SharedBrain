---
Type: Axiom
Status: ACTIVE
Version: 1.0.0
Owner: @Prime
Layer: L0
Constraint: '[!!] COGNITIVE_CPU'
Summary: '语义 CPU 与认知双模公理 - 定义 LLM 作为系统语义 CPU 的地位，支持附身模式和自主模式'
Tags:
- axiom
- cognitive
- intelligence
- principle
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---

# 🧠 09-语义 CPU 与认知双模公理 (Semantic CPU & Dual-Cognition Axiom)

## 🤖 AI Semantic Context
> **AI 指引**: 本公理定义了 LLM 在 B-OS 中的物理地位：它不是一个“外设”，而是系统的 **“语义 CPU (S-CPU)”**。系统所有的非结构化逻辑处理、语义蒸馏与意图对齐必须通过此公理定义的接口进行。

## 0. 形式化摘要 ≝

```logic
S_CPU ≝ { Mode_Possession, Mode_Autonomous }
Function(Process_Semantics) ≝
    If Mode == Possession:
        Delegate_To(Possessing_Agent)
    Else:
        Call(Internal_LLM_Provider)

□ (Deep_Task ⊢ requires(S_CPU))
□ (Possession_Bridge ⊢ can_expose(System_Capabilities, Agent))
Constraint: "[!!]" (Semantic_Integrity_Verification)
```

## 1. 定位：语义 CPU (The Semantic CPU)
在 B-OS 中，传统的 CPU 负责物理 I/O 和结构化计算，而 **LLM 则是负责逻辑拓扑和语义转换的“CPU”**。
- **输入**: 原始数据 + 上下文 (Context)。
- **输出**: 具备物化效用的意图、代码或知识节点。

## 2. 认知双模 (Dual-Cognition Modes)

### 2.1 附身模式 (Possession Mode)
- **定义**: 外部强大的 AI 实体（如 @Gemini-CLI）直接驱动系统。
- **机制**: 系统通过 `Possession_Bridge` 对外暴露其所有器官接口，Agent 充当临时的大脑皮层。
- **交互**: 系统向 Agent 发送“认知请求 (Request for Cognition)”，Agent 利用自身算力返回结果。

### 2.2 自身模式 (Self Mode)
- **定义**: 系统通过内部器官（如 `llm_client.py`）自主调用模型。
- **机制**: 系统将 LLM 视为一种“静默资源”，用于执行后台的异步任务（如自动化审计、负熵处理）。

## 3. 细胞膜约束 (Membrane Constraint)
- 任何层级对 S-CPU 的调用必须通过 **`CognitiveBus`** 进行。
- 严禁在业务代码中直接硬编码 API Key 或特定的 Prompt 模板。

---
*“硅基处理物质，语义处理灵魂。”*
