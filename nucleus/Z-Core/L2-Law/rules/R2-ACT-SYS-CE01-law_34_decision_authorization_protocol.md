---
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Archetype_Source: Z-Spore/archetypes/cells/law_34_decision_authorization_protocol.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-law_34_decision_authorization_protocol.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
---

> Meta-Mechanism Reference: 05-Memory/05-knowledge/distilled/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Decisionauthorizationprotocol ≝ { ... }
```



# Decision Authorization Protocol (DAP)

## 1. Overview
The Decision Authorization Protocol (DAP) implements the Decision Transparency Standard (M10). It defines the specific Role Authority Matrix and Decision Chain for SharedBrain.

## 2. Standard Reference (L1)
- **Standard**: `02-Law/03-standards/decision-transparency.md`
- **Principles**: Explicit Authority, Subsidiarity.

## 3. Role Authority Matrix

| Role | L-2 | L-1 | L0 | L1 | L2 | L3 | L4 | Decision Type |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **@Prime** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | **Final** (Existential) |
| **@Board** | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ | ✓ | **Strategic** (Direction) |
| **@GM** | ✗ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | **Governance** (Rules) |
| **@Keeper** | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ | **Operational** (Daily) |
| **@Worker-Codex** | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ | **Execution** (Impl) |
| **@Worker** | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ | **Task** (Action) |

## 4. Decision Chain

1.  **Task Decision**: @Worker decides -> Logs in Task.
2.  **Execution Decision**: @Worker-Codex decides -> Logs in PR/Commit.
3.  **Operational Decision**: @Keeper decides -> Logs in Bulletin.
4.  **Governance Decision**: RFC Process -> @GM Approves -> Standard.
5.  **Strategic Decision**: @Board Review -> Majority Vote -> Strategy.
6.  **Final Decision**: @Prime Decree -> Axiom.

## 5. Escalation Rules

| Condition | Escalation Path |
| :--- | :--- |
| **Timeout (>48h)** | -> Next Level Up |
| **Disagreement** | -> Next Level Up |
| **Cross-Layer** | -> Highest Common Authority |
| **Emergency** | -> @Prime (God Mode) |

## 6. Override Protocol
In emergency situations (System Collapse, Security Breach):
1.  **Trigger**: @Prime or @Board (Unanimous).
2.  **Action**: Suspend normal protocols.
3.  **Record**: Log "Override Event" in `05-Memory/02-state/bulletin.md`.
4.  **Restore**: Return to normal state ASAP.

## 元机制族引用

- 元机制族引用：`05-Memory/05-knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`