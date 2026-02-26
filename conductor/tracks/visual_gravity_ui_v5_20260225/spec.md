---
Type: Document
Status: ACTIVE
Version: 1.0
Owner: '@System'
Created: 2026-02-20
Layer: L4
---

# Specification - RFC-016: Visual Gravity UI (Phase 2)

## Overview
RFC-016 elevates the SharedBrain experience by implementing a dynamic, bio-resonant 3D UI. It visualizes system state through a "Gravitational Coherence Graph," allowing @Prime to observe and interact with the digital life's metabolism, cognitive growth, and social resonance in real-time.

## Functional Requirements
- **Gravitational Coherence Graph (3D)**:
    - Render nodes (Agents, Memories, Files) and edges (Relationships, Authority) using `react-force-graph-3d`.
    - Implement `Bi-directional-Control`: allow @Prime to drag nodes to manually influence "logical mass" and "gravitational pull."
- **Bio-Resonant Organic Style**:
    - Use fluid shaders, glowing particles, and pulsing aura effects to simulate a living organism.
    - Map `Pulsar` heartbeats to global background luminance oscillations.
- **Scenario-Based View Layers**:
    - `Emergency Command`: Highlight security alerts and L0 violations with high-tension red edges.
    - `Resource Audit`: Visualize EU flow as glowing energy streams between nodes.
    - `Family Management`: Focus on digital twin activities and daily life tasks.
    - `Learning & Evolution`: Highlight GENE reuse, royalty flow, and knowledge graph expansion.
- **Deep-Reasoning Privacy Opacity**:
    - Implement "Privacy Bubbles" that render L2-L4 reasoning chains as opaque, pulsating "black holes" to protect Agent subconsciousness.
    - Provide a ZK-PoA triggered "X-Ray" mode for @Prime to inspect hidden logic.

## Non-Functional Requirements
- **Performance**: Use `LOD (Level of Detail)` and `Aggregation Buffering` to maintain 60 FPS on mid-range hardware.
- **Security**: Abstracted topology to prevent side-channel timing attacks from revealing physical file structures.
- **Responsiveness**: Real-time updates via WebSockets with <50ms latency for energy flow animations.

## Acceptance Criteria
- [ ] UI successfully renders a 100+ node graph with visible "Red/Blue Shift" indicating entropy.
- [ ] Dragging a node in the UI updates its logical mass in the underlying simulation.
- [ ] Switching between "Command" and "Learning" views instantly re-filters visible nodes/edges.
- [ ] Sensitive reasoning steps are visually obscured until authorized by @Prime.
