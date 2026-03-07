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
Summary: 关于 R2-HER-SYS-CT01-law_19_amendments.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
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

# 📜 Constitution Amendments Log

**Authority**: [ratification-checklist.md](./Drafts/ratification-checklist.md)
**Maintainer**: @Keeper

This document logs all **ratified** and **enacted** amendments to the Constitution.

---

## Active Amendments (已生效修正案)

### 1. Amendment 01: Law Commission

- **Status**: **ACTIVE**
- **Date**: 2026-02-11
- **Author**: @Keeper
- **File**: _(已归档)_
- **Summary**: Establishes the **Law Commission** and the **Hybrid Legal System** (Case Law + Constitution). Mandates quarterly Constitutional Conventions.

### 2. Amendment 02: Shadow Interrogator

- **Status**: **ACTIVE**
- **Date**: 2026-02-11
- **Author**: @Devil
- **File**: _(已归档)_
- **Summary**: Establishes the **Shadow Interrogator (Adversarial Mode)** for implicit knowledge harvesting. Defines "Escape Hatch" and protocols for non-compliant user behavior.

### 3. Amendment 03: Agent Governance Framework

- **Status**: **ACTIVE**
- **Date**: 2026-02-11
- **Enactment Date**: 2026-02-11
- **Author**: @Keeper
- **File**: [amendment-03-agent-governance.md](./amendment-03-agent-governance.md)
- **Summary**: Establishes the **Agent Governance Framework**.
  - Defines Agent Roles (Core, Governance, Temporary).
  - Extends **@Keeper** to include Governance & Arbitration duties.
  - Formalizes the **RFC Process** and **Directory Structure** (`04-Action/02-executives/`).

---

## Pending Ratification (待批准)

- _(None)_

---

_Last Updated: 2026-02-11 by @Keeper_
