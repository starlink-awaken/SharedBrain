---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Lead-Sub Agent Synergy (TRK-030-EVO)

## Phase 1: Cognitive Core - The Lead Agent [checkpoint: f688d9c]
- [x] Task: Create `LeadAgent` (12d8750) class in `organs/D_Execution/organs/lead_agent.py`.
    - [ ] Implement `classify_intent(vision)` logic.
    - [ ] Implement `decompose_vision(vision)` using structured LLM output (JSON).
- [~] Task: Implement `SubTaskRegistry` to track parent-child relationships between task particles.
- [x] Task: TDD - Verify that a complex (12d8750) vision is correctly split into sub-tasks in isolation.
- [x] Task: Conductor - User Manual Verification .Phase 1 (f688d9c): Lead Agent' (Protocol in workflow.md)

## Phase 2: Execution - Parallel Handovers [checkpoint: 681ea7d]
- [x] Task: Implement `SubAgentRunner` (425da93) in `organs/D_Execution/organs/sub_agent_runner.py`.
    - [ ] Handle dynamic context injection (Least Privilege vs Full).
    - [ ] Implement parallel dispatch using `asyncio.gather`.
- [x] Task: Bridge `LeadAgent` (425da93) with the existing `ToolDispatcher`.
- [x] Task: TDD - Verify parallel (425da93) sub-task execution and result joining.
- [x] Task: Conductor - User Manual Verification .Phase 2 (681ea7d): Handovers' (Protocol in workflow.md)

## Phase 3: Synthesis & Verification [checkpoint: ae70dcd]
- [x] Task: Implement `SynthesisEngine` (d38da17) to merge sub-agent results.
- [ ] Task: Integrate with `SovereignShield` for cross-agent auditing.
- [x] Task: TDD - Verify the system (d38da17) correctly identifies when a multi-agent task is fully completed.
- [x] Task: Conductor - User Manual Verification .Phase 3 (ae70dcd): Synthesis' (Protocol in workflow.md)

## Phase 4: Visualization - The Tree of Thought
- [x] Task: Update `bin/bos_cli/tui/app.py` (e58bc68) to support hierarchical task rendering.
- [x] Task: Final end-to-end (e58bc68) integration test: Vision -> Decompose -> Parallel Execute -> Synthesize -> Display.
- [x] Task: Conductor - User Manual Verification .Phase 4: Tree Viz' (Protocol in workflow.md)
