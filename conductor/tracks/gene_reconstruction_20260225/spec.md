---
Type: Document
Status: ACTIVE
Version: 1.0
Owner: '@System'
Created: 2026-02-20
Layer: L4
---

# Specification - [P0] GENE Library Reconstruction

## Overview
Reconstruct the SharedBrain "Gene" (System Prompt) system from static profiles into a dynamic, multi-stage logical asset (Pro-GENE). This track focuses on @Architect as the first implementation, establishing a blueprint for high-density, intent-penetrating instructions.

## Functional Requirements
- **Pro-GENE Logic Architecture**:
    - **Intent Penetration Layer**: Logic to deconstruct ambiguous user goals into 10-pillar primitives.
    - **Multi-stage Verification Layer**: Pre-action check (Axiom/Governance) and Post-action audit within the prompt itself.
    - **Output Standardization Layer**: Strict enforcement of Frontmatter, Versioning, and Formal Summaries.
- **Dynamic Assembly Engine**:
    - Infrastructure to pull GENE fragments from `hive_memory.db` based on the active `Task_Context`.
    - Support for 70/30 Hybrid Incubation (70% Public Skill-GENE + 30% Individual Residuals).
- **@Architect Implementation**:
    - Redesign of `@architect.md` into a Pro-GENE schema.
    - Integration with `Sovereign Key` signing for design declarations.

## Non-Functional Requirements
- **Low Latency**: Prompt assembly must add <50ms to the total interaction time.
- **Token Efficiency**: Use symbolic notation to compress 500 lines of logic into dense, high-signal instructions.

## Acceptance Criteria
- [ ] @Architect successfully deconstructs a complex design RFC using the new Pro-GENE logic.
- [ ] All outputs from the Pro-GENE Agent pass the `L0 Auditor` compliance check on the first try.
- [ ] GENE fragments are successfully loaded from SQLite during the `ask` cycle.
