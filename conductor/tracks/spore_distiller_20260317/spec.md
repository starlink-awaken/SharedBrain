---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: SporeDistiller — Autonomous Reverse Transcription (TRK-025-GEN)

## Overview
The `SporeDistiller` is the "reverse transcription" engine of B-OS. It bridges the gap between `D_Memory` (runtime experience) and `Z-Spore` (permanent DNA) by identifying successful behavioral patterns in the `FactGraph` and crystallizing them into reusable code Archetypes.

## Functional Requirements
1.  **Metabolic Triggering**: 
    *   Monitor system EU levels and load. Trigger distillation cycles only when EU > 80% and load < 40%.
2.  **Pattern Harvesting**: 
    *   Query `FactGraph` for facts with `access_count > threshold` and `importance > 0.8`.
    *   Extract causal chains related to successful `AutoHealer` repairs (`resolved_error_with`).
3.  **Autonomous Distillation**:
    *   Interface with `ArchetypeExtractor` to transform harvested fact samples into L3-compliant Python code.
4.  **Dynamic Governance Gate**:
    *   Low-risk patterns (high utility score, low code complexity) are committed autonomously.
    *   High-risk patterns (structural changes) generate an RFC in `CommitteeHall` for deliberation.
5.  **Genomic Persistence**:
    *   Write validated archetypes to `nucleus/Z-Spore/archetypes/cells/` using the naming convention `law_distilled_{pattern_name}.py`.

## Non-Functional Requirements
*   **Traceability**: Every distilled archetype must contain metadata linking back to the original `FactGraph` IDs.
*   **Performance**: Harvesting queries must use read-only SQLite connections to avoid blocking runtime writes.

## Acceptance Criteria
*   Distiller triggers successfully during a simulated "high-EU" period.
*   A new `law_distilled_*.py` file is created in `nucleus/Z-Spore/archetypes/cells/`.
*   The system registers a "governance fact" recording the distillation event.

## Out of Scope
*   Automated deletion of existing manual archetypes.
*   Direct modification of `Z-Microkernel` core logic.
