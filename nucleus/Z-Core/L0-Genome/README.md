---
Type: Portal
Status: ACTIVE
Layer: L0
Class: Gene
Owner: '@Prime'
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Upstream: nucleus/Z-Spore/
Membrane:
  Protocol: Portal_Contract_v1
  Interfaces:
  - name: access_genome
    desc: 访问系统基因组和公理
  Constraints:
  - trigger: WRITE_ATTEMPT
    action: BLOCK_UNLESS_PRIME
    desc: L0 层受最高级写保护
Summary: 'L0-Genome 入口 - 系统基因组，包含所有 L0 公理和元规则'
Tags:
- portal
- genome
- l0
- axiom
---

# L0-Genome Portal

## 0. 形式化摘要 ≝

```logic
L0_Genome ≝ { Axioms, Meta_Rules, Physical_Laws }
Authority(L0) ≝ ABSOLUTE ∧ IMMUTABLE
Access(L0) ⊢ requires(@Prime.permission)
Constraint: "[!!]" (Sacred_Protection)
```

## 职责

L0-Genome 是系统的**绝对公理层**，包含：

- **核心公理** (Axioms): 定义系统存在的基本规则
- **元规则** (Meta-Rules): 约束所有其他规则的规则
- **物理法则** (Physical Laws): 不可违背的运行时约束

## 内容

- `rules/`: L0 层元规则和物理法则
- 所有 L0 公理通过 `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-*` 定义

## 访问控制

- **读取**: 所有 Agent 可读
- **写入**: 仅 @Prime 可写
- **修改**: 需要通过 RFC 流程并经 @Prime 批准