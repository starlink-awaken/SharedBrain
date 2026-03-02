---
Type: Portal
Status: ACTIVE
Layer: L2
Class: Generic
Owner: '@Prime'
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Upstream: nucleus/Z-Core/L1-Intent/
Membrane:
  Protocol: Portal_Contract_v1
  Interfaces:
  - name: access_law
    desc: 访问系统治理法律和协议
  - name: submit_rfc
    desc: 提交 RFC 提案接口
  Constraints:
  - trigger: LAW_CHANGE
    action: REQUIRE_RFC_PROCESS
    desc: 法律变更需要 RFC 流程
Summary: 'L2-Law 入口 - 系统治理法律、行为标准与 RFC 提案'
Tags:
- portal
- law
- l2
- governance
- rfc
---

# L2-Law Portal

## 0. 形式化摘要 ≝

```logic
L2_Law ≝ { Protocols, Standards, RFC_Proposals }
Law(System) ≝ Governance_Rules ∧ Behavior_Standards
Evolution(Law) ⊢ through(RFC_Process)
Constraint: "[!]" (RFC_Driven_Evolution)
```

## 职责

L2-Law 是系统的**治理法律层**，包含：

- **协议** (Protocols): 系统运行的标准协议
- **标准** (Standards): 行为规范和质量标准
- **RFC 提案** (RFC Proposals): 提案驱动的演化机制

## 内容

- `rules/`: L2 层治理规则和协议
- RFC 提案通过 PDD (Proposal-Driven Development) 流程管理

## 访问控制

- **读取**: 所有 Agent 可读
- **提案**: 所有 Agent 可提交 RFC
- **批准**: 需要 @Prime 或授权 Agent 批准
- **执行**: 批准后自动或手动执行