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
Summary: 关于 R2-HER-SYS-CT01-law_71_resilience_protocol.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

> Meta-Mechanism Reference: data/organs/memory/05-docs/docs/knowledge/distilled/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Resilienceprotocol ≝ { ... }
```



# Resilience Protocol (RP)

## 1. Overview
The Resilience Protocol defines the mechanisms for system stability, error handling, and recovery. It ensures that SharedBrain can withstand failures and degrade gracefully.

## 2. Standard Reference (L1)
- **Standard**: `02-Law/03-standards/meta-methodology-standard.md` (Validation)
- **Principles**: Anti-Fragility, Graceful Degradation, Fail Fast.

## 3. Error Handling Strategy

### 3.1 Error Classification
| Level | Type | Description | Action |
| :--- | :--- | :--- | :--- |
| **L1** | **Transient** | Temporary glitch (Network, Timeout). | Retry with Backoff. |
| **L2** | **Logic** | Code bug or invalid input. | Fail, Log, Alert. |
| **L3** | **System** | Component failure (DB down). | Circuit Break, Degrade. |
| **L4** | **Critical** | Data corruption, Security breach. | Emergency Stop (Panic). |

### 3.2 Retry Policy
- **Algorithm**: Exponential Backoff with Jitter.
- **Max Retries**: Default 3.
- **Scope**: Only for Idempotent operations (GET, PUT).

## 4. Circuit Breaker Pattern
- **State**: Closed (Normal) -> Open (Failed) -> Half-Open (Testing).
- **Threshold**: 5 failures in 10 seconds.
- **Recovery**: Try 1 request after 30 seconds.

## 5. Recovery Procedures
1.  **State Recovery**: Reload from last valid Checkpoint (NeuroFlow).
2.  **Data Recovery**: Restore from Backup (Mnemosyne).
3.  **Self-Healing**: CapabilityMesh attempts to fix configuration/code.

## 6. Implementation Guidance
- Use `tenacity` (Python) or similar libraries for retries.
- Implement global exception handlers in `Cortex`.

## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
