---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L1
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for Rule_Layer_Restructuring.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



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
