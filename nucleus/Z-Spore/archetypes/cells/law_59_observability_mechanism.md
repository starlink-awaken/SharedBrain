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
Summary: 关于 R2-HER-SYS-CT01-law_59_observability_mechanism.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

> Meta-Mechanism Reference: data/organs/memory/05-docs/docs/knowledge/distilled/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Observabilitymechanism ≝ { ... }
```



# Observability Mechanism (M6)

## 1. Definition
The Observability Mechanism defines the standard for system visibility, monitoring, and diagnostics. It ensures that the system's internal state can be inferred from its external outputs.

## 2. Principles (L0 Derived)
- **Visibility is Security**: You cannot secure what you cannot see.
- **Telemetry First**: Design systems with observability as a first-class citizen.
- **Contextual Awareness**: Metrics must be linked to context (Trace/Log).

## 3. Requirements
1.  **Metrics**: Collect quantitative data on system performance and health.
2.  **Logs**: Record discrete events with structured context.
3.  **Traces**: Track request flows across system boundaries.
4.  **Alerting**: Proactive notification of anomalies.

## 4. Implementation Guidance
- Use `Telemetry-First Protocol` (L2) for implementation patterns.
- Integrate with `Argus` for external monitoring.

## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
