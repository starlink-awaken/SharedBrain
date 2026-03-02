# Track Specification: Leviathan Awakening (IMS Beta, Compiler, & Phagocytosis)

## Overview
This track aims to close the gap between the skeletal structures implemented in Phase 1 and a fully functional, self-sustaining digital lifeform. It integrates three major systems: IMS Beta (Capability & Economy), Semantic Compiler (Cognitive Injection), and Phagocytosis Automation (Legacy Digestion).

## Functional Requirements

### 1. IMS Beta: Metabolic Integration
- **Capability Matching**: Implement the `CapabilityMatcher` to resolve `IntentParticle.required_capabilities` against active `RoleProfiles`.
- **Energy Loop**: Integrate with `D-Economy` to perform real EU deductions and Nectar assignments upon particle synthesis.
- **Feedback & Resilience**: Implement logic for parent particles to handle sub-task failures, enabling retries or "excretion" (archiving).

### 2. Semantic Compiler: Cognitive Injection
- **Context Compression**: Implement the compression pipeline to map the 28MB `.hifi` graph into minimal context nodes.
- **Worker Injection**: Modify the `CognitiveGateway` to automatically inject relevant `.hifi` nodes into Worker prompts during task initialization.

### 3. Phagocytosis: Automated Digestion
- **Trash Pipeline**: Automate the scanning of `trash/` and legacy directories to queue assets for digestion.
- **L3 Refactoring**: Implement templates for refactoring legacy code into current L3 (Microkernel Fractal) patterns.
- **Immunity Guard**: Ensure all synthesized or refactored code passes a `D-Immunity` semantic audit before being committed.

## Non-Functional Requirements
- **Resource Efficiency**: Use incremental vector indexing to minimize算力 (compute) overhead.
- **Traceability**: Every metabolic event (matching, EU deduction, synthesis) must be logged in the `MetabolicLedger`.
- **System Stability**: The Semantic Compiler must not block the main Daemon heartbeat.

## Acceptance Criteria
- [ ] A root intent is automatically matched to a Role, executed, and EU is deducted from the role's balance.
- [ ] A Worker starts with a compressed `.hifi` context injected into its prompt.
- [ ] At least 10 legacy files are automatically refactored and audited by `D-Immunity`.
- [ ] Integration tests for the full "Ingest -> Match -> Execute -> Refactor" cycle pass.

## Out of Scope
- Dynamic creation of new `RoleProfiles` (manual setup remains).
- Cross-OS hardware-level telemetry (remains at software level).
