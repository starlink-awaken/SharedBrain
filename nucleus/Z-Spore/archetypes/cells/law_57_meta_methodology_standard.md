---
Type: Standard
Status: ACTIVE
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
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
Summary: 关于 R2-HER-SYS-CT01-law_57_meta_methodology_standard.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

> Meta-Mechanism Reference: data/organs/memory/05-docs/docs/knowledge/distilled/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Metamethodologystandard ≝ { ... }
```



# Meta-Methodology Standard (M9)

## 1. Definition
The Meta-Methodology Standard defines the universal framework for problem-solving and task execution within SharedBrain. It ensures that all actions are grounded in rigorous thought, validation, and strategic alignment.

## 2. Principles (L0 Derived)
- **Thought Before Action**: No execution without a defined plan.
- **Rigorous Validation**: Solutions must withstand adversarial review.
- **Recursive Deduction**: Every decision must be traceable back to first principles (L0/L-1).
- **Holistic View**: Consider the system as a whole, not just the local component.

## 3. Requirements
1.  **Phased Execution**: All non-trivial tasks must follow the standard lifecycle (Define -> Research -> Design -> Validate -> Decide -> Execute -> Evaluate).
2.  **Mandatory Validation**: The "Validation" phase (P5) is a hard gate. No implementation without passing validation.
3.  **Documentation**: Every phase must produce specific artifacts (documents, diagrams, code).
4.  **Alignment**: All solutions must align with the Grand Unification Protocol (GUP).

## 4. Implementation Guidance
- Use `Unified Thinking Protocol` (L2) for the specific workflow.
- Integrate with `NeuroFlow` to automate the process steps.

## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
