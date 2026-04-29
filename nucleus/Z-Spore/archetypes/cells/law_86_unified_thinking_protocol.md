---
Type: Protocol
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
Summary: 关于 R2-HER-SYS-CT01-law_86_unified_thinking_protocol.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

> Meta-Mechanism Reference: data/organs/memory/05-docs/docs/knowledge/distilled/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Unifiedthinkingprotocol ≝ { ... }
```



# Unified Thinking Protocol (UTP)

## 1. Overview
The Unified Thinking Protocol (UTP) implements the Meta-Methodology Standard (M9). It provides a standardized 8-phase workflow for tackling complex problems and executing tasks.

## 2. Standard Reference (L1)
- **Standard**: `02-Law/03-standards/meta-methodology-standard.md`
- **Principles**: Thought Before Action, Rigorous Validation.

## 3. Workflow (The 8 Phases)

### P1: Problem Definition
- **Goal**: Clearly define the problem, scope, and success criteria.
- **Output**: Problem Statement.

### P2: Research
- **Goal**: Gather context, analyze existing solutions, and consult experts.
- **Output**: Research Report.

### P3: Alternative Analysis
- **Goal**: Propose at least 3 viable solutions and compare them.
- **Output**: Trade-off Matrix.

### P4: Solution Design
- **Goal**: Detail the chosen solution (Architecture, API, Data Flow).
- **Output**: Design Document (RFC/Spec).

### P5: Validation (The Gate)
- **Goal**: Stress-test the design before building.
- **Checklist**:
  - [ ] Adversarial Review (Red Team)
  - [ ] Multi-layer Consistency Check (L0-L4)
  - [ ] Recursive Deduction (Trace to First Principles)

### P6: Decision Request
- **Goal**: Get authorization to proceed.
- **Output**: Approval (from Divine/Human Realm).

### P7: Implementation
- **Goal**: Execute the plan.
- **Output**: Code, Artifacts, Deployed System.

### P8: Evaluation
- **Goal**: Review the outcome against original goals.
- **Output**: Retrospective Report.

## 4. Integration with NeuroFlow
This protocol serves as the logical basis for NeuroFlow Playbooks.
- `refactor-flow.yaml` implements a subset of UTP.
- `feature-flow.yaml` (planned) will implement the full UTP.

## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
