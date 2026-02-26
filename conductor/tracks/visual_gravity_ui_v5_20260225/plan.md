---
Type: Document
Status: ACTIVE
Version: 1.0
Owner: '@System'
Created: 2026-02-20
Layer: L4
---

# Implementation Plan - RFC-016: Visual Gravity UI (Phase 2)

This plan outlines the creation of the 3D Gravitational Coherence Graph using a bio-resonant organic aesthetic.

## Phase 1: Frontend Foundation & Bio-Aesthetics
- [ ] **Task: Initialize Next.js Dashboard with Three.js**
    - [ ] Set up Next.js app in `08-infrastructure/02-systems/ui-user/`.
    - [ ] Integrate `react-force-graph-3d` and a custom GLSL fluid shader background.
- [ ] **Task: Implement Bio-Resonant Visual Elements**
    - [ ] Create pulsating aura textures for nodes.
    - [ ] Map global background luminance to the `Pulsar` heartbeat signal.
- [ ] **Task: Conductor - User Manual Verification 'Phase 1: Aesthetics' (Protocol in workflow.md)**

## Phase 2: Telemetry WebSocket & Aggregation
- [ ] **Task: Extend `telemetry.py` for Dynamic JSON**
    - [ ] Add `tension`, `mass`, and `red_shift` attributes to the node/edge export.
    - [ ] Implement a FastAPI WebSocket endpoint for real-time streaming.
- [ ] **Task: Implement Client-side Aggregation Buffer**
    - [ ] Develop logic to batch state updates (50ms window) to prevent UI jitter.
- [ ] **Task: Conductor - User Manual Verification 'Phase 2: Data Flow' (Protocol in workflow.md)**

## Phase 3: Bi-directional Control & Dynamics
- [ ] **Task: Implement Node Drag-and-Drop Control**
    - [ ] Add event handlers to update node `mass` in the backend via WebSocket message.
    - [ ] Implement visual feedback (brightness increase) during node manipulation.
- [ ] **Task: TDD: Control Logic Propagation**
    - [ ] Write a test ensuring UI interaction correctly modifies the underlying logic weight in `HiveMemory`.
- [ ] **Task: Conductor - User Manual Verification 'Phase 3: Interaction' (Protocol in workflow.md)**

## Phase 4: Scenarios & Privacy Opacity
- [ ] **Task: Implement View Layer Switching**
    - [ ] Build the UI sidebar for switching between `Command`, `Audit`, `Family`, and `Evolution`.
    - [ ] Develop filtering logic to toggle visibility of specific node types.
- [ ] **Task: Implement "Deep-Reasoning" Privacy Bubbles**
    - [ ] Create the "Black Hole" shader for L2-L4 reasoning steps.
    - [ ] Implement ZK-PoA auth check to trigger "X-Ray" (reveal) mode.
- [ ] **Task: Conductor - User Manual Verification 'Phase 4: Layers' (Protocol in workflow.md)**

## Phase 5: LOD Optimization & Performance
- [ ] **Task: Implement Level of Detail (LOD) Rendering**
    - [ ] Downgrade distant/inactive nodes to point clouds.
    - [ ] Benchmark and ensure 60 FPS stability with 100+ nodes.
- [ ] **Task: Final Aesthetic Audit**
    - [ ] Fine-tune particle effects and edge glow for maximum bio-resonance.
- [ ] **Task: Conductor - User Manual Verification 'Phase 5: Final Closure' (Protocol in workflow.md)**
