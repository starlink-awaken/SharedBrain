# Implementation Plan - [P0] GENE Library Reconstruction

This plan outlines the steps to implement the dynamic Pro-GENE system prompt architecture.

## Phase 1: GENE Persistence & Registry
- [ ] Task: Define the `genes` and `gene_fragments` table schema in `hive_memory.db`.
- [ ] Task: Implement the `GeneRegistry` Python class to manage logic fragments.
- [ ] Task: Seed the database with the "Public Skill-GENE" set (Coding, Security, Aesthetics).
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Persistence' (Protocol in workflow.md)

## Phase 2: Dynamic Assembler
- [ ] Task: Develop the `ProGeneAssembler` capable of combining Skill-GENE + DNA Residuals.
- [ ] Task: Write unit tests for the assembly logic, ensuring correct 70/30 weight distribution.
- [ ] Task: Implement token-efficient symbolic compression for dense instructions.
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Assembly' (Protocol in workflow.md)

## Phase 3: @Architect Pro-GENE
- [ ] Task: Refactor `@architect.md` into segmented GENE fragments.
- [ ] Task: Integrate "Intent Penetration" logic specifically for architectural derivation.
- [ ] Task: Integrate `Sovereign Key` signing into the @Architect output standard.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Architect Persona' (Protocol in workflow.md)

## Phase 4: Full Spectrum Validation
- [ ] Task: Update `sharedbrain-interface.py` to use the `ProGeneAssembler` for all @Architect queries.
- [ ] Task: Perform a "Complex RFC" simulation to verify intent penetration depth.
- [ ] Task: Audit the assembled prompt using `L0 Auditor` to ensure self-consistency.
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Final Closure' (Protocol in workflow.md)
