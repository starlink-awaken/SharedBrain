---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L2
Summary: Architecture strategy for restructuring and distilling the rule layer.
Tags:
- architecture
- rules
- restructuring
- governance
---

## 0. 形式化摘要 ≝

```logic
Document(RuleLayerRestructuring) :
    Define(Goal)    : 说明如何收敛规则爆炸并蒸馏为更可执行的治理层结构
    Define(Scope)   : rule explosion、冗余治理文件、蒸馏策略与合规延迟问题
□ (Rule_Restructuring_Clear ↔ Readers_can_reason_about_how_rule_complexity_should_be_reduced)
Constraint: "[!!] Rule restructuring docs must preserve authority semantics while simplifying rule surface area"
```

## �� AI Semantic Context

> **AI 指引**: 当任务涉及规则层瘦身、治理文件去冗余或 compliance latency 时，参考本页。
>
> **使用时机**:
> 1. 分析规则层复杂度问题时
> 2. 设计 rule distillation / restructuring 路线时
>
> **禁止行为**:
> - 不要把规则收敛理解为降低治理强度或绕过权威链

# Rule Layer Restructuring & Distillation

## 1. Current State Assessment
The `nucleus/Z-Core/L2-Law/rules/` directory contains 180+ files with significant redundancy between `R2-ACT` and `R2-HER` prefixes. This "Rule Explosion" causes cognitive overhead for agents and latency in compliance checks.

## 2. Restructured Hierarchy

### 2.1 The "Constitution" (L0-L1)
Remains in `Z-Spore/dna` as the immutable genetic base.

### 2.2 Functional Protocols (L2-Distilled)
Rules will be grouped into 5 Major Protocols:

1. **Symphony Collective Protocol**: Consolidates all execution, orchestration, and merging laws.
2. **Metabolic Integrity Protocol**: Consolidates EU ledger, taxation, and resource management laws.
3. **Immune Defense Protocol**: Consolidates RBAC, sandboxing, and audit laws.
4. **Holographic Memory Protocol**: Consolidates persistence, indexing, and context laws.
5. **System Evolution Protocol**: Consolidates mutation, genesis, and deprecation laws.

## 3. Implementation Workflow

### Step 1: Phagocytosis (吞噬)
Use `D-Genesis` to scan all existing rules and generate a "Cross-Reference Map" identifying duplicates.

### Step 2: Synthesis (合成)
Merge identified duplicates into the new 5 Major Protocols. Archive legacy files into a `.trash/laws/` directory.

### Step 3: Enforcement (强制)
Update `rule_validator.py` to enforce the new hierarchical structure and block any new flat-file additions to the root rules directory.

## 4. Performance Impact
- **Retrieval**: Reduced from O(N) where N=180 to O(Domain).
- **Audit**: Atomic domain-level audits instead of file-by-file scanning.
