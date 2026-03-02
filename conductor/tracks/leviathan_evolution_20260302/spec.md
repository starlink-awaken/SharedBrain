# Track Specification: Leviathan Evolution - Closing the Strategic Gap

## Overview
This track aims to address the four critical bottlenecks identified in the post-mortem of the Leviathan Awakening battle. It focuses on transforming the system from an "Operational Beta" to a "Strategic Alpha" by enhancing metabolic safety, cognitive precision, economic alignment, and evolutionary depth.

## Functional Requirements

### 1. Metabolic Safety: The Metabolic_Lock
- **DAG Validation**: Implement a strict topological sort within `IntentDigestor` to detect and reject circular dependencies.
- **Dynamic Enforcement**: Implement a tiered response:
    - **Fatal**: Block execution for unresolvable dependencies or total energy bankruptcy.
    - **Warning**: Flag high-risk/high-cost paths to @Prime for manual confirmation.

### 2. Cognitive Precision: Semantic Vector Search
- **bge-m3 Integration**: Fully transition `VectorIndexer` to use the `bge-m3` model for all 1.6k+ nodes.
- **Hybrid Retrieval**: Upgrade `CognitiveGateway` to a "Hybrid Search" mode:
    - **Physical Extension**: Uses directory structure for "L0 Context" (structural hierarchy).
    - **Vector Search**: Uses semantic similarity for "L1 Context" (functional logic).

### 3. Economic Alignment: Real-Time Token Budgeting
- **Ledger V2**: Update `EnergyLedger` to support dynamic tax rates based on:
    - Token count (input + output).
    - Context window utilization.
- **Auto-Sync**: Implement a hook in `SynapseHub` to report actual token usage back to the `MetabolicMonitor` upon every LLM call completion.

### 4. Evolutionary Depth: The SurgeryEngine
- **Integrated Logic Compression**: Upgrade `RefactoringEngine` to include a "Logic Surgery" pipeline.
- **Deep Refactoring**: Move beyond simple L3 wrappers. Use LLM to:
    - Compress redundant logic.
    - Standardize interface signatures.
    - Extract common patterns into new `Z-Spore` archetypes.

## Non-Functional Requirements
- **Consistency**: All new components must inherit from `BaseMembrane`.
- **Performance**: Hybrid search must complete within <200ms to avoid daemon lag.
- **Auditability**: Every "Surgery" event must be recorded in the `DIGESTION_LEDGER.md`.

## Acceptance Criteria
- [ ] `IntentDigestor` correctly rejects a circular intent chain.
- [ ] `CognitiveGateway` returns relevant nodes via vector search even when they are in distant directories.
- [ ] `EnergyLedger` reflects actual token consumption for a task rather than a fixed tax.
- [ ] A legacy file is refactored where the *internal* logic is demonstrably compressed/simplified.

## Out of Scope
- Global real-time price arbitrage between different paid cloud LLMs (Ollama/LMStudio focus only).
- Dynamic model fine-tuning (distillation only).
