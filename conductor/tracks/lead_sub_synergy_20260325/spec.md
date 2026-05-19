---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Lead-Sub Agent Synergy (Leviathan Brain)

## Overview
Transform the current flat task execution model into a hierarchical, intent-aware orchestration system. A primary `LeadAgent` will serve as the cognitive entry point, responsible for decomposing complex `Visions` into a recursive tree of `SubTasks` executed by specialized `SubAgents`.

## Functional Requirements
- **Adaptive Lead Agent (Hybrid)**:
    - **Self-Execution**: For simple tasks, the Lead executes tools directly.
    - **Intent Routing**: Routes singular specialized requests to the most relevant domain agent.
    - **Hierarchical Decomposition**: Breaks complex projects into multiple parallel or sequential sub-agents.
- **Dynamic Context Management**:
    - Automatic determination of context depth: Sub-agents receive either "Least Privilege" context or "Full System Transparency" based on the Lead's assessment of task risk and complexity.
- **Distributed Completion Logic**:
    - Sub-agents report progress and completion signals.
    - The `LeadAgent` performs final synthesis and validation against the original `Vision`.
- **Neuro-Viz Tree Tracking**:
    - TUI Dashboard must visualize the live decomposition tree (Parent Vision -> Sub-Agent 1, Sub-Agent 2 -> Leaf Tasks).

## Non-Functional Requirements
- **Recursion Guard**: Maximum decomposition depth of 3 to prevent infinite agent spawning.
- **State Integrity**: Use `VisionParticle` metadata to maintain lineage across the agent tree.
- **Low Latency**: Intent classification must take <200ms using optimized prompt templates or local classification models.

## Acceptance Criteria
- [ ] A multi-step vision (e.g., "Analyze memory and then update security") is correctly decomposed into two distinct sub-agent calls.
- [ ] TUI Dashboard displays a hierarchical tree of active agents.
- [ ] Sub-agents only see the context data explicitly passed by the Lead Agent.
- [ ] The system recovers if a single sub-agent in the tree fails.

## Out of Scope
- Automatic agent-to-agent negotiation without Lead supervision.
- Dynamic creation of new *Organ* classes (handled by TRK-025/026).
