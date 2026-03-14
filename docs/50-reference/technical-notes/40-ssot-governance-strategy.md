---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: Technical note on SSOT governance strategy between Z-Spore and Z-Core.
Tags:
- reference
- ssot
- governance
- z-spore
---

## 0. 形式化摘要 ≝

```logic
Document(SSOTGovernanceStrategy) :
    Define(Goal)    : 解释 Z-Spore 与 Z-Core 之间的单一真相源治理策略
    Define(Scope)   : 物理同步、权威来源、治理约束与演进权衡
□ (SSOT_Strategy_Clear ↔ Readers_can_reason_about_how_truth_is_managed_across_law_layers)
Constraint: "[!!] SSOT notes must make the authoritative source explicit and avoid ambiguous ownership"
```

## 🤖 AI Semantic Context

> **AI 指引**: 需要讨论 SSOT、规则同步或 Z-Spore/Z-Core 权威关系时，使用本页。
>
> **使用时机**:
> 1. 分析规则真相源治理时
> 2. 评估同步策略和法律层边界时
>
> **禁止行为**:
> - 不要把同步工具实现误读为权威来源本身

# SSOT Governance Strategy: Z-Spore vs Z-Core

## 1. Current State Assessment
The system currently uses a physical duplication strategy managed by `bin/devtools/sync_ssot.py`.
- **Risk**: Genetic drift occurs between manual sync intervals.
- **Overhead**: 28+ files are physically stored twice, increasing entropy.

## 2. Proposed Solutions

### 2.1 Implementation: Relative Symlinking (Aesthetic Choice)
Transform `nucleus/Z-Core/L0-Genome` into a directory of symlinks.
- **Action**:
  1. Remove all `.md` files in `L0-Genome`.
  2. For each file in `Z-Spore/dna/`, create a link: `ln -s ../../Z-Spore/dna/file.md file.md`.
  3. Keep the `.readonly` marker as a logical hint.
- **Benefit**: Zero-latency truth propagation.

### 2.2 Enforcement: Pre-Commit Integration (Rigorous Choice)
Integrate SSOT check into the git lifecycle.
- **Action**:
  1. Add `python bin/devtools/sync_ssot.py --check` to `.pre-commit-config.yaml`.
  2. Update `sync_ssot.py` to handle symlink validation if 2.1 is implemented.

## 3. Decision
We will proceed with **Symlinking** as the primary architectural direction to ensure physical SSOT.
