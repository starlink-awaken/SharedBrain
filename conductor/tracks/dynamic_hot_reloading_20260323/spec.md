---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Dynamic Hot-Reloading (Omni-Flow)

## Overview
Implement a comprehensive hot-reloading system for SharedBrain B-OS that allows runtime updates of Archetypes, Domain Organs, and Kernel Modules without service interruption. This creates a truly "living" system that can evolve its logic while active.

## Functional Requirements
- **Full-Stack Support**: Enable hot-reloading for:
    - **Archetypes**: `nucleus/Z-Spore/archetypes/cells/`
    - **Domain Organs**: `organs/D_*/organs/`
    - **Kernel Modules**: `nucleus/` infrastructure
- **Hybrid Triggering**:
    - **Auto-Watch**: Integrated file system watcher (watchdog) for developer convenience.
    - **Explicit URI**: Trigger via `bos://sys/hot-reload` for manual control.
    - **Autonomous Sync**: Automatically fire after `SporeDistiller` (TRK-025) completes a distillation cycle.
- **Dynamic Swapping**: Mechanism to invalidate `sys.modules` cache and re-import target components at runtime.
- **Dashboard Integration**: Real-time status updates in the Neuro-Viz Dashboard showing component versions and reload health.

## Non-Functional Requirements
- **Stability (Atomic Rollback)**: 
    - **Syntax Guard**: Use `ast.parse` to verify code integrity before import.
    - **Sandbox Import**: Verify initialization in a temporary context before live swap.
    - **Zero-Downtime**: The system must remain responsive even if a reload fails.
- **Performance**: Reload cycle should be <500ms for standard organ modules.

## Acceptance Criteria
- [ ] Manual modification of an archetype file is reflected in system behavior without restart.
- [ ] `bos://sys/hot-reload` successfully refreshes a target module.
- [ ] Invalid code (syntax error) is caught and reported without crashing the `bos` daemon.
- [ ] Dashboard displays "Active Generation" for reloaded components.

## Out of Scope
- Hot-reloading the primary `bos_daemon.py` entrypoint.
- Automatic database schema migration during reload.
